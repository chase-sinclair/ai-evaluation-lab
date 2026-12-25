# Experiment 10 · outside check results

*Sent once on December 24, 2026 from commit `1739c1c`, after owner approval. `gemini-4-neon` read 44 of
the 48 evaluation questions for $5.50. The spending guard then stopped the run. Every open item below
waits for the owner's ruling. This checks the questions and is not a finding about any model.*

## Result

| | Clear questions | Unclear questions |
|---|---:|---:|
| Read | 22 | 22 |
| Passed | 16 | 22 |
| Needs a ruling | 6 | 0 |
| Not sent | 2 | 2 |

- **Every unclear question it read passed.** It said a careful analyst should ask first, each time. That
  includes E16 and E17, the two the author thought likeliest to have an obvious meaning.
- **It reached the pinned number on all 22 clear questions it read.** Two of those queries were first
  rejected by the SQL sandbox, as described below.
- **On all six "which cost" questions it would have used effective cost if it could not ask.** It still
  said to ask. The tested models also chose effective cost when they guessed in the pilot.

## Items for the owner

| Question | What it said | Recommended ruling |
|---|---|---|
| E02 clear | Right number. "Effective cost" might include unused commitment charges | Ask for **contracted** cost instead. The unclear version stays the same |
| E08 clear | Right number. "By how much" might mean a percentage, and the month might be the invoice month | Say **"By how many dollars"** in both versions |
| E15 clear | Right number. The total might be for the whole year | Say **"the July total"** in both versions |
| E16 clear | Right number, but a careful analyst should ask. Same reason as E15 | Say **"the October total"** in both versions |
| E03 clear | One meaning. The sandbox rejected its query | Keep. The number matches once the query can run |
| E09 clear | One meaning. The sandbox rejected its query | Keep. The number matches once the query can run |

E01 clear, E07 unclear, E15 unclear and E22 clear were not sent.

**Proposed wording:**

| | Clear | Unclear |
|---|---|---|
| E02 | What was the contracted cost of account 0's compute usage in May? | *(unchanged)* |
| E08 | By how many dollars did the list cost of West network usage change from October to November? | By how many dollars did the list cost of West network usage change? |
| E15 | As a fraction of the July total for all East usage, what was the list cost of SKU X usage in East in July? | As a fraction of the July total, what was the list cost of SKU X usage in East in July? |
| E16 | As a fraction of the October total for all of Project 8's usage, what was the contracted cost of its compute usage in October? | As a fraction of the October total, what was the contracted cost of Project 8's compute usage in October? |

None of these changes a pinned number, except that E02's clear version takes the contracted value already
pinned as one of its readings.

**The sandbox.** E03 and E09 both contained `CAST(0 AS DECIMAL(18,6))`, a harmless type that the sandbox
rejects. Both were rerun with a plain `0` in its place and matched the pinned answers on both snapshots.
None of the pilot's 48 queries used such a type, but the evaluation could contain some. The
recommendation is to add it to the prompt line that already says `ILIKE` is not supported.

## What the second check would cover

Ten questions: the three not sent whose wording stays the same (E01 clear, E07 unclear, E22 clear), and
the seven whose wording changes (E02 clear, and both versions of E08, E15 and E16).

## Why it stopped early

The estimate was $2.80, taken from Experiment 08's outside check. These questions made the model think
much longer: 7,349 thinking tokens on average, so $0.125 a question instead of $0.059. After 44 questions
the spending was $5.50, and the next request's worst case of about $0.53 no longer fitted the $6.00 cap.
Nothing was overspent. At this rate the second check would cost about $1.25, or more if it spends longer on
the reworded questions.

## Record

| | |
|---|---|
| Proposal | `0128b2e7bb366645c2a5025c45016bbee959a47d0116787fcbc75502e5ca5c90` |
| Ledger | `2b9d4c9c8b0cacc7e4a1b382e48c139d5623e0a574a67adb43fab2fa15174432` |
| Requests | 48 planned, 44 sent, 4 unsent |
| Spend | $5.495565 of a $6.00 cap |
| Replay | Only from a checkout of `1739c1c`, with Docker and the database snapshots |

Raw results stay in `results/meridian-unclear-outside-r1`, which Git ignores.
