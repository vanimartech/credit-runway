---
name: credit-runway
description: Forecasts when prepaid credits run out from a usage log, shows which action uses them, gives a safe daily pace and tells whether a planned job fits. Works with any hosting, AI, image or API plan that charges in credits, using rates you enter. Use before a large batch job, when credits vanish too fast, or when deciding whether to upgrade a plan.
license: MIT
compatibility: Python 3.9 or later. Standard library only. No network access needed.
metadata:
  author: vanimartech
  version: "1.0.0"
---

# Credit Runway

Created by vanimartech.

Credits disappear one small action at a time. This skill puts a date on it.

## Workflow

1. Read the provider's current price page with the user. Enter the rates in the shape of `examples/plan.json`. Note the date you read them.
2. Build the log: one CSV row per day and action, with `date`, `action`, `quantity`.
3. Run: `python scripts/runway.py plan.json usage.csv --today 2026-06-10`
4. Lead with the run-out date and the action that costs most.
5. Before a large job, test it: add `--want image=30`. Exit code 1 means it does not fit.
6. Suggest savings in this order: group several small publishes into one, use free previews, reuse what was already made, then reduce quantity.

## Plan file

- `credits`, `start`, `end`: the allowance and the period it covers.
- `reserve`: credits to leave untouched. Optional.
- `rates`: each action with `credits`, and `per` when the price covers a batch, such as 10,000 requests.

## Rules

- Never guess a rate. Prices change, so leave an action out and say so.
- Never buy credits, change a plan or switch on automatic top-ups. Show the numbers and let the user decide.
- Say that the forecast is a straight line from past use.
- Count failed and repeated runs too. They often cost the same.
