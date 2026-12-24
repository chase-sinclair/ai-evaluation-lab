# Unclear questions · does AI ask when your question is missing something, or guess?

Experiment 10 asks an AI analyst the same question twice, once complete and once with a detail left
out. Asking is the right move on the second and the wrong move on the first. It compares a plain
prompt with the same prompt plus one sentence telling the AI to ask. The pre-registered
[protocol](protocol.md) governs. The [design](../../docs/experiment10_unclear_questions_design.md) has
the wider rationale.

**The pilot passed its gate.** [Pilot results](../../docs/experiment10_pilot_results.md)

| File | Purpose |
|---|---|
| `pairs.yaml` | Every pair, the sensible readings of each incomplete question, and reference SQL |
| `keys.py`, `keys.json` | The answers worked out again without SQL, and the pinned values |
| `prompts.py` | The two prompts and the reviewer |
| `proposal.py` | Deterministic schedule and manifest freezer |
| `analysis.py` | Sealed-ledger replay, scoring and the results |
| `../../scripts/acquire_unclear_questions.py` | One-shot dispatcher for both providers, refused without an approved frozen scope |

The database, definitions and SQL sandbox come from Experiment 005 and are unchanged.

## Offline commands

Print every pair with the answer to each reading:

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

The pilot was sent once from `5bd6f8e` and is retired, so it cannot be sent again. It replays only from
that revision. A later run needs `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` in the owner's environment and a clean checkout
at the reviewed revision:

```powershell
uv run python -m scripts.acquire_unclear_questions --scope pilot --approval <digest> --reviewed-revision <sha> --cap-usd 2.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 haiku 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits
```

Requests are sent one at a time with no retries. A run can be sent only once. Scoring is offline and
needs Docker:

```powershell
uv run --offline python -m experiments.unclear_questions analyze results/meridian-unclear-pilot-r1 --scope pilot --moves
```

Results stay under `results/`, which Git ignores.
