"""Leg 1 of the loop: dlt loads raw source data into the warehouse.

dlt is the *load* tool. Here it ingests a small orders feed into a DuckDB
warehouse under the ``raw`` schema. dbt then models it, and drt activates the
result -- one warehouse, three tools, the whole code-first loop.
"""

from __future__ import annotations

from pathlib import Path

import dlt

WAREHOUSE = str(Path(__file__).resolve().parent.parent / "warehouse.duckdb")

# A stand-in for a real source (an API, a CSV drop, a SaaS export). dlt would
# normally pull this from somewhere; the point here is the load, not the source.
ORDERS = [
    {"order_id": 1, "customer": "Ada Lovelace", "plan": "pro", "amount": 49.0, "country": "UK"},
    {"order_id": 2, "customer": "Alan Turing", "plan": "team", "amount": 199.0, "country": "UK"},
    {"order_id": 3, "customer": "Grace Hopper", "plan": "pro", "amount": 49.0, "country": "US"},
    {"order_id": 4, "customer": "Katherine Johnson", "plan": "enterprise", "amount": 999.0, "country": "US"},
    {"order_id": 5, "customer": "Edsger Dijkstra", "plan": "pro", "amount": 49.0, "country": "NL"},
    {"order_id": 6, "customer": "Barbara Liskov", "plan": "team", "amount": 199.0, "country": "US"},
    {"order_id": 7, "customer": "Donald Knuth", "plan": "enterprise", "amount": 999.0, "country": "US"},
]


@dlt.resource(name="orders", write_disposition="replace")
def orders():
    yield from ORDERS


def main() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="data_loop",
        destination=dlt.destinations.duckdb(WAREHOUSE),
        dataset_name="raw",
    )
    info = pipeline.run(orders())
    print(f"dlt: loaded {len(ORDERS)} orders into raw.orders ({WAREHOUSE})")
    print(info)


if __name__ == "__main__":
    main()
