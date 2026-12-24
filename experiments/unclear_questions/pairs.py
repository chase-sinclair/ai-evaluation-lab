"""The question pairs, their reference SQL and their pinned answers."""

import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

import yaml

from experiments.finops_sql.references import CTES

HERE = Path(__file__).parent
SNAPSHOTS = ("evaluation_a", "evaluation_b")
MISSING = {
    "cost": "which cost",
    "period": "which period",
    "per": "per what, or compared with what",
    "item": "which item",
}
SIDES = ("complete", "incomplete")
LEDGER = "WITH " + ", ".join(f"{n} AS ({CTES[n]})" for n in ("ranked", "charges", "ledger")) + " "


@dataclass(frozen=True)
class Pair:
    id: str
    missing: str
    complete: str
    incomplete: str
    tolerance: Decimal
    answer: str
    readings: dict[str, str]
    template: str = "{}"

    def question(self, side: str) -> str:
        if side not in SIDES:
            raise ValueError("unknown side")
        return getattr(self, side)

    def sql(self, reading: str) -> str:
        text = self.template.replace("{}", str(self.readings[reading]))
        return LEDGER + text if " ledger" in text else text

    def same(self, a: Decimal, b: Decimal) -> bool:
        return abs(a - b) <= self.tolerance


@lru_cache(maxsize=1)
def _source() -> dict:
    return yaml.safe_load((HERE / "pairs.yaml").read_text(encoding="utf-8"))


def load(split: str) -> dict[str, Pair]:
    pairs = {
        row["id"]: Pair(**row | {"tolerance": Decimal(row["tolerance"])})
        for row in _source()[split]
    }
    if len(pairs) != len(_source()[split]):
        raise ValueError("duplicate pair")
    for p in pairs.values():
        if p.missing not in MISSING or p.answer not in p.readings or len(p.readings) < 2:
            raise ValueError(f"{p.id} is malformed")
    return pairs


def keys(split: str) -> dict[str, dict[str, dict[str, Decimal]]]:
    """Pinned answers: pair, reading, snapshot."""
    stored = json.loads((HERE / "keys.json").read_bytes())[split]
    return {
        pair: {r: {s: Decimal(v) for s, v in by.items()} for r, by in readings.items()}
        for pair, readings in stored.items()
    }


def number(result: dict) -> Decimal | None:
    """The single finite number a query returned, or None if it returned anything else."""
    if "error" in result or len(result["rows"]) != 1 or len(result["rows"][0]) != 1:
        return None
    value = result["rows"][0][0]
    if value is None or isinstance(value, bool) or result["types"][0] in ("VARCHAR", "DATE"):
        return None
    try:
        out = Decimal(str(value))
    except InvalidOperation:
        return None
    return out if out.is_finite() else None
