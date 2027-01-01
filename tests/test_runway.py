import contextlib
import io
import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import runway  # noqa: E402

PLAN = {"credits": 100, "start": "2026-01-01", "end": "2026-01-10",
        "rates": {"run": {"credits": 10}, "calls": {"credits": 1, "per": 1000}}}


def use(*rows):
    return [dict(zip(("date", "action", "quantity"), map(str, r))) for r in rows]


def look(rows, today=None, **extra):
    return runway.forecast(runway.read_plan({**PLAN, **extra}), rows, today and date.fromisoformat(today))


class RunwayTest(unittest.TestCase):
    def test_steady_use_lasts_exactly(self):
        result = look(use(("2026-01-05", "run", 5)))
        self.assertEqual((result["used"], result["left"], result["per_day"]), (50, 50, 10))
        self.assertIsNone(result["runs_out"])
        self.assertEqual(result["end_of_period"], 0)

    def test_fast_use_runs_out(self):
        result = look(use(("2026-01-02", "run", 5)))
        self.assertEqual(result["runs_out"], "2026-01-04")

    def test_reserve_moves_the_date(self):
        self.assertEqual(look(use(("2026-01-05", "run", 5)), reserve=20)["runs_out"], "2026-01-08")

    def test_rates_per_batch(self):
        self.assertEqual(look(use(("2026-01-01", "calls", 2500)))["used"], 2.5)

    def test_rows_outside_the_window_are_ignored(self):
        result = look(use(("2025-12-31", "run", 9), ("2026-01-02", "run", 1), ("2026-01-09", "run", 1)), "2026-01-03")
        self.assertEqual((result["used"], result["ignored_rows"]), (10, 2))

    def test_empty_log_and_last_day(self):
        self.assertIsNone(look([])["runs_out"])
        self.assertEqual(look(use(("2026-01-10", "run", 4)))["safe_per_day"], 60)

    def test_bad_input(self):
        for rows in (use(("2026-01-01", "fly", 1)), use(("2026-01-01", "run", -1)), use(("soon", "run", 1)),
                     use(("2026-01-01", "run", "nan"))):
            with self.assertRaisesRegex(ValueError, "line 2"):
                look(rows)
        for change in ({"credits": 0}, {"end": "2025-01-01"}, {"rates": {"run": {"credits": 1, "per": 0}}}):
            with self.assertRaises(ValueError):
                look([], **change)

    def test_want(self):
        files = [str(ROOT / "examples/plan.json"), str(ROOT / "examples/usage.csv"), "--json"]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            codes = [runway.main(files + ["--want", "image=5"])]
            out.truncate(0), out.seek(0)
            codes.append(runway.main(files + ["--want", "image=30", "--want", "publish=1"]))
        job = json.loads(out.getvalue())["job"]
        self.assertEqual(codes, [0, 1])
        self.assertEqual((job["cost"], job["fits"]), (132, False))


if __name__ == "__main__":
    unittest.main()
