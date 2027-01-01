#!/usr/bin/env python3
"""See when prepaid credits run out, what uses them, and whether the next job fits.

Created by vanimartech. MIT License.
"""
import argparse
import csv
import json
import math
import sys
from datetime import date, timedelta


def positive(value, name, zero=True):
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a number")
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number")
    if not math.isfinite(value) or value < 0 or (value == 0 and not zero):
        raise ValueError(f"{name} must be {'zero or more' if zero else 'above zero'}")
    return value


def read_plan(raw):
    for key in ("credits", "start", "end", "rates"):
        if key not in raw:
            raise ValueError(f"the plan has no \"{key}\"")
    start, end = date.fromisoformat(raw["start"]), date.fromisoformat(raw["end"])
    if end < start:
        raise ValueError("the plan ends before it starts")
    rates = {}
    for action, rate in raw["rates"].items():
        rates[action] = (positive(rate.get("credits"), f"{action} credits"), positive(rate.get("per", 1), f"{action} per", False))
    return {"credits": positive(raw["credits"], "credits", False), "start": start, "end": end, "rates": rates,
            "reserve": positive(raw.get("reserve", 0), "reserve")}


def cost(plan, action, quantity):
    if action not in plan["rates"]:
        raise ValueError(f"no rate for \"{action}\", known actions: {', '.join(plan['rates'])}")
    credits, per = plan["rates"][action]
    return credits * quantity / per


def forecast(plan, rows, today=None):
    """Look only at the current period, up to and including today."""
    spent, log = {}, []
    for line, row in enumerate(rows, 2):
        try:
            day, action = date.fromisoformat((row.get("date") or "").strip()), (row.get("action") or "").strip()
            log.append((day, action, cost(plan, action, positive(row.get("quantity"), "quantity"))))
        except ValueError as error:
            raise ValueError(f"line {line}: {error}")
    today = today or (max(d for d, _, _ in log) if log else plan["start"])
    if not plan["start"] <= today <= plan["end"]:
        raise ValueError(f"{today} is outside the plan period")
    for day, action, credits in log:
        if plan["start"] <= day <= today:
            spent[action] = spent.get(action, 0.0) + credits
    used, days = sum(spent.values()), (today - plan["start"]).days + 1
    left, daily, rest = plan["credits"] - used, used / days, (plan["end"] - today).days
    usable = left - plan["reserve"]
    run_out = None
    if usable <= 0:
        run_out = today
    elif daily and usable / daily < rest:
        run_out = today + timedelta(days=math.ceil(usable / daily - 1e-9))
    return {"today": today.isoformat(), "used": round(used, 2), "left": round(left, 2), "per_day": round(daily, 2),
            "days_left": rest, "end_of_period": round(left - daily * rest, 2),
            "safe_per_day": round(max(0.0, usable) / rest, 2) if rest else round(max(0.0, usable), 2),
            "runs_out": run_out.isoformat() if run_out else None,
            "ignored_rows": sum(1 for d, _, _ in log if not plan["start"] <= d <= today),
            "by_action": {a: round(c, 2) for a, c in sorted(spent.items(), key=lambda x: -x[1])}}


def wants(items):
    for item in items:
        action, equals, quantity = item.rpartition("=")
        if not equals:
            raise ValueError("write --want as ACTION=QUANTITY")
        yield action, positive(quantity, "quantity")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("plan", help="JSON with credits, start, end, rates and an optional reserve")
    parser.add_argument("usage", help="CSV with date, action and quantity")
    parser.add_argument("--today", type=date.fromisoformat, help="default: the last day in the usage file")
    parser.add_argument("--want", action="append", default=[], metavar="ACTION=QUANTITY", help="test a job before running it")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        with open(args.plan, encoding="utf-8-sig") as handle:
            plan = read_plan(json.load(handle))
        with open(args.usage, encoding="utf-8-sig", newline="") as handle:
            result = forecast(plan, csv.DictReader(handle), args.today)
        jobs = {action: round(cost(plan, action, quantity), 2) for action, quantity in wants(args.want)}
    except (OSError, ValueError, AttributeError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    short = bool(result["runs_out"])
    if jobs:
        result["job"] = {"cost": round(sum(jobs.values()), 2), "by_action": jobs,
                         "left_after": round(result["left"] - sum(jobs.values()), 2)}
        result["job"]["fits"] = result["job"]["left_after"] >= plan["reserve"]
        short = not result["job"]["fits"]
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if short else 0
    print(f"{result['today']}: {result['used']:g} used, {result['left']:g} left, {result['days_left']} day(s) to go")
    for action, credits in result["by_action"].items():
        print(f"  {action}: {credits:g} ({credits / result['used'] if result['used'] else 0:.0%})")
    print(f"Pace {result['per_day']:g} a day, safe pace from here {result['safe_per_day']:g} a day")
    print(f"RUNS OUT around {result['runs_out']}" if result["runs_out"]
          else f"Lasts to the end, about {result['end_of_period']:g} left over")
    if result["ignored_rows"]:
        print(f"{result['ignored_rows']} row(s) outside the period were ignored")
    if jobs:
        job = result["job"]
        print(f"{'FITS' if job['fits'] else 'DOES NOT FIT'}: this job costs {job['cost']:g} and leaves {job['left_after']:g}"
              + (f", reserve is {plan['reserve']:g}" if plan["reserve"] else ""))
    return 1 if short else 0


if __name__ == "__main__":
    sys.exit(main())
