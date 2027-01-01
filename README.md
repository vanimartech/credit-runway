# Credit Runway

Know when your credits run out before the bill or the outage tells you.

Created and maintained by [vanimartech](https://github.com/vanimartech). [繁體中文](README.zh-TW.md)

## The problem

The plan came with plenty of credits. Two weeks later the site is paused, the image tool says "limit reached", and nobody knows what used them up.

## What it does

- Turns a simple usage log into credits spent per action
- Shows the pace so far, the safe pace from today and the day the credits run out
- Keeps a reserve you never want to touch
- Answers "can I afford this job?" before you start it
- Works with any provider, because you enter the rates yourself

## Quick start

```bash
python scripts/runway.py examples/plan.json examples/usage.csv
python scripts/runway.py examples/plan.json examples/usage.csv --want image=30 --want publish=1
```

Python 3.9 or later. Nothing to install. No account or API key needed.

## Use it as an agent skill

Copy this folder into the skills directory of any agent that reads `SKILL.md` files, then ask: "Here is my usage this month. Will my credits last, and what should I cut first?"

## Tests

```bash
python -m unittest discover tests
```

## Limits

It assumes the coming days look like the days so far, so one busy week can mislead. It does not connect to any provider. Free allowances, price tiers and automatic top-ups are not modeled. The rates in the example are invented.

## Originality

The code, text and sample numbers were written for this project. No third-party code or price list is bundled.

## License

MIT. See [LICENSE](LICENSE).
