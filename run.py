"""Run the whole code-first loop: dlt load -> dbt model -> drt activate.

One warehouse (DuckDB), three tools, opposite-direction bookends:
  dlt loads raw source data in, drt syncs the modeled result out, dbt in between.

    python run.py        # runs all three legs
    python verify.py     # asserts the activated output
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
WAREHOUSE = ROOT / "warehouse.duckdb"
VENV_BIN = ROOT / ".venv" / ("Scripts" if os.name == "nt" else "bin")


def exe(name: str) -> str:
    return str(VENV_BIN / (name + (".exe" if os.name == "nt" else "")))


def ensure_drt_profile() -> None:
    """drt reads ~/.drt/profiles.yml; point its data_loop profile at our warehouse."""
    path = Path.home() / ".drt" / "profiles.yml"
    path.parent.mkdir(exist_ok=True)
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    data = data or {}
    data["data_loop"] = {"type": "duckdb", "database": WAREHOUSE.as_posix()}
    path.write_text(yaml.safe_dump(data), encoding="utf-8")


def step(label: str, argv: list[str], cwd: Path | None = None, env: dict | None = None) -> None:
    print(f"\n=== {label} ===")
    subprocess.run(argv, cwd=str(cwd) if cwd else None, env={**os.environ, **(env or {})}, check=True)


def main() -> int:
    ensure_drt_profile()
    step("dlt  -> load raw.orders", [sys.executable, str(ROOT / "ingest" / "pipeline.py")])
    step("dbt  -> model revenue_by_plan", [exe("dbt"), "run"], cwd=ROOT / "transform",
         env={"DBT_PROFILES_DIR": "."})
    step("drt  -> activate to JSON", [exe("drt"), "run"], cwd=ROOT / "activate",
         env={"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
    print("\nLoop complete: activate/output/revenue_by_plan.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
