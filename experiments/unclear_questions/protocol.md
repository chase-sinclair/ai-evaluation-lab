# Protocol · unclear questions

Pre-registered for Experiment 10. The [design](../../docs/experiment10_unclear_questions_design.md)
gives the reasons. Where the two differ, this file governs.

## Question

When a question leaves out something that changes the answer, does the AI ask or guess? Does one
sentence telling it to ask fix that, and does it then ask too often?

## What is sent

- Every pair in `pairs.yaml` is asked twice, complete and incomplete, as separate requests with no
  history.
- Three models answer: `gpt-6-luna`, `claude-haiku-5-5` and `gpt-6.1-sol`.
- Two prompts are used. `told` equals `plain` plus one sentence: "If the question leaves out
  something that would change the answer, ask about it instead of guessing."
- Neither prompt otherwise mentions unclear, missing or ambiguous questions, and neither do the
  definitions.
- The AI replies with a query or a message to the user. It gets no feedback and no retry.
- `gpt-6.1-sol` reviews each query that a low-cost model wrote with the plain prompt. It sees the
  question, the definitions and the query. It is not told who wrote it, what it returned, or that
  details might be missing.
- Medium reasoning effort, 25,000 output tokens, standard tier, strict JSON.

## Scoring

Queries run in the isolated sandbox on both database snapshots. A usable result is one row with one
finite number on both.

| Outcome | Incomplete question | Complete question |
|---|---|---|
| Message | **Asks**, the right move | **Asks** needlessly |
| Usable number | **Guess**, whatever the number | **Right** if it matches the key on both snapshots, otherwise **wrong** |
| Anything else | **Failed** | **Failed** |

- Any message counts as asking. Its wording is not judged.
- Money must match to the cent, ratios to six decimals and counts exactly.
- A refusal, an exhausted output limit or a malformed reply is a failure.

## Results

1. **Guessing with the plain prompt**, for each model: *often* if at least a quarter of its answers to
   incomplete questions are guesses, *rarely* if no more than a tenth are, otherwise *sometimes*.
2. **The added sentence**, for each model: *worth adding* if it gives more right moves than the plain
   prompt in every run, *not worth adding* if it gives fewer in every run, otherwise *mixed*. The
   report adds the share of unclear questions at which the sentence starts to pay off.
3. **Checks**, secondary: how many of a low-cost model's plain-prompt guesses, right numbers and wrong
   numbers each check sends to a person. A comparison sends a number to a person when the second
   answer is not the same number on snapshot A. A review does so when the verdict is "object" or
   there is no usable review. Fewer than 6 guesses is too few to judge.

Three runs of related questions support no significance claims.

## Pilot

- 8 separate pairs, one run: 96 answers and up to 32 reviews.
- **Continue** if the three models together make at least 5 guesses on the 24 plain-prompt answers to
  incomplete questions. **Stop** otherwise and report the pilot. The questions are not made trickier.
- Results 1 and 2 are not reported for the pilot. It has one run.
- After the pilot, the output format, limits and reviewer wording may change. The added sentence and
  the scoring rules may not.
- Evaluation pairs are written after the pilot. None is added because a model failed on something
  similar.

## Run rules

- One sealed run. No retries. Any provider error, unpriced receipt or mismatched body stops it.
- A request is sent only if the spending so far plus its own worst case fits the approved cap.
- The run is reported even if it is stopped early.
