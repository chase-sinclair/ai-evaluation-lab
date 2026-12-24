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
        account_of = {r["id"]: r["account_id"] for r in read("project")}
        place = {
            r["id"]: dict(
                project=names["project"][r["project_id"]],
                region=names["region"][r["region_id"]],
                kind=kind[r["sku_id"]],
                sku=r["sku_id"],
                account=account_of[r["project_id"]],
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
        self.rates, self.list_rates = (
            {
                (r["sku_id"], names["region"][r["region_id"]], r["first_day"]): Decimal(r[column])
                for r in read("price_schedule")
            }
            for column in ("contract_rate", "list_rate")
        )
        self.covered = {}
        for a in read("commitment_application"):
            key = a["contract_id"], int(latest[a["charge_id"]][1]["day"][5:7])
            self.covered[key] = self.covered.get(key, 0) + int(a["covered"])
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

    def done(self, project, *months):
        """Completed transactions, for one project or for all of them."""
        return Decimal(sum(n for p, m, n in self.output if project in (p, None) and m in months))


YEAR = range(1, 13)


def pilot(b: Books) -> dict[str, dict[str, Decimal]]:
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


def evaluation(b: Books) -> dict[str, dict[str, Decimal]]:
    def change(measure, **spans):
        return {name: measure(z) - measure(a) for name, (a, z) in spans.items()}

    out = {}
    scopes = dict(
        E01=((3,), dict(sku="0", region="West")),
        E02=((5,), dict(account="0", kind="compute")),
        E03=((10,), dict(resource="160")),
        E04=((4, 5, 6), dict(sku="0", region="South")),
        E05=((6,), dict(project="Project 16", kind="compute")),
        E06=((12,), dict(project="Project 32", kind="compute")),
    )
    for pair, (months, where) in scopes.items():
        out[pair] = {f.removesuffix("_cost"): b.total(f, *months, **where) for f in MONEY}
    ends = dict(january_to_december=(1, 12), november_to_december=(11, 12))
    out["E07"] = change(
        lambda m: b.total("units", m, kind="compute", region="East"),
        february_to_march=(2, 3),
        **ends,
    )
    out["E08"] = change(
        lambda m: b.total("list_cost", m, kind="network", region="West"),
        october_to_november=(10, 11),
        **ends,
    )
    out["E09"] = change(
        lambda m: b.total("effective", m, project="Project 18"), march_to_april=(3, 4), **ends
    )
    spans = dict(february=(2,), january=(1,), december=(12,), whole_year=YEAR)
    out["E10"] = {r: b.total("list_cost", *m, project="Project 27") for r, m in spans.items()}
    spans = dict(
        third_quarter=(7, 8, 9),
        first_quarter=(1, 2, 3),
        fourth_quarter=(10, 11, 12),
        whole_year=YEAR,
    )
    out["E11"] = {r: b.done("Project 5", *m) for r, m in spans.items()}
    north = dict(kind="network", region="North")
    days = dict(august_14="2025-08-14", january_1="2025-01-01", december_31="2025-12-31")
    out["E12"] = {r: b.total("units", *YEAR, day=d, **north) for r, d in days.items()}
    out["E12"]["whole_year"] = b.total("units", *YEAR, **north)
    east = [r for r in b.rows if (r["kind"], r["region"], r["month"]) == ("network", "East", 9)]
    cost = sum(r["list_cost"] for r in east)
    out["E13"] = dict(
        per_gb=cost / sum(r["units"] for r in east),
        per_day=cost / len({r["day"] for r in east}),
        per_resource=cost / len({r["resource"] for r in east}),
        per_charge=cost / len(east),
    )
    ten = [r for r in b.rows if (r["project"], r["month"]) == ("Project 10", 5)]
    cost = sum(r["contracted"] for r in ten)
    out["E14"] = dict(
        per_transaction=cost / b.done("Project 10", 5),
        per_day=cost / 31,
        per_day_with_usage=cost / len({r["day"] for r in ten}),
        per_resource=cost / len({r["resource"] for r in ten}),
        per_charge=cost / len(ten),
    )
    part = b.total("list_cost", 7, sku="0", region="East")
    out["E15"] = dict(
        of_all_east_usage=part / b.total("list_cost", 7, region="East"),
        of_all_sku_x_usage=part / b.total("list_cost", 7, sku="0"),
        of_all_usage=part / b.total("list_cost", 7),
    )
    part = b.total("contracted", 10, project="Project 8", kind="compute")
    out["E16"] = dict(
        of_all_project_8_usage=part / b.total("contracted", 10, project="Project 8"),
        of_all_compute_usage=part / b.total("contracted", 10, kind="compute"),
        of_all_usage=part / b.total("contracted", 10),
    )
    june = b.done("Project 2", 6)
    projects = {p for p, m, _ in b.output if m == 6}
    out["E17"] = dict(
        than_the_average_project=june - b.done(None, 6) / len(projects),
        than_its_average_month=june - b.done("Project 2", *YEAR) / 12,
    )
    compute = dict(kind="compute", region="East")
    august = b.total("list_cost", 8, **compute)
    out["E18"] = dict(
        than_in_may=august - b.total("list_cost", 5, **compute),
        than_in_july=august - b.total("list_cost", 7, **compute),
        than_in_west=august - b.total("list_cost", 8, kind="compute", region="West"),
        than_at_contracted_price=august - b.total("contracted", 8, **compute),
    )
    who = dict(project_41="Project 41", atlas="Atlas", project_1="Project 1", all_projects=None)
    out["E19"] = {r: b.done(p, 5) for r, p in who.items()}
    out["E20"] = {
        g.lower(): b.list_rates["18", g, "2025-01-01"] for g in ("North", "East", "West", "South")
    }
    out["E21"] = {f"r{r}": b.total("units", 6, resource=str(r)) for r in (253, 0, 3)}
    out["E21"]["all_compute"] = b.total("units", 6, kind="compute")
    out["E22"] = {f"k{k}": Decimal(b.covered[str(k), 4]) for k in (2, 3)}
    out["E22"]["both"] = out["E22"]["k2"] + out["E22"]["k3"]
    # Invoice IDs are the posting month followed by the two-digit account.
    ids = dict(invoice_905=("5", "9"), first_invoice=("0", "1"), last_invoice=("15", "13"))
    out["E23"] = {r: b.invoiced[key] for r, key in ids.items()}
    out["E23"]["all_invoices"] = sum(b.invoiced.values())
    november = {"sku_14": "14", "sku_x": "0", "sku_39": "39"}
    out["E24"] = {r: b.total("contracted", 11, sku=s, region="South") for r, s in november.items()}
    out["E24"]["all_skus"] = b.total("contracted", 11, region="South")
    return out


WORK_OUT = {"pilot": pilot, "evaluation": evaluation}


def both_routes(split: str, folder: Path) -> tuple[dict, dict]:
    """One snapshot's answers from the CSV exports, and from the reference SQL in the sandbox."""
    pairs = load(split)
    queries = {f"{p.id} {r}": p.sql(r) for p in pairs.values() for r in p.readings}
    results = sandbox(folder, queries)
    sql = {p.id: {r: number(results[f"{p.id} {r}"]) for r in p.readings} for p in pairs.values()}
    return WORK_OUT[split](Books(folder)), sql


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
