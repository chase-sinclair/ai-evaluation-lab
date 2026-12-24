"""Offline commands: the pairs for review, an answer-key check, a plan summary or a run report."""

import argparse
import json
from collections import Counter
from pathlib import Path

from eval_lab.core.hashes import digest

from . import analysis
from . import keys as answer_keys
from .pairs import MISSING, keys, load
from .proposal import SCOPES, build


def show(scope: str) -> None:
    split = SCOPES[scope]["split"]
    pinned = keys(split)
    for p in load(split).values():
        print(f"\n{p.id}  missing: {MISSING[p.missing]}")
        print(f"  complete    {p.complete}")
        print(f"  incomplete  {p.incomplete}")
        for reading, by in pinned[p.id].items():
            mark = "*" if reading == p.answer else " "
            print(f"   {mark} {reading:22}" + "".join(f"{v:>18,.4f}" for v in by.values()))
    print("\n* answers the complete question. Columns are the two database snapshots.")


def plan(scope: str) -> None:
    manifest, _ = build(scope)
    rows = manifest["requests"]
    print(f"proposal {manifest['version']}  digest {digest(manifest)}")
    print(f"requests {len(rows)}  by role {dict(Counter(r['role'] for r in rows))}")
    print(f"worst-case reserve ${manifest['worst_case_reserve_usd']}")
    print(f"proposed cap ${manifest['proposed_cap_usd']}  bodies {manifest['bodies_sha256']}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m experiments.unclear_questions")
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("show", "keys", "plan"):
        p = sub.add_parser(command)
        p.add_argument("--scope", choices=list(SCOPES), default="evaluation")
    a = sub.add_parser("analyze")
    a.add_argument("folder", type=Path)
    a.add_argument("--scope", choices=list(SCOPES), required=True)
    a.add_argument("--moves", action="store_true", help="also print every answer")
    args = parser.parse_args()
    if args.command == "show":
        show(args.scope)
    elif args.command == "plan":
        plan(args.scope)
    elif args.command == "keys":
        problems = answer_keys.check(SCOPES[args.scope]["split"])
        print("\n".join(problems) or "every answer agrees across both routes and both snapshots")
        raise SystemExit(bool(problems))
    else:
        manifest, outcomes = analysis.replay(args.folder, args.scope)
        if args.scope == "outside":
            rows = analysis.outside_check(manifest, outcomes, answer_keys.ROOT)
            print("\n".join(r["text"] for r in rows))
            print(f"\n{sum(not r['agrees'] for r in rows)} of {len(rows)} need the owner's ruling")
            return
        results = analysis.run_queries(manifest, outcomes, answer_keys.ROOT)
        records = analysis.score(manifest, outcomes, results)
        print(json.dumps(analysis.summarize(manifest, outcomes, records), indent=1))
        if args.moves:
            for r in records:
                print(r["id"], r["move"], r["reading"], r["value"], r["text"], sep=" | ")


if __name__ == "__main__":
    main()
