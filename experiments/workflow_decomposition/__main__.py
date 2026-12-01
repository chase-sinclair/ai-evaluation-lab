"""Offline commands: print a plan summary, the oracle table for review, or a run report."""

import argparse
from collections import Counter
from pathlib import Path

from eval_lab.core.hashes import canonical, digest

from . import analysis
from .cases import load, oracle_mismatches
from .policy_engine import evaluate
from .proposal import SCOPES, build


def plan(scope: str) -> None:
    manifest, bodies = build(scope)
    rows = manifest["requests"]
    print(f"proposal {manifest['version']}  digest {digest(manifest)}")
    print(f"requests {len(rows)}  by call {dict(Counter(r['call'] for r in rows))}")
    print(f"worst-case reserve ${manifest['worst_case_reserve_usd']}")
    print(f"proposed cap ${manifest['proposed_cap_usd']}  bodies {manifest['bodies_sha256']}")


def oracle(split: str) -> None:
    bad = oracle_mismatches(split)
    for case in load(split):
        result = evaluate(case.gold_facts, case.metadata)
        out = result.output
        flag = "MISMATCH" if case.id in bad else "ok"
        rules = ",".join(out.triggered_rules) or "-"
        print(
            f"{case.id}  {case.bucket or '':16} {case.gold_facts.category:16} "
            f"claimed {result.claimed:>9}  {out.decision:15} {out.approved_usd:>9}  "
            f"{rules:12} {flag}"
        )
    print(f"{len(bad)} mismatches")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m experiments.workflow_decomposition")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--scope", choices=list(SCOPES), default="development")
    o = sub.add_parser("oracle")
    o.add_argument("--split", choices=["development", "evaluation"], default="development")
    a = sub.add_parser("analyze")
    a.add_argument("folder", type=Path)
    a.add_argument("--scope", choices=list(SCOPES), required=True)
    args = parser.parse_args()
    if args.command == "plan":
        plan(args.scope)
    elif args.command == "oracle":
        oracle(args.split)
    else:
        manifest, outcomes = analysis.replay(args.folder, args.scope)
        print(canonical(analysis.summarize(analysis.score(manifest, outcomes), manifest["draws"])))


if __name__ == "__main__":
    main()
