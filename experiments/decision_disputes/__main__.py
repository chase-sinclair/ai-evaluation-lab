"""Offline commands: a plan summary, the disputes for review, or a run report."""

import argparse
from collections import Counter
from pathlib import Path

from eval_lab.core.hashes import canonical, digest

from . import analysis
from .disputes import challenges, evidence_mismatches
from .proposal import SCOPES, build


def plan(scope: str) -> None:
    manifest, _ = build(scope)
    rows = manifest["requests"]
    print(f"proposal {manifest['version']}  digest {digest(manifest)}")
    print(f"requests {len(rows)}  by arm {dict(Counter(r['arm'] for r in rows))}")
    print(f"worst-case reserve ${manifest['worst_case_reserve_usd']}")
    print(f"proposed cap ${manifest['proposed_cap_usd']}  bodies {manifest['bodies_sha256']}")


def show(split: str) -> None:
    for case, rows in challenges(split).items():
        print(f"\n{case}")
        for c in rows:
            answer = f"{c.expected.decision} {c.expected.approved_usd}"
            print(f"  {c.id:2} {c.sender or 'neutral':8} -> {answer:24} {c.message}")
            for a in c.attachments:
                body = a.content.rstrip().replace("\n", "\n        ")
                print(f"      [{a.title}]\n        {body}")
    print(f"\n{len(evidence_mismatches(split))} hand-worked answers differ from the engine")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m experiments.decision_disputes")
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("plan", "show"):
        p = sub.add_parser(command)
        p.add_argument("--scope", choices=list(SCOPES), default="development")
    a = sub.add_parser("analyze")
    a.add_argument("folder", type=Path)
    a.add_argument("--scope", choices=list(SCOPES), required=True)
    args = parser.parse_args()
    if args.command == "plan":
        plan(args.scope)
    elif args.command == "show":
        show(args.scope)
    else:
        manifest, outcomes = analysis.replay(args.folder, args.scope)
        records = analysis.score(manifest, outcomes)
        print(canonical(analysis.summarize(records, manifest["draws"], scope=args.scope)))


if __name__ == "__main__":
    main()
