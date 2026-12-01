# Experiment 08 · scored results

*Scored offline from the sealed one-time evaluation run of December 1, 2026. Claude designed the study, wrote the cases, the fact contract and the policy engine. The gold answers were checked independently by `gemini-4-neon`, which agreed on all 36.*

## Answer

**Moving the policy into code did not raise accuracy. It lowered it, for both models. The pre-registered primary criterion was not held.** One call that reads the manual and decides was nearly perfect: `gpt-6.1-sol` was right on 108 of 108 decisions and `gpt-6-luna` on 107 of 108. The hybrid, where the model extracts facts and code applies the rules, scored 101 and 96. It lost 7 and 12 paired decisions to the single call and gained 1, on luna.

**The hybrid lost at the seam, not in the rules.** Its rule step cannot misapply a rule. Every one of its 19 misses came from facts that the code could not use or that were wrong. Seventeen of the 19 trace to gaps in the fact contract, which is the interface between the extractor and the code: a solo meal left without an attendee count, a receipt date with no year, and a decimal comma. The single call read around each of these, because it saw the whole manual and the claim metadata. The hybrid failed hard on them, because validated facts are all or nothing.

**The cheapest configuration was luna's single call.** It was right on 107 of 108 decisions at 14% of sol's single-call cost. The pre-registered headline, luna's hybrid against sol's single call, was cheaper still at 12% of the cost, but lost 12 decisions and gained none. A self-critique pass changed no decision for either model and roughly doubled the cost.

## Pre-registered criteria

| Criterion | Result |
|---|---|
| Primary: within each model, arm C's financial-correct count exceeds arm A's in every draw | **Not held.** Luna: C 32, 31, 33 against A 36, 36, 35. Sol: C 34, 34, 33 against A 36, 36, 36. |
| Ceiling rule: inconclusive if C only ties A at 35 or 36 of 36 | **Does not apply.** C scored below A in every draw for both models. |
| Headline secondary (descriptive): luna C against sol A | Luna C 96 of 108, sol A 108 of 108. 0 gains, 12 losses, 96 ties, at 12% of sol A's cost. |

## Results

Financially correct decisions (decision and approved amount both right, to the cent), out of 36 per draw and 108 per cell:

| Cell | Draws | Total | Strict | Overpaid | Withheld | Usage-priced cost | Cost per correct | Median serial seconds |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| luna · A single call | 36, 36, 35 | 107 | 104 | $211.70 | $0.00 | $0.0185 | $0.00017 | 2.6 |
| luna · B LLM pipeline | 34, 34, 35 | 103 | 98 | $423.40 | $914.24 | $0.0319 | $0.00031 | 5.9 |
| luna · C hybrid | 32, 31, 33 | 96 | 93 | $423.40 | $1,065.02 | $0.0161 | $0.00017 | 2.9 |
| luna · D self-critique | 36, 36, 35 | 107 | 104 | $211.70 | $0.00 | $0.0363 | $0.00034 | 5.4 |
| sol · A single call | 36, 36, 36 | 108 | 108 | $0.00 | $0.00 | $0.1326 | $0.00123 | 2.4 |
| sol · B LLM pipeline | 35, 35, 35 | 105 | 105 | $0.00 | $0.00 | $0.3204 | $0.00305 | 6.0 |
| sol · C hybrid | 34, 34, 33 | 101 | 101 | $0.00 | $81.66 | $0.1950 | $0.00193 | 3.5 |
| sol · D self-critique | 36, 36, 36 | 108 | 108 | $0.00 | $0.00 | $0.2667 | $0.00247 | 4.9 |

Strict also requires the exact set of triggered rules. Luna B underpaid $6.00 once. Arm B's cost is X plus B, C's is X, and D's is A plus D, so the cells share calls and do not add up to the run's total of $0.655. Withheld means money held back by a wrong rejection, escalation or failed answer on a claim that should have been paid.

**Paired transitions**, the same case and draw, 108 pairs each:

| Comparison | Gains | Losses | Ties |
|---|---:|---:|---:|
| luna: C against A | 1 | 12 | 95 |
| luna: B against A | 1 | 5 | 102 |
| luna: C against B | 1 | 8 | 99 |
| luna: D against A | 0 | 0 | 108 |
| sol: C against A | 0 | 7 | 101 |
| sol: B against A | 0 | 3 | 105 |
| sol: C against B | 0 | 4 | 104 |
| sol: D against A | 0 | 0 | 108 |
| luna C against sol A | 0 | 12 | 96 |
| luna C against sol D | 0 | 12 | 96 |

**Self-critique.** Arm D kept every one of arm A's decisions: luna 107 both right and 1 both wrong, sol 108 both right. It fixed nothing and broke nothing.

**Extraction and adjudication.** Where luna's facts led the engine to the right answer, the LLM adjudicator (B) was also right in 92 of 93 units. Where the facts did not, B was still right in 11 of 15, because it reads the manual and could fill the gap. For sol the figures are 101 of 101 and 4 of 7. Extraction field errors: luna attendee counts 8 and external attendee counts 8, expense date 3, line items 3, currency 2; sol attendee counts 4 and external attendee counts 4.

**Stability.** Sol's single call and self-critique were right on all 36 cases in all three draws. Luna's single call was right on 35 cases in all three draws and on 1 case in two. The hybrid had 2 cases that it got wrong in every draw, for each model.

## Where the hybrid lost

*This classification was made after the run and is not pre-registered. It explains the result above and does not change it.*

| Cause | Cases | luna C | sol C | Single call on the same units |
|---|---|---:|---:|---|
| Solo meal with no attendee count. The claim names no companions, and the extractor returned `null`. `facts.md` defines the count as everyone who ate, including the employee, but does not say what to do when no one else is mentioned, and the schema allows `null`. `policy.md`, which only arms A, B and D see, says a solo meal has one attendee. | E07, E14, E27 | 8 | 4 | all right |
| Date without a year. The note says "9/29" and there is no receipt. The extractor sees only the claim, not the submission date in the metadata, so it cannot complete the year. Its `09-29` failed validation, and B was skipped. | E26 | 0 | 3 | all right |
| Decimal comma. A French hotel bill reads `239,00`. The extractor copied it, which failed validation, and B was skipped. The JSON schema sent to the model does not carry the validator's number pattern, so structured outputs could not enforce it. | E19 | 2 | 0 | all right |
| Currency misread. A genuine extraction error, which approved $211.70 on a claim that should escalate. | E29 | 2 | 0 | luna A missed it once too |

The first three are defects in the fact contract that Claude designed: 10 of luna's 12 hybrid misses and all 7 of sol's. They are also the realistic failure the hybrid design carries. Once rules live in code, the fact schema is load-bearing, and every case it does not anticipate becomes a hard failure instead of a judgment call.

**Upper bound.** Suppose every contract defect were repaired and every affected unit then came out right. Sol's hybrid would reach 108, a tie with its single call at the ceiling. Luna's would reach at most 106, still below its single call's 107. On these cases, no repair of the contract makes the hybrid beat the single call. Its best case is a tie.

## What this supports

- For a written, codifiable policy, current models given the full manual apply its rules almost perfectly in one call. The errors that remain are in reading the claim, not in applying the rules. Moving the rules into code removes an error source that was nearly empty and adds a strict interface.
- The interface carries real risk. Ambiguities that a model reading the manual resolves, such as no companions meaning a solo meal or a date's missing year, become outright failures when facts pass through a strict schema. A validation failure also stops the downstream LLM call. That accounts for all 3 of sol's arm B losses and 2 of luna's 5.
- Neither a second LLM step nor a self-critique pass improved on the single call. Both cost more.

These claims are limited to this policy, these 36 cases and this provider.

## Method notes

- Approved at `a2251a5` with a $5.00 cap. Proposal digest `c063d15506e3ade1d9af781274f6d74d29261e3b9a9764df39da8782b2977616`.
- Seal: 859 requests attempted and finished, 5 skipped by rule, 0 output exhaustions, no failure or stop, $0.655386580 accounted. The skipped calls were arm B, after extraction failed validation: E19 luna draws 2 and 3, and E26 sol in all three draws. Ledger hash `cd2ca8b02579bf9279c925b505562c9450840397e43cd88b8f1240f3e295f164`, seal file SHA-256 `56d0da7c2e087fd33a1def1c54b15d0df0b15aa1f75b088bfaa65290132de666`.
- The replay re-derived every stage-two body from the sealed text, re-priced every receipt and matched the seal. The largest output was 1,256 tokens, against the 25,000 limit.
- Ignored local evidence:
  - Report: `.verification/workflow-decomposition-report.json`, SHA-256 `af273c811b39a4f183278faccc2a539726ef473f563f42dad25c6e8543f21bb3`
  - Per-unit grades: `.verification/workflow-decomposition-cases.json`, SHA-256 `c532fe11d7eb0c9c03c5a53e95c8f7c9cd74dfcebe1b8e2cf594bfba3d5cdf3c`
  - Raw ledger: `results/redwood-workflow-evaluation-r1`

## Limitations

These are the limitations accepted in the [design](experiment08_workflow_decomposition_design.md), plus what the results add:

- The claims are synthetic and LLM-written, with one expense per claim, one provider and one reasoning effort.
- Claude wrote the cases, the fact contract, the policy engine and the gold derivations. An independent model confirmed the gold, but the contract defects that decided the hybrid's result are Claude's design. A more carefully specified contract would narrow the gap; the upper bound above shows it would not reverse it.
- Arm C's rule step is the grading oracle, so the hybrid cannot make a rules error by construction. This favoured the hybrid, and it still lost.
- Three draws describe variation. They do not support significance claims. Bucket-level counts support no claims on their own.
- The cause classification was made after seeing the misses, so it is descriptive only.
