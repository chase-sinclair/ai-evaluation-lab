# Experiment 08 design · where should policy logic live?

**Status:** development pilot sent and scored on December 1 (80 of 80 completed, $0.0886).
One manual clarification followed. The independent gold check by `gemini-4-neon` agreed
with all 36 evaluation gold answers ($2.16). The protocol gained a ceiling rule and a
headline secondary, and the evaluation ran once at `a2251a5` ($0.655). The primary criterion
was not held: the hybrid scored below the single call for both models. [Results](experiment08_scored_results.md) [Protocol](../experiments/workflow_decomposition/protocol.md) · [Package](../experiments/workflow_decomposition/README.md)

The number 08 is the Lab's internal sequence; 07 is the Claude replication. Portfolio
numbering is decided at publication.

## Question

A team automating a policy-heavy workflow can put the whole policy in one prompt, split the
work into two LLM calls, keep the LLM on extraction and move every rule into code, or add a
self-critique pass. This study runs all four on the same claims and models. The workload is
travel and expense audit for a fictional company, Redwood Industrial. It needs both reading
of messy receipts and notes and exact multi-rule arithmetic.

## What the study can and cannot show

The hybrid arm's rule step is the same code that checks the gold answers, so it cannot make a
rules error. It is right exactly when extraction gets every decision-relevant fact right.
Every case was written to fit the schema. So the headline contrast compares one model's
end-to-end errors with the same model's extraction errors. It does not measure:

- the cost of writing and maintaining the policy code;
- bugs in that code;
- claims the schema cannot express.

The most informative contrast is C against B. Both receive the same extracted facts; only
the party applying the rules differs.

## Changes from the first draft

The first draft came from another assistant and was reviewed on November 30. These changes
address that review.

| Area | First draft | This design | Why |
|---|---|---|---|
| Gold answers | `gold_output == engine(gold_facts)` | Worked by hand from the manual, checked against the engine, then re-derived independently before the evaluation freeze | Gold computed by the engine is true by construction and hides any gap between the engine and the manual. The bias would favour the hybrid. |
| Manual | 12 rules in a table | A numbered calculation procedure with definitions, fixed rounding points and an explicit output contract | The draft left the base for R02, the tip base, nightly vs average room caps, tax splits and the expense date for lodging undefined. |
| `triggered_rules` | "Rules that changed the outcome" | A rejection or escalation lists every reject or escalate rule that is met and no deductions. A partial approval lists each deduction rule above $0.00 | Removes the ambiguity in every precedence-collision case. |
| Currency | Per-line rounding, claimed total undefined | Claimed amount is the sum of the converted lines, tax and tip | Otherwise conversion rounding alone can flip a full approval to a partial one. |
| Schema | No home-office category; one tax field for lodging; `meal_type` duplicated the counts | `home_office` added; room tax per night as line items; meal type derived from counts; a `personal` flag on every item | R08 and two draft cases could not be represented. |
| R06, R10, R11, R12 | Personal nights under R06; R10 had a $75 variant; R11 covered equipment and software only | Personal items all fall under R12; R10 covers the $250 pre-approval threshold only; R11 also covers home office | One rule per idea, and the draft's stipend-plus-pending collision needs R11 on home office. |
| Primary metric | Decision, amount and rule set | Decision and amount (financial correctness); rule set reported as secondary | The business question is money, and rule tags are the most convention-bound part. |
| Output format | Prompt-only JSON | Strict JSON-schema structured outputs on every call | 006 and 007 already measured format reliability. Prompt-only output would penalize the larger extraction schema, B and C, more than A and D. |
| Draws | One draw on 36 cases | Three draws on 36 cases | Cases cost authoring and review time; draws cost dollars. Three draws match 006 and 007 and give a per-draw criterion. |
| Development | Offline prompt validation on 8 cases | An approved live pilot on 10 development cases before the evaluation freeze | Offline checks cannot find broken prompts or output limits. Experiment 004 lost most of its first run to a 512-token limit. |
| Stage two | Sent if stage one was parseable | D runs on any completed A text. B runs only on facts that pass strict validation. Bodies are built from sealed text by frozen code, bounded by a template hash and byte allowance | Pre-registers the behaviour on malformed drafts and keeps B and C on identical facts. Experiment 003 approved stage-two bodies separately; this design binds them by code instead. |
| Models | Option 1 recommended | `gpt-6-luna` and `gpt-6.1-sol` only | No new credential. Claude wrote the policy, cases and gold, so no Claude model is under test. |
| Numbering | `experiment07_*` | `experiment08_*` | Experiment 07 is the Claude replication. |

## Arms and cases

See the [protocol](../experiments/workflow_decomposition/protocol.md) for the arms, stage-two
rules, cases, scoring and criteria. In brief:

- Arm A sends the manual and raw claim in one call. Arm B extracts facts (X), then
  adjudicates them in a second call. Arm C runs the policy engine on X's facts. Arm D sends a
  self-critique of A's draft. Each unit is four API calls: A, X, D and B.
- There are 10 development and 36 evaluation cases. All are original synthetic claims in
  USD, EUR, GBP, CAD and JPY, with receipt text in English, French, German and Japanese. The
  evaluation set is balanced across six buckets and covers every rule and decision type.
- **Primary criterion:** within each model, arm C's financial-correct count exceeds arm A's in
  every draw, for both models.

## Budget

Rates are the verified November 15 standard rates already used in 006: Luna $0.10 input and
$0.50 output, Sol $2.00 and $10.00 per million tokens. The manual is about 2,300 tokens and
the fact definitions about 850.

| Scope | Requests | Worst-case reserve | Expected | Proposed cap |
|---|---|---|---|---|
| Development pilot | 80 | $12.39 | about $0.30–0.70 | $2.00 |
| Evaluation | 864 | $133.95 | about $1, from the pilot | $5.00 |

The worst case assumes every request uses all 25,000 output tokens. As in 006, the guard
sends a request only if accounted spend plus that request's worst case stays within the cap.
The largest single request's worst case is $0.32.

## Gates

1. Owner approves this design and the frozen development digest, revision and cap.
2. Development pilot. Prompts, output limits and manual wording may change from its results.
   Cases and gold answers may not.
3. Independent gold check of E01–E36 from the manual alone, by the owner or a model from a
   family outside the matrix. Claude wrote the cases, so it cannot do this check. The owner
   chose `gemini-4-neon`; the owner rules on every disagreement.
4. Freeze the evaluation proposal; owner approves digest, revision, rates and cap.
5. One-shot sealed run, then offline replay and scoring.

## Limitations

- Synthetic claims written by an LLM, with one expense per claim.
- One provider and one reasoning effort.
- The hand derivations and the engine have the same author, which is why gate 3 exists.
- With 36 cases, bucket-level differences are descriptive only.
