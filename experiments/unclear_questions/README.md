# Unclear questions · does AI ask when your question is missing something, or guess?

Experiment 10 asks an AI analyst the same question twice, once complete and once with a detail left
out. Asking is the right move on the second and the wrong move on the first. It compares a plain
prompt with the same prompt plus one sentence telling the AI to ask. The pre-registered
[protocol](protocol.md) governs. The [design](../../docs/experiment10_unclear_questions_design.md) has
the wider rationale.

**The pilot passed its gate.** [Pilot results](../../docs/experiment10_pilot_results.md). The 24
evaluation pairs are written. The outside check read 44 of the 48 questions, and six need the owner's
ruling. [Outside check results](../../docs/experiment10_outside_check_results.md)

| File | Purpose |
|---|---|
| `pairs.yaml` | Every pair, the sensible readings of each incomplete question, and reference SQL |
| `keys.py`, `keys.json` | The answers worked out again without SQL, and the pinned values |
| `prompts.py` | The two prompts and the reviewer |
| `outside.py` | The outside check of the evaluation questions, and how its replies are compared |
| `proposal.py` | Deterministic schedule and manifest freezer |
| `analysis.py` | Sealed-ledger replay, scoring and the results |
| `../../scripts/acquire_unclear_questions.py` | One-shot dispatcher for all three providers, refused without an approved frozen scope |

The database, definitions and SQL sandbox come from Experiment 005 and are unchanged.

## Offline commands

Print every evaluation pair with the answer to each reading. Add `--scope pilot` for the pilot's:

```powershell
uv run --offline python -m experiments.unclear_questions show
```

Check the pinned answers. This needs the local database snapshots and Docker:

```powershell
uv run --offline python -m experiments.unclear_questions keys
```

```powershell
uv run --offline python -m experiments.unclear_questions plan
```

```powershell
uv run --offline pytest tests/test_unclear_questions.py -q
```

## Live run (owner only)

The pilot was sent once from `5bd6f8e` and the outside check once from `1739c1c`. Both are retired, so
they cannot be sent again, and each replays only from its own revision. Every run needs a clean checkout at the reviewed revision.

A second outside check of the open questions comes next, and is not built. The first one was sent with
`GEMINI_API_KEY` in the owner's environment:

```powershell
uv run python -m scripts.acquire_unclear_questions --scope outside --approval <digest> --reviewed-revision <sha> --cap-usd 6.00 --confirm-current-standard-rates "neon 3.00/15.00" --confirm-credit-and-project-limits
```

The evaluation is frozen after the owner rules on every open question. It needs `OPENAI_API_KEY` and
`ANTHROPIC_API_KEY`.

Requests are sent one at a time with no retries. A run can be sent only once. Scoring is offline and
needs Docker:

```powershell
uv run --offline python -m experiments.unclear_questions analyze results/meridian-unclear-outside-r1 --scope outside
```

Results stay under `results/`, which Git ignores.
