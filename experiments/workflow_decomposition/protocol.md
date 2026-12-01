# Protocol · where should policy logic live?

Pre-registered before any live request. The full rationale is in
[the design](../../docs/experiment08_workflow_decomposition_design.md).

## Question

For a written, codifiable expense policy applied to messy receipts and notes, does moving the
rules out of the prompt and into code raise accuracy against the same model doing everything
in one call? And what do a second LLM step or a self-critique pass add?

## What this measures, and what it does not

Arm C's rule step is the same code that checks the gold answers, so it cannot make a rules
error. Arm C is right exactly when the extractor gets every fact that matters right. The
contrast between C and A therefore measures one model's end-to-end errors against the same
model's extraction errors. It does not measure the cost of writing or maintaining policy
code, or claims the schema cannot express. Every case was chosen to fit the schema.

## Arms

Each unit is one case, one model and one draw.

| Arm | Calls | What it receives |
|---|---|---|
| A · monolith | 1 | Manual (facts and rules), the raw claim and its metadata |
| B · LLM pipeline | X, then B | X: fact definitions and the raw claim. B: manual, X's validated facts, metadata |
| C · hybrid | X, then code | The policy engine on X's validated facts |
| D · self-critique | A, then D | Manual, the raw claim, metadata and A's output text |

A, X and the critique and adjudication calls use the same model, medium reasoning effort,
25,000 output tokens, standard tier and strict JSON-schema structured outputs. Arms B and C
share the same extraction, so B and C differ only in who applies the rules.

**Stage two.** D is sent whenever A completed with text, even if that text is not a valid
decision. B is sent only when X's output passes strict validation. Otherwise the call is
skipped and the arm fails. Stage-two bodies are built by frozen code from sealed text.

## Cases

10 development cases (D01 to D10) and 36 evaluation cases (E01 to E36), all original and
synthetic. Evaluation buckets: 6 clean approvals, 6 single-rule deductions, 8 compounding
cases, 6 rejections, 6 escalations, 4 precedence collisions. Gold facts and decisions were
worked by hand from the manual and must match the engine. An owner, or a reviewer from a
model family not under test, re-derives the evaluation answers from the manual alone before
the evaluation proposal is frozen.

## Scoring

**Primary metric: financial correctness.** The decision and the approved amount both match,
to the cent. Every scheduled unit is in the denominator. A missing, malformed, refused,
exhausted, skipped or unsent output is incorrect.

**Primary criterion.** Within each model, arm C's financial-correct count exceeds arm A's in
every draw. It holds only if it holds for both models.

**Ceiling rule** (amended before the evaluation freeze). Each model's result is one of three:

- *held*: C exceeds A in every draw;
- *inconclusive at the ceiling*: every draw where C does not exceed A is a tie with A at 35 or
  36 of 36, so C had at most one case to gain;
- *not held*: anything else, including any draw where C scores below A.

Overall, the criterion holds if it holds for both models. It is not held if either model is
not held. Otherwise it is inconclusive at the ceiling, which is reported as no measurable
headroom, not as evidence against moving rules into code.

**Headline secondary** (amended before the evaluation freeze): luna's arm C against sol's arm
A. The report gives each one's financial-correct count, paired gains, losses and ties,
usage-priced cost, cost per financially correct decision, and the cost ratio. It is
descriptive and carries no pass or fail criterion.

**Secondary, reported alongside:**

- strict correctness (decision, amount and the exact set of triggered rules) and decision-only
  correctness;
- dollars overpaid, underpaid and withheld against the gold payout;
- paired gain, loss and tie counts for C vs A, B vs A, C vs B and D vs A in each model, and
  for Luna C against Sol A and Sol D;
- extraction field errors, and a 2 × 2 of extraction outcome (facts give the right decision or
  not) against B's correctness;
- critique transitions: fixes, fixes from a failed draft, regressions, both right, both wrong;
- usage-priced cost per arm, cost per financially correct decision, and median serial API
  seconds. Arm B costs X + B, C costs X, D costs A + D.

Bucket-level counts are descriptive. With 36 cases they support no claims on their own.

## Sequence and gates

1. **Development pilot.** 10 cases × 2 models × 4 calls = 80 requests, one draw. Owner
   approves the frozen digest and cap first. Its outputs may change prompts, output limits and
   the manual's wording. They may not change evaluation cases or gold answers.
2. **Independent gold check** of the evaluation cases from the manual alone. The owner chose
   `gemini-4-neon`, outside the matrix's model family, at thinking level high. It gets one
   blinded request per case with the manual, note, receipt and metadata, and returns its
   working, facts and decision. `gold_check.py` compares them mechanically. The owner rules
   on every disagreement, and only the owner may change a gold answer. A changed gold answer
   is recorded with the reason before the evaluation freeze. If the dispatcher stops on a
   software fault, the owner may approve a later attempt. It resends all 36 frozen requests
   to a new folder, and the $10.00 cap covers every attempt. Only the completed attempt is
   reviewed; earlier ledgers are kept.
3. **Evaluation freeze.** 36 cases × 2 models × 3 draws × 4 calls = 864 requests. Owner
   approves the digest, revision, current rates and cap.
4. **One-shot run, sealed.** No retries, no resumption. A guard stop leaves later units unsent.
5. **Offline replay and scoring** with `python -m experiments.workflow_decomposition analyze`.

## Changes from the development pilot

The pilot was sent once from `3e6bc0f` on December 1 and is retired. Its sealed ledger
replays only at that revision. One change followed from it:

- **`personal` flag wording (`facts.md`).** The clause "items the employee says are for …
  themself" let a solo business meal read as personal. On D01, luna's extraction marked all
  three items of "Dinner on my own after the Columbus plant walkthrough" personal, so B and C
  rejected the claim under R12. The clause now covers goods only, and the definitions state
  that a meal, lodging night or trip during business travel is not personal because the
  employee was alone. Every arm sees `facts.md`. Four evaluation notes use the same
  phrasing. No case, gold fact or gold decision changed.

Not changed: the critique task, the output limit and the primary criterion. Luna's critique
moved D01 from the correct $47.36 to the $50.00 meal cap. R05 already says a deduction
applies only above the cap, so tuning the critique prompt to this one case would favour arm D.

## Amendments before the evaluation freeze

Made on December 1, after the independent gold check and before any evaluation request.
No evaluation output from the models under test had been seen.

- **Ceiling rule.** In the pilot, arm A scored 10 of 10 for both models, and the independent
  check solved all 36 evaluation cases. A tie at the top would otherwise read as the criterion
  failing. The strict criterion itself is unchanged; the rule only separates a tie at the
  ceiling from a real shortfall.
- **Headline secondary.** Luna's arm C against sol's arm A, with cost per correct decision.
  It was already a reported pair, and it is now named in advance as the headline comparison.
- **Proposed cap** lowered from $15.00 to $5.00. The pilot implies about $0.96 for 864
  requests. A guard stop ends this one-shot run, so the cap keeps about five times that.

## Limitations

Synthetic claims written by an LLM, one expense per claim, one provider, one reasoning effort.
The hand derivations and the engine have the same author. Results say nothing about policies
that need judgment the code cannot encode.
