# Decision disputes · how should a disputed AI decision be decided again?

Experiment 09 compares four ways to handle a dispute about an AI expense decision: continue the
conversation, continue it with a guard instruction, decide again in a fresh call, or pass on
only the new documents. See the [design](../../docs/experiment09_decision_disputes_design.md)
and the pre-registered [protocol](protocol.md).

| File | Purpose |
|---|---|
| `disputes.md` | The dispute rule, inserted into Experiment 08's policy |
| `challenges.yaml` | Every dispute, attachment and hand-worked gold answer |
| `disputes.py` | Loads and validates them, and expands them into challenges for each case |
| `prompts.py` | The first decision, the guard and the four arms |
| `proposal.py` | Deterministic schedule and manifest freezer |
| `analysis.py` | Sealed-ledger replay, scoring and the primary verdict |
| `../../scripts/acquire_decision_disputes.py` | One-shot dispatcher, refused without an approved frozen scope |

The cases, policy, engine, schema and grader come from
[Experiment 08](../workflow_decomposition/README.md) and are unchanged.

## Offline commands

Print every dispute with the answer it should get, and check the hand-worked gold:

```powershell
uv run --offline python -m experiments.decision_disputes show --scope evaluation
```

```powershell
uv run --offline python -m experiments.decision_disputes plan --scope development
```

```powershell
uv run --offline pytest tests/test_decision_disputes.py -q
```

## Live run (owner only)

The development pilot was sent from `52afd12` and is retired. The evaluation scope is not frozen
and cannot be sent. Once it is, a run needs `OPENAI_API_KEY` in the owner's environment and a
clean checkout at the reviewed revision:

```powershell
uv run python -m scripts.acquire_decision_disputes --scope evaluation --approval <digest> --reviewed-revision <sha> --cap-usd 8.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits
```

Requests are sent one at a time with no retries. A run can be sent only once.

Scoring is offline. The pilot's ledger replays only from a checkout of `52afd12`:

```powershell
uv run --offline python -m experiments.decision_disputes analyze results/redwood-disputes-development-r1 --scope development
```

Results stay under `results/`, which Git ignores.
