"""Assert the loop produced the right activated output.

Checks the JSON drt wrote against the revenue the orders imply. Exits non-zero on
any mismatch, so it doubles as a smoke test for the whole pipeline.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "activate" / "output" / "revenue_by_plan.json"

EXPECTED = {
    "enterprise": {"revenue": 1998.0, "orders": 2},
    "team": {"revenue": 398.0, "orders": 2},
    "pro": {"revenue": 147.0, "orders": 3},
}

passed = failed = 0


def check(label: str, ok: bool) -> None:
    global passed, failed
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    passed += int(bool(ok))
    failed += int(not ok)


def main() -> int:
    check("drt wrote the activated output file", OUT.exists())
    if not OUT.exists():
        print("\nRun the loop first: python run.py")
        return 1

    rows = {r["plan"]: r for r in json.loads(OUT.read_text(encoding="utf-8"))}
    check("all three plans present", set(rows) == set(EXPECTED))
    for plan, exp in EXPECTED.items():
        got = rows.get(plan, {})
        check(f"{plan}: revenue {exp['revenue']} over {exp['orders']} orders",
              got.get("revenue") == exp["revenue"] and got.get("orders") == exp["orders"])

    print(f"\n{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
