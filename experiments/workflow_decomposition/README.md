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
| `gold_check.py`, `../../scripts/acquire_gold_check.py` | Independent gold check by `gemini-4-neon`: freezer, review and one-shot dispatcher |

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
uv run python -m scripts.acquire_workflow_decomposition --scope evaluation --approval <digest> --reviewed-revision <sha> --cap-usd 5.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits
```

The development pilot was sent from `3e6bc0f` and is retired. The evaluation scope is frozen
as `evaluation-r1`, with 864 requests and a proposed cap of $5.00.

Scoring is offline. The report gives each model's primary verdict under the ceiling rule and
the headline luna C against sol A comparison:

```powershell
uv run --offline python -m experiments.workflow_decomposition analyze results/redwood-workflow-evaluation-r1 --scope evaluation
```

Results stay under `results/`, which Git ignores.

## Independent gold check (owner only)

The owner sets `GEMINI_API_KEY` from a Google Cloud project with billing enabled. Gemini 4
Neon has no free tier, and paid-tier prompts are not used for training. From a clean
checkout at the reviewed revision:

```powershell
uv run python -m scripts.acquire_gold_check --approval <digest> --reviewed-revision <sha> --cap-usd <allowance> --confirm-current-standard-rates "neon 3.00/15.00" --confirm-paid-tier-billing --attempt <n>
```

Attempt 1 writes to `results/redwood-gold-check-r1`, and attempt `n` to
`results/redwood-gold-check-r1-attempt<n>`. A later attempt resends all 36 requests. It
requires every earlier attempt to be sealed, and its allowance plus their accounted spend
must stay within the $10.00 cap.

Review is offline. It verifies the seal and writes `review.md` beside the ledger, with both
derivations for every case that does not fully agree:

```powershell
uv run --offline python -m experiments.workflow_decomposition.gold_check review results/redwood-gold-check-r1-attempt2
```
