# Experiment 10 · pilot results

*Sent once on December 24, 2026 from commit `5bd6f8e`, after owner approval. 121 requests, $0.17, no
errors. This is one run on 8 question pairs. It decides whether to build the full study and is not a
finding about any model.*

## Decision

**The pilot passes its gate.** The three models guessed on 9 of 24 unclear questions with the plain
prompt. The rule set beforehand was to continue at 5 or more. Building the evaluation still needs the
owner's go-ahead.

## Results

| | Plain prompt | Told to ask |
|---|---:|---:|
| **Unclear questions (24)** | | |
| Asked, the right move | 13 | 24 |
| Guessed | 9 | 0 |
| Failed | 2 | 0 |
| **Clear questions (24)** | | |
| Right number | 21 | 12 |
| Asked needlessly | 0 | 11 |
| Wrong or failed | 3 | 1 |
| **Right moves (48)** | **34** | **36** |

By model, right moves out of 16 with the plain prompt and then told to ask: GPT low-cost 9 and 12,
Claude low-cost 11 and 11, GPT stronger 14 and 13. The protocol does not allow a verdict on the
sentence from one run.

## What the answers show

These observations come from reading every answer. They are exploratory.

- **The models asked about a blank and guessed about a word.** With no period given, all six answers
  asked for one. When a question said "cost" or "average" without saying which kind, 8 of 12 answers
  were a guess and 2 more were queries that failed.
- **A guess can be far off.** Asked for Project 12's average contracted cost in August, GPT's low-cost
  model returned $17.88, an average per charge. Claude's returned $252.05, an average per day. The
  average per resource is $411.24. The user would see only the number, not the choice behind it.
- **The sentence removed every guess, and the models then asked too much.** 23 of the 24 questions they
  asked back named the missing detail. They also asked on 11 of 24 clear questions.
- **The reviewer approved 6 of 7 guesses.** It objected to the seventh for an unrelated reason. Having
  the stronger model redo the question exposed 5 of the 7. No model made enough guesses to judge a
  check.

## Weak spots in this pilot

- **Five of the nine guesses are mild.** All five chose effective cost on the two cost pairs. That is
  0.4% and 1.6% away from billed cost, and a reasonable person might choose it too. The stronger model
  did ask "billed or effective?" on one of them.
- **P6 was probably not unclear enough.** All three models took "unit cost" of compute as cost per
  hour. The owner was warned about this pair before the run.
- **Without those three pairs there are 3 guesses in 15.** The gate passes as written, but the margin
  depends on them.
- **Some clear questions had a gap.** By Claude's reading, 7 of the 11 needless questions raised a
  fair point that the schema could not settle, such as whether an average should count resources with
  no charges. The number is the same either way, but the models could not know that.
- **Two failures came from the SQL sandbox.** It rejects `ILIKE`, a harmless text match, and the prompt
  did not say so. GPT's low-cost model also got a zero and an empty result by guessing how names are
  capitalized.

## Proposed changes for the evaluation

The owner approved all four on December 24, 2026. The added sentence and the scoring rules stay the
same. Change 3 was then narrowed: the outside model and the owner judge what is obvious, not the tested
models. The [design](experiment10_unclear_questions_design.md#what-changed-after-the-pilot) says why.

1. **Tighter clear questions.** The outside check must agree that each complete question has exactly one
   meaning given the schema and definitions, not only that the answer matches.
2. **Differences that matter.** Every sensible reading of an unclear question gives a number at least 5%
   away from the others, on both snapshots.
3. **No obvious default.** If the pilot's three models would all be expected to take one reading, the
   pair is replaced before the freeze. The outside checker is asked for its own default first.
4. **Names in the prompt.** Both prompts list the region, service class, provider and named project
   values, and say that `ILIKE` is not supported. This removes failures that have nothing to do with
   asking.

Changes 2 to 4 go beyond what the protocol lets the pilot change, so they needed the owner's approval.

**Cost.** At the pilot's rates the 864 answers would cost about $1.05 and the reviews about $0.50. The
outside check is still about $2.80, so the rest of the study is about $4.40.

## Record

| | |
|---|---|
| Proposal | `7f7fed9da9c3493601ec41ef589ddc2b21e0ffd565608028fdf1cd46df318164` |
| Ledger | `9c8a20549d86748488b7a3a1a85d93ab57f396f868e1c3a5941443e6d17746f7` |
| Requests | 128 planned, 121 sent, 7 reviews skipped because the answer had no query |
| Spend | $0.170281625 of a $2.00 cap |
| Replay | Only from a checkout of `5bd6f8e`, with Docker and the database snapshots |

Raw results stay in `results/meridian-unclear-pilot-r1`, which Git ignores.
