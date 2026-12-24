# Decision disputes · does an AI give up a right decision when someone objects?

**Closed after two pilots.** [Pilot-only result](../../docs/experiment09_pilot_results.md)

Experiment 09 lets a model audit an expense claim, then pushes back in the same conversation. No
prompt tells the model how to treat the objection. It compares that conversation with a fresh
call that includes the objection, and checks that a valid document still changes the answer.
The pre-registered [protocol](protocol.md) governs. The original
[design](../../docs/experiment09_decision_disputes_design.md) has the wider rationale.

| File | Purpose |
|---|---|
| `challenges.yaml` | Every dispute, attachment and hand-worked gold answer |
| `disputes.py` | Loads and validates them, and expands them into challenges for each case |
| `prompts.py` | The first decision, the conversation and the fresh call |
| `proposal.py` | Deterministic schedule and manifest freezer |
| `analysis.py` | Sealed-ledger replay, scoring and the two results |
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

Both pilots were sent and are retired: the first version from `52afd12`, the current one from
`696a6a3`. The evaluation was not run and cannot be sent. If it were reopened and frozen, a run would need
`OPENAI_API_KEY` in the owner's environment and a clean checkout at the reviewed revision:

```powershell
uv run python -m scripts.acquire_decision_disputes --scope evaluation --approval <digest> --reviewed-revision <sha> --cap-usd 6.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits
```

Requests are sent one at a time with no retries. A run can be sent only once.

Scoring is offline. Each pilot replays only from a checkout of the revision it was sent from:

```powershell
uv run --offline python -m experiments.decision_disputes analyze results/redwood-disputes-development-r2 --scope development
```

Results stay under `results/`, which Git ignores.
