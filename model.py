"""NapBar model fitting.

The sleep charts give you a number based on one thing: the wake window.
Reality runs on more inputs. This script generates synthetic nap attempts
from stated rules, then fits two models:

1. The chart model: probability the baby naps, from wake window alone.
   This is the standard eval bar.
2. The reality model: same wake window plus the context the charts
   ignore. Car motion, a full belly, a dark room, white noise, and the
   single strongest force in any house with two kids: an older sibling
   in singing range.

It also fits expected nap length for the attempts that succeed.

Everything is synthetic. No real babies were logged. The weights are
baked into index.html so the page runs with no server.

Run: python3 model.py
"""

import numpy as np

rng = np.random.default_rng(7)
N = 80000

# The one input the charts use
wake_min = rng.uniform(60, 300, size=N)              # minutes awake
ideal = 150.0                                        # chart ideal for ~1 yr
off_ideal = np.abs(wake_min - ideal) / 60.0          # hours off the ideal

# Context the charts ignore
car_ride = rng.binomial(1, 0.22, size=N)             # car or stroller motion
full_belly = rng.binomial(1, 0.55, size=N)           # fed in last 30 min
dark_room = rng.binomial(1, 0.60, size=N)
white_noise = rng.binomial(1, 0.45, size=N)
sibling_near = rng.binomial(1, 0.40, size=N)         # older sibling nearby
sibling_singing = sibling_near * rng.binomial(1, 0.5, size=N)
teething = rng.binomial(1, 0.18, size=N)
overtired = (wake_min > 240).astype(float)           # missed the window

# Ground truth rules (stated, not learned from any real dataset)
nap_logit = (0.9 - 1.15 * off_ideal + 1.5 * car_ride + 0.8 * full_belly
             + 0.55 * dark_room + 0.45 * white_noise
             - 1.35 * sibling_singing - 0.5 * sibling_near
             - 0.9 * teething - 1.1 * overtired)
nap_p = 1 / (1 + np.exp(-nap_logit))
napped = rng.binomial(1, nap_p)

# Nap length when it works: base 75 min, context stretches or cuts it
length = (75 + 22 * car_ride + 14 * dark_room + 10 * white_noise
          + 12 * full_belly - 26 * sibling_singing - 18 * teething
          - 20 * overtired + rng.normal(0, 16, size=N))
length = np.clip(length, 8, 180)


def fit_logistic(X, y, lr=0.5, epochs=3000):
    Xb = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(Xb.shape[1])
    for _ in range(epochs):
        p = 1 / (1 + np.exp(-Xb @ w))
        w -= lr * (Xb.T @ (p - y)) / len(y)
    return w


def fit_linear(X, y):
    Xb = np.column_stack([np.ones(len(X)), X])
    w, *_ = np.linalg.lstsq(Xb, y, rcond=None)
    return w


Xc = np.column_stack([off_ideal])
wc = fit_logistic(Xc, napped.astype(float))
print("Chart model weights [intercept, off_ideal]:", [round(v, 4) for v in wc])

Xr = np.column_stack([off_ideal, car_ride, full_belly, dark_room, white_noise,
                      sibling_singing, sibling_near, teething, overtired])
wr = fit_logistic(Xr, napped.astype(float))
names = ["intercept", "off_ideal", "car_ride", "full_belly", "dark_room",
         "white_noise", "sibling_singing", "sibling_near", "teething",
         "overtired"]
print("Reality model weights:")
for n, v in zip(names, wr):
    print(f"  {n}: {v:.4f}")

ok = napped == 1
wl = fit_linear(Xr[ok], length[ok])
print("Length model weights (minutes):")
for n, v in zip(names, wl):
    print(f"  {n}: {v:.2f}")

print(f"\nNap success rate in simulation: {napped.mean() * 100:.1f}%")
print(f"Mean nap when it works: {length[ok].mean():.0f} min")
chart_pred = 1 / (1 + np.exp(-(wc[0] + wc[1] * off_ideal)))
real_pred = 1 / (1 + np.exp(-(np.column_stack([np.ones(N), Xr]) @ wr)))
gap = np.abs(real_pred - chart_pred)
print(f"Mean gap between the two bars: {gap.mean() * 100:.1f} points")
print(f"Share of attempts where the bars disagree by 25+ points: "
      f"{(gap > 0.25).mean() * 100:.1f}%")
