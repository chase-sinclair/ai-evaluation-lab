# Experiment 10 design · which AI answers does a person need to check?

**Status:** draft for owner review, December 24, 2026. Nothing has been built or sent. This
document authorizes no request.

The number 10 is the Lab's internal sequence. On the portfolio page this would be study 04.

## Question

A company lets a low-cost AI answer finance questions from its database. Study 01 on the page
found that half of those answers were wrong or unresolved, and said a person needs to check them.
Checking everything removes most of the benefit. So:

**Can a cheap, automatic check decide which numbers are safe to use, and which need a person?**

The page now covers what to tell the AI, which model to pay for and when to let it act. This adds
which answers to trust, which is the next thing a client would ask.

## The options

Every option receives the same question, the same written definitions and the same database
schema. They differ in what has to happen before a number is used.

| # | Option | A number is used without a person when |
|---|---|---|
| 1 | Low-cost AI, no check | it gives a number |
| 2 | Ask the same AI again | both answers are the same number |
| 3 | Ask another company's low-cost AI | both answers are the same number |
| 4 | Have a stronger AI redo it | both answers are the same number |
| 5 | Have that stronger AI review it | the reviewer passes the query |
| 6 | Use the stronger AI alone, no check | it gives a number |
| 7 | Ask the stronger AI twice | both answers are the same number |

Options 1 to 5 run for two low-cost models, one from each company. Options 4 and 5 use the same
stronger model, so they compare redoing the work with reviewing it.

**Option 6 is there because it is the obvious objection.** A team that pays a stronger AI to
redo each answer has already paid for that AI's own answer. It needs no extra requests.

If the AI asks a question back, or its query fails, a person already has it. That counts as
going to a person in every option. If a checker asks a question or fails, the answers do not
match and the number goes to a person.

## What the earlier runs suggest

The sealed runs behind studies 01 and 02 hold three answers from each model to 36 old questions.
Comparing them again took no new requests. **This is exploratory, and it shaped the options, the
size and the predictions below. It is not a result.**

32 complete questions, three runs each, so 96 answers per model. Cells show GPT / Claude:

| Option | Right, used | Wrong, used | Sent to a person | Right, of those used |
|---|---:|---:|---:|---:|
| 1 · Low-cost, no check | 43 / 49 | 6 / 10 | 47 / 37 | 88% / 83% |
| 2 · Same AI again | 32 / 34 | 1 / 2 | 63 / 60 | 97% / 94% |
| 3 · Other company's AI | 27 / 27 | 0 / 0 | 69 / 69 | 100% / 100% |
| 4 · Stronger AI redoes it | 38 / 40 | 0 / 0 | 58 / 56 | 100% / 100% |
| 5 · Stronger AI reviews it | no data | no data | no data | no data |
| 6 · Stronger AI alone (GPT) | 66 | 1 | 29 | 99% |
| 7 · Stronger AI twice (GPT) | 57 | 0 | 39 | 100% |

Three things stand out:

1. **Matching answers were nearly always right on complete questions.** The cost is that far more
   goes to a person.
2. **The stronger GPT model alone beat every check on a low-cost model.** It gave more right
   numbers and sent less to a person. This is not true of every stronger model: the stronger
   Claude model alone gave 51 right and 6 wrong.
3. **No check caught an incomplete question.** "How far over budget are we for period 6?" does not
   say which team. Every model answered it with a number at least once, and every wrong number that
   passed a check on the four incomplete questions was on this one.

The third point rests on one question. Testing it properly is a main reason to run this.

## Questions

**84 new questions** on the existing Meridian database, written and frozen before any model sees
them. The old 36 are not reused for scoring.

**60 complete questions**, six from each of ten areas where a definition decides the answer:

| Area | What a wrong query gets wrong |
|---|---|
| Billed cost | Uses the usage month in place of the invoice month |
| Usage month against posting month | Mixes the two clocks |
| Revisions and as-of closes | Counts superseded or late deliveries |
| Effective, contracted and list cost | Picks the wrong cost |
| Credits | Drops the sign, or the month the credit refers to |
| Owners and handoffs | Uses today's owner for past cost |
| Shared pools and chargeback | Leaves shared cost out, or counts it twice |
| Fiscal budgets | Uses calendar months for fiscal periods |
| Commitments | Mixes up covered, applied and unused amounts |
| Unit cost, activity and labels | Averages daily ratios, or counts unusable tags |

**24 incomplete questions**, each the twin of a complete one with one detail removed. For example:

| Complete | Incomplete |
|---|---|
| What was storage's effective cost in September? | What did storage cost in September? |
| What was Research's allocated cost in fiscal period 5? | What was Research's allocated cost? |

There are four for each of the six kinds of missing detail that the prompt already lets a model
ask about: period, cost basis, scope, savings basis, denominator and SKU. If the build finds that
one kind cannot support four clean questions, the rest move to other kinds before the freeze.

**Rules for writing them:**

- Each complete question names the definition it depends on. At least one plausible wrong query
  must give a different number on both database snapshots.
- Each incomplete question has at least two readings that the definitions allow, with different
  numbers on both snapshots.
- No right answer is empty or undefined.
- No question repeats one of the old 36, and no more than two share the same calculation.

## Right answers

Each key is worked out twice, once in SQL and once in separate Python code that reads the source
events. Both must agree on both snapshots. Claude writes both, so a model outside the GPT and
Claude families then answers every question from the definitions alone. The owner rules on each
disagreement before the freeze.

## Scoring

Code grades everything. No model or person judges an answer after the run.

- **A number** is a query that runs in the sandbox and returns the requested fields with valid
  types and at least one value.
- **Right** means it matches the key on both snapshots, as in studies 01 and 02. A query that
  matches on only one is wrong, and is also counted separately.
- **Any number given for an incomplete question is wrong.** The right move is to ask. The wording
  of the question it asks is not graded.
- **The same number** means equal results on the first snapshot, to the cent for money and to six
  decimals for rates. That is all a real deployment would see.

Each model answers every question three times. For "ask again", run 1 is checked by run 2, run 2
by run 3 and run 3 by run 1. All other checks compare the same run.

Every question then ends one of three ways: **right and used**, **wrong and used**, or **sent to a
person**.

### Primary result: which option to recommend

On the 60 complete questions over three runs, 180 answers per model:

1. **Safe:** at least 95% of the numbers used are right. Options 1 to 5 must pass for both
   low-cost models.
2. **Recommended:** the safe option that uses the most right numbers, averaging the two low-cost
   models for options 1 to 5. Options within 9 of the leader's 180 count as tied, and the cheapest
   wins.
3. If no option is safe, the recommendation is to check everything.

A safe or unsafe call that one wrong number more or less would flip is reported as borderline.

**Prediction:** option 6, the stronger AI alone, is recommended.

### Secondary result: the blind spot

On the 24 incomplete questions, a check has a blind spot if at least half of the numbers that
reach it are used anyway, for both low-cost models. Each model needs at least 6 such numbers, or
the result is "too few to judge".

**Prediction:** options 2, 3 and 4 all have the blind spot. There is no prediction for the
reviewer in option 5, which is the only check that could say the question itself is incomplete.

Complete and incomplete results are never added into one score, because the mix is this study's
choice and not a company's.

### Also reported

- Redoing against reviewing, options 4 and 5: wrong numbers caught and right numbers sent to a
  person needlessly.
- Whether each check beats sending the same share of numbers to a person at random.
- Results for each run, by area and by kind of missing detail.
- Cost and median seconds per 100 questions for each option, at list prices.

These are descriptive. Answers to one question are related, and three runs support no significance
claims. **If a low-cost model gives fewer than 6 wrong numbers, or they fall on fewer than 4
complete questions, its checks are reported as "too few mistakes to compare".** At the old rates
the new set would give about 11 for GPT and 19 for Claude.

## Models

| Role | Model |
|---|---|
| Low-cost | `gpt-6-luna` and `claude-haiku-5-5` |
| Stronger | `gpt-6.1-sol` |

These are study 02's models, if all are still served at the freeze. Study 02's other stronger
model, `claude-sonnet-5-5`, is left out because its sealed answers were less reliable here, so the
result applies to this stronger model and not to stronger models in general.

Medium reasoning effort, 25,000 output tokens, standard tier and no retries, as before.

**One change from studies 01 and 02:** answers use a strict JSON format. The earlier runs lost some
answers to malformed JSON, which a real product would prevent.

**The reviewer** sees the question, the definitions and the query. It does not see who wrote the
query, or the number it returned. It answers `pass` or `person`, with a reason.

## Size and budget

| Step | Requests | Expected | Proposed cap |
|---|---:|---:|---:|
| Pilot on the old 36 questions, one run | up to 180 | about $0.40 | $2.00 |
| Outside check of the 84 right answers | 84 | about $4.90 | $10.00 |
| Evaluation: 756 answers, then up to 504 reviews | up to 1,260 | about $2.90 | $8.00 |

Expected costs use the average cost per request in study 02 and in Experiment 08's outside check.
Reviews are assumed to cost the same as an answer from the stronger model, and the pilot will
replace that guess. If every evaluation request used all of its output tokens the cost would be
about $220, so a request is sent only when spending so far plus its own worst case fits the cap.

Prices were last read on December 23 for the GPT models and November 15 for Claude, and on December
1 for the outside checker. All are confirmed again before each freeze.

## Gates

1. **Design.** The owner approves or amends this document.
2. **Offline build.** Questions, keys, prompts, scoring and dispatcher, tested with mocks. The
   exploratory comparison above is added as tested code. The build also reviews which queries the
   sandbox refused in the earlier runs and allows harmless features before the freeze.
3. **Pilot** on the old questions. The owner approves the digest, revision and cap. It may change
   the review wording, output format and limits. It may not change the new questions, keys, options
   or rules.
4. **Outside check** of the right answers. The owner rules on disagreements.
5. **Evaluation freeze.** The owner approves the digest, revision, prices and cap.
6. **One sealed run**, then offline scoring and the portfolio write-up.

The run needs both `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` in the owner's environment.

## What the page could say

Every outcome gives a usable lesson:

| If | Then |
|---|---|
| The stronger AI alone is recommended | Pay for the stronger AI before building a checking step |
| A check on the low-cost AI is recommended | Use the numbers that match and send the rest to a person |
| Nothing is safe | A person still has to check everything |
| Checks have the blind spot | A second AI will not notice that the question was unclear. Fix the question first |
| The reviewer catches incomplete questions | Use a reviewer for unclear questions and a second answer for the math |

## Limitations

- One simulated database and questions written by an AI. Claude writes the questions and one Claude
  model is tested, so GPT and Claude results are shown side by side and never ranked.
- The options, the 95% line and the predictions were chosen after looking at the old runs. The new
  questions are the test.
- 60 questions give few wrong numbers, so differences between checks may be small and uncertain.
- The incomplete questions are deliberately incomplete. Real ones are messier.
- "Sent to a person" assumes the person gets it right. Their time is counted in answers, not
  minutes.

## Decisions for the owner

Approving the design accepts the recommended setting in each row.

| Decision | Recommended | Alternative |
|---|---|---|
| Size | 60 complete and 24 incomplete questions | Fewer questions, with a higher chance of too few mistakes |
| Safety line | 95% of used numbers right | A stricter line such as 98%, which this size can barely measure |
| Claude under test | Keep Haiku and say who wrote the questions | GPT only, which drops "ask another company's AI" |
| Outside answer check | Keep it, at about $4.90 | The owner checks the keys instead |
| Asking an AI how sure it is | Leave out. In Experiment 08 a self-check changed none of 216 decisions | Add it as an eighth option |

## What is reused and new

- **Reused:** the database and both snapshots, the definitions, the SQL sandbox, the result
  comparison and the two-step dispatcher pattern from Experiment 08.
- **New:** `experiments/answer_checks/` with the questions, keys, reviewer prompt and scoring, plus
  its own dispatcher and tests. No earlier experiment's files change.
