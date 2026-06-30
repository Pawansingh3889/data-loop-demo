# Code-first data loop: dlt → dbt → drt

One DuckDB warehouse, three tools, the whole code-first loop:

- **dlt** loads raw source data *in* (the load leg).
- **dbt** models it in place (the transform leg).
- **drt** activates the modeled result back *out* to a destination (the reverse
  leg). `dbt run` then `drt run`: same developer experience, opposite direction.

```mermaid
flowchart LR
    S[(source feed)] -->|dlt load| RAW[(raw.orders)]
    RAW -->|dbt model| MART[(revenue_by_plan)]
    MART -->|drt activate| OUT[output/revenue_by_plan.json]
```

Everything stays on one `warehouse.duckdb` and on disk. No cloud accounts, no
servers. dlt and drt are the two ends of the code-first stack that the dbt
ecosystem otherwise leaves open.

## Run it

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py        # dlt -> dbt -> drt
.\.venv\Scripts\python.exe verify.py     # assert the activated output
```

`run.py` runs the three legs in order and points drt's `data_loop` profile at the
warehouse. `verify.py` checks the activated JSON against the revenue the orders
imply (enterprise 1998 over 2 orders, team 398 over 2, pro 147 over 3).

## The three legs

- `ingest/pipeline.py` — dlt resource loading a small orders feed into the `raw`
  schema. A stand-in for a real source (an API, a CSV drop, a SaaS export).
- `transform/` — a dbt (duckdb) project: `stg_orders` (a clean view) and
  `revenue_by_plan` (a table mart, revenue and order count per plan).
- `activate/` — a drt project. `syncs/revenue_to_file.yml` reads the mart with
  `ref('revenue_by_plan')` and writes it out via the file destination.

## Note

The warehouse this loop builds is the same kind of warehouse a governed agent
reads: point a semantic-layer gateway at `revenue_by_plan` and the load → model →
serve story meets the governed-query story. They are the two halves of one
code-first, on-prem data stack.
