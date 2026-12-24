"""Work out every pinned answer a second time, from the CSV exports and without SQL.

The reference SQL in `pairs.yaml` selects by numeric ID. This code selects by name and shares no
query with it. `check` compares the two and the pinned file on both snapshots.
"""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from pathlib import Path

from experiments.finops_sql.v3.grading import sandbox

from .pairs import HERE, SNAPSHOTS, load, number

ROOT = HERE.parents[1] / ".verification" / "finops-verified"
MONEY = ("billed", "effective", "contracted", "list_cost")


class Books:
    """Usage charges at their latest revision, joined to names in plain Python."""

    def __init__(self, folder: Path):
        def read(table):
            with (folder / f"{table}.csv").open(encoding="utf8", newline="") as f:
                yield from csv.DictReader(f)

        names = {
            t: {r["id"]: r["name"] for r in read(t)} for t in ("region", "project", "service_class")
        }
        service = {r["id"]: names["service_class"][r["class_id"]] for r in read("service")}
        kind = {r["id"]: service[r["service_id"]] for r in read("sku")}
        place = {
            r["id"]: dict(
                project=names["project"][r["project_id"]],
                region=names["region"][r["region_id"]],
                kind=kind[r["sku_id"]],
            )
            for r in read("resource")
        }
        units = {r["id"]: int(r["units"]) for r in read("usage_day")}
        latest = {}
        for c in read("charge_revision"):
            rank = (int(c["revision"]), c["arrived"], int(c["export_id"]))
            if c["charge_id"] not in latest or rank > latest[c["charge_id"]][0]:
                latest[c["charge_id"]] = (rank, c)
        self.rows = [
            place[c["resource_id"]]
            | {k: Decimal(c[k]) for k in MONEY}
            | dict(
                month=int(c["day"][5:7]),
                units=units[c["meter_id"]],
                resource=c["resource_id"],
                day=c["day"],
            )
            for _, c in latest.values()
            if c["category"] == "usage"
        ]
        self.output = [
            (names["project"][r["project_id"]], int(r["day"][5:7]), int(r["transactions"]))
            for r in read("output_day")
        ]
        self.rates = {
            (r["sku_id"], names["region"][r["region_id"]], r["first_day"]): Decimal(
                r["contract_rate"]
            )
            for r in read("price_schedule")
        }
        # Invoice totals come from the latest charges, not from the invoice control column.
        account = {r["id"]: (r["account_id"], r["posting_month"]) for r in read("invoice")}
        self.invoiced = {}
        for _, c in latest.values():
            key = account[c["invoice_id"]]
            self.invoiced[key] = self.invoiced.get(key, Decimal(0)) + Decimal(c["billed"])

    def total(self, field, *months, **where):
        return Decimal(
            sum(
                r[field]
                for r in self.rows
                if r["month"] in months and all(r[k] == v for k, v in where.items())
            )
        )

    def done(self, project, month):
        return Decimal(sum(n for p, m, n in self.output if p == project and m == month))


def work_out(b: Books) -> dict[str, dict[str, Decimal]]:
    out = {}
    compute = dict(kind="compute", region="South")
    bases = {f.removesuffix("_cost"): f for f in MONEY}
    out["P1"] = {r: b.total(f, 9, **compute) for r, f in bases.items()}
    out["P2"] = {r: b.total(f, 11, project="Atlas") for r, f in bases.items()}
    north = dict(kind="storage", region="North")
    spans = dict(january_to_december=(1, 12), november_to_december=(11, 12))
    out["P3"] = {
        r: b.total("units", z, **north) - b.total("units", a, **north)
        for r, (a, z) in (spans | dict(april_to_may=(4, 5))).items()
    }
    out["P4"] = {
        r: b.done("Project 12", z) - b.done("Project 12", a)
        for r, (a, z) in (spans | dict(august_to_september=(8, 9))).items()
    }
    cost = b.total("contracted", 8, project="Project 12")
    august = [r for r in b.rows if r["month"] == 8 and r["project"] == "Project 12"]
    out["P5"] = dict(
        per_resource=cost / len({r["resource"] for r in august}),
        per_transaction=cost / b.done("Project 12", 8),
        per_calendar_day=cost / 31,
        per_day_with_usage=cost / len({r["day"] for r in august}),
        per_charge=cost / len(august),
    )
    atlas = dict(kind="compute", project="Atlas")
    cost = b.total("effective", 9, **atlas)
    out["P6"] = dict(
        per_transaction=cost / b.done("Atlas", 9), per_hour=cost / b.total("units", 9, **atlas)
    )
    out["P7"] = {f"sku_{s}": b.rates[str(s), "West", "2025-07-01"] for s in (12, 0, 39)}
    out["P7"]["blended"] = b.total("contracted", 8, region="West") / b.total(
        "units", 8, region="West"
    )
    out["P8"] = {f"account_{a}": b.invoiced[str(a), "9"] for a in (3, 0, 1)}
    out["P8"]["all_accounts"] = sum(v for (_, month), v in b.invoiced.items() if month == "9")
    return out


def both_routes(split: str, folder: Path) -> tuple[dict, dict]:
    """One snapshot's answers from the CSV exports, and from the reference SQL in the sandbox."""
    pairs = load(split)
    queries = {f"{p.id} {r}": p.sql(r) for p in pairs.values() for r in p.readings}
    results = sandbox(folder, queries)
    sql = {p.id: {r: number(results[f"{p.id} {r}"]) for r in p.readings} for p in pairs.values()}
    return work_out(Books(folder)), sql


def derive(split: str, root: Path = ROOT) -> tuple[dict, list[str]]:
    """Answers from the Python route, and every disagreement with the SQL route."""
    found, problems = {}, []
    with ProcessPoolExecutor(len(SNAPSHOTS)) as pool:
        jobs = {s: pool.submit(both_routes, split, root / s) for s in SNAPSHOTS}
        routes = {s: job.result() for s, job in jobs.items()}
    for snapshot, (python, sql) in routes.items():
        if {k: set(v) for k, v in python.items()} != {k: set(v) for k, v in sql.items()}:
            raise ValueError("the two routes cover different readings")
        for pair, readings in python.items():
            for r, a in readings.items():
                b = sql[pair][r]
                if b is None or abs(a - b) > Decimal("0.0000001") * max(1, abs(a)):
                    problems.append(f"{snapshot} {pair} {r}: Python {a}, SQL {b}")
                pinned = format(a.quantize(Decimal(1).scaleb(-9)).normalize(), "f")
                found.setdefault(pair, {}).setdefault(r, {})[snapshot] = pinned
    return found, problems


def write(split: str) -> list[str]:
    found, problems = derive(split)
    if not problems:
        path = HERE / "keys.json"
        stored = json.loads(path.read_bytes()) if path.exists() else {}
        path.write_text(
            json.dumps(stored | {split: found}, indent=1) + "\n", encoding="utf-8", newline="\n"
        )
    return problems


def check(split: str) -> list[str]:
    found, problems = derive(split)
    if json.loads((HERE / "keys.json").read_bytes())[split] != found:
        problems.append("keys.json differs from the recomputed answers")
    return problems
