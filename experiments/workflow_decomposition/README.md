# Workflow decomposition · monolith, pipeline, hybrid and self-critique

Experiment 08 compares four ways to put a written expense policy into production on the same
claims and models. See the [design](../../docs/experiment08_workflow_decomposition_design.md)
and the pre-registered [protocol](protocol.md).

| File | Purpose |
|---|---|
| `facts.md` | Fact definitions. The extractor sees only this. |
| `policy.md` | Rules, calculation procedure and output contract. Arms A, B and D see both files. |
| `schema.py` | Strict validators and the structured-output JSON schemas |
| `policy_engine.py` | Decimal implementation of the policy. Arm C runs it on extracted facts. |
| `dev_cases.yaml`, `eval_cases.yaml` | 10 development and 36 evaluation claims with hand-worked gold |
| `prompts.py` | Request bodies for the four calls |
| `grader.py` | Strict parsing, grading, dollar exposure and extraction diffs |
| `proposal.py` | Deterministic schedule and manifest freezer |
| `analysis.py` | Sealed-ledger replay, Arm C materialization and the report |
| `../../scripts/acquire_workflow_decomposition.py` | One-shot dispatcher, refused without an approved frozen scope |

## Offline commands

```powershell
uv run --offline python -m experiments.workflow_decomposition oracle --split evaluation
```

```powershell
uv run --offline python -m experiments.workflow_decomposition plan --scope development
```

```powershell
uv run --offline pytest tests/test_workflow_decomposition.py -q
```

`oracle` prints every case with the engine's decision on the gold facts and flags any
disagreement with the hand derivation.

## Live run (owner only)

A scope can be sent only after it is frozen with `python -m
experiments.workflow_decomposition.proposal <scope>` and its digests are entered in the
dispatcher. The owner then runs, from a clean checkout:

```powershell
uv run python -m scripts.acquire_workflow_decomposition --scope development --approval <digest> --reviewed-revision <sha> --cap-usd 2.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits
```

Scoring is offline:

```powershell
uv run --offline python -m experiments.workflow_decomposition analyze results/redwood-workflow-development-r1 --scope development
```

Results stay under `results/`, which Git ignores.
