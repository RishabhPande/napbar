# NapBar

A human eval bar for baby naps.

Chess broadcasts got a human eval bar (HumanFish, by Patrick Collison).
Sleep charts are the opposite: one number, from one input, the wake window.
NapBar puts two bars side by side.

- **The chart says**: probability the baby naps, from the wake window alone.
- **Reality says**: the same probability after adding the context the charts
  ignore. Car motion, a full belly, a dark room, white noise, teething, and
  an older sibling in singing range.

## Run it

Open `index.html` in a browser. No build, no server. Or see it live on
Hugging Face Spaces: RishabhPande/napbar.

## The model

`model.py` generates 80,000 synthetic nap attempts from stated rules and
fits both bars as logistic regressions, plus a linear model for expected
nap length. The fitted weights are baked into the page. Run it yourself:

```
python3 model.py
```

Findings from the fit:

- Strongest nap fuel: car or stroller motion (+1.52), then a full belly (+0.79).
- Strongest nap killer: an older sibling singing nearby (-1.34), worse than
  teething (-0.93).
- The two bars disagree by 17 points on average, and by 25 or more points in
  22 percent of attempts.

## Honest limits

A toy, built in an afternoon, on synthetic data. No real babies were logged.
The claim is narrow: a score that ignores the context around a decision will
keep surprising the people who trust it. That is true well beyond naps.

By Rishabh Pande. Inspired by
[HumanFish](https://x.com/patrickc/status/2126035198571946229).
