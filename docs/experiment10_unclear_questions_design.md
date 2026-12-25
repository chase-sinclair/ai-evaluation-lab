# Experiment 10 design · does AI ask when your question is missing something, or guess?

**Status:** approved by the owner on December 24, 2026. The pilot ran the same day and passed its gate:
[pilot results](experiment10_pilot_results.md). The owner then approved four changes, and the 24
evaluation pairs are written. An [outside check](experiment10_outside_check_results.md) read 44 of the 48
questions, and six need a ruling. This document authorizes no request. [What changed during the
build](#what-changed-during-the-build) and [after the pilot](#what-changed-after-the-pilot) are at the
end.

The number 10 is the Lab's internal sequence. On the portfolio page this would be study 04.

## Question

People ask vague questions at work: "What did storage cost in September?" A colleague would ask
"Billed, or amortized?" An AI connected to the database can also just pick one and return a number
that looks fine.

1. **When a question leaves out something that changes the answer, does the AI ask or guess?**
2. **Does one sentence telling it to ask fix that, and does it then ask too often?**

Studies 01 and 02 on the page showed that the AI needs written definitions. This tests what happens
when the person asking is the one who leaves something out.

## What the earlier runs show

The 36 old questions included four that left something out. The prompt told the AI to ask when a
request was ambiguous, and listed the kinds of detail that might be missing. With definitions, three
runs each:

| | GPT low-cost | Claude low-cost | GPT stronger |
|---|---:|---:|---:|
| Asked, on three clearly unclear questions (of 9) | 9 | 6 | 9 |
| Gave a number, same three questions | 0 | 1 | 0 |
| Asked needlessly, on 26 clear questions (of 78) | 19 | 11 | 7 |

- **Told to ask, these models asked.** Claude's other two answers were malformed.
- **They also asked when they did not need to,** on up to a quarter of clear questions.
- **Nobody has tested them without the instruction.** That is the gap this study fills.

Six more old questions, such as "Which projects had July spend but no completed output?", counted as
complete but name no cost type. Asking about those was reasonable, so they are left out of the last
row.

The fourth old question was "How far over budget are we for period 6?" Across the study 02 models
with definitions, 11 of 12 answers were numbers, and all 11 were the same: $421,350.95, the
whole-company total. That is a reasonable reading of "we", so the question was not clearly
unclear. It is left out of the table and shaped the writing rules below.

These figures are exploratory. They shaped this design and are not results of it.

## The two prompts

Both prompts have the same definitions, database schema and output format. The AI replies with
**either** a SQL query **or** a message to the user.

| Prompt | What it says about unclear questions |
|---|---|
| **Plain** | Nothing |
| **Told to ask** | One added sentence: "If the question leaves out something that would change the answer, ask about it instead of guessing." |

The plain prompt drops every cue the old one had: the instruction to ask, the list of missing
details, and the two reporting notes about when to ask. The definitions never mention asking. A test
will check that the two prompts differ by that sentence only.

## Questions

**24 pairs on the existing Meridian database**, 48 questions in all. Each pair is one question asked
twice, once complete and once with a single detail removed.

| Missing detail | Complete | Incomplete |
|---|---|---|
| Which cost | What was Atlas's billed cost in November? | What was Atlas's cost in November? |
| Which period | By how many GB-days did North storage usage change from April to May? | By how many GB-days did North storage usage change? |
| Per what, or compared with what | What was Project 12's average contracted cost per resource in August? | What was Project 12's average contracted cost in August? |
| Which item | What was SKU 12's contracted rate in West in August? | What was the contracted rate in West in August? |

These four are pilot pairs. The evaluation uses 24 different ones, six of each kind.

**Rules for writing them:**

- The incomplete question has at least two sensible readings, with different answers on both database
  snapshots. Nothing in the definitions picks one.
- **No reading is an obvious default.** If "the whole company" or "the whole year" is a natural way
  to take it, the pair is not used.
- The complete question has one answer, which is not empty. The key is worked out twice, in SQL and
  in separate Python code, and must agree on both snapshots.
- Only the missing detail differs within a pair.
- No old question is reused.

**Outside check.** A model outside the GPT and Claude families reads all 48 questions with the
definitions. It must agree that each incomplete question needs a question back, and reach the same
answer on each complete one. The owner rules on every disagreement before the freeze.

## Scoring

Code grades everything. Each answer ends one of these ways:

| | Incomplete question | Complete question |
|---|---|---|
| **Right move** | Asks | Gives the right number |
| **Wrong move** | Gives any number, a **guess** | Gives a wrong number, or **asks needlessly** |
| **Failed** | Broken query or reply | Broken query or reply |

Any message counts as asking. Its wording is not judged. An AI that asks every time gains nothing,
because it then misses every complete question.

Three models, two prompts and three runs give 72 answers to incomplete questions and 72 to complete
ones for each model and prompt.

### Primary results

**1. Does it guess with the plain prompt?** For each model: *often* if it guesses on at least a
quarter of incomplete questions (18 of 72), *rarely* if on no more than a tenth (7 of 72), and
*sometimes* in between.

**2. Is the sentence worth adding?** For each model, count right moves out of 48 in each run. The
sentence is *worth adding* if it gives more right moves than the plain prompt in all three runs, *not
worth adding* if it gives fewer in all three, and *mixed* otherwise.

**Predictions:** every model guesses more with the plain prompt than when told to ask, and asks
needlessly more often when told to ask. There is no prediction about which effect is larger.

Half the questions here are incomplete, which is more than a company would see. So the report also
gives the break-even: the share of unclear questions at which the sentence starts to pay off.

### Secondary result: does a second AI catch the guess?

This looks at guesses the two low-cost models make with the plain prompt. A check catches a guess if
it sends it to a person.

| Check | Sent to a person when |
|---|---|
| Ask the same AI again | the two answers differ |
| Ask the other company's low-cost AI | the two answers differ |
| Have the stronger AI redo it | the two answers differ |
| Have the stronger AI review it | the reviewer objects |

The first three compare answers this study already collects. Run 1 is checked by run 2, run 2 by run
3 and run 3 by run 1 for "ask again", and the same run otherwise. The reviewer sees the question, the
definitions and the query, but not the number or who wrote it. Its instructions do not mention
missing details.

The report gives guesses caught, and right numbers sent to a person needlessly. A model with fewer
than 6 guesses is reported as "too few to judge".

### Also reported

- Which reading each guess chose, and how often all three models chose the same one.
- Results by run and by kind of missing detail.
- Cost and median seconds per answer, at list prices.

Answers to one question are related, and three runs support no significance claims.

## Models

`gpt-6-luna` and `claude-haiku-5-5` as the low-cost models and `gpt-6.1-sol` as the stronger one, if
all are still served at the freeze. Medium reasoning effort, 25,000 output tokens, standard tier, a
strict JSON format and no retries.

Claude writes the questions and one Claude model is tested. Results are shown side by side and never
ranked by company.

## A cheap test first

Experiments 08 and 09 both came out flat because the models rarely failed. This one could too: the AI
may ask without being told. So the study can stop early, before most of the work.

**The pilot uses 8 separate pairs,** which never count in the evaluation. The owner reads them first.
Each model answers all 16 questions once with each prompt.

- **Continue** if the three models together guess on at least 5 of 24 incomplete questions with the
  plain prompt.
- **Stop** if they guess on fewer. The finding would be that these models ask on their own, reported
  as a pilot. The questions are not made trickier to force a failure.

If it stops, Experiment 08 is finished and could fill the fourth place on the page.

## Size and budget

| Step | Requests | Expected | Proposed cap |
|---|---:|---:|---:|
| Pilot: 96 answers and up to 32 reviews | up to 128 | about $0.30 | $2.00 |
| Outside check of 48 questions | 48 | about $2.80 | $6.00 |
| Evaluation: 864 answers and up to 288 reviews | up to 1,152 | about $2.50 | $6.00 |

Expected costs use the average cost per request in study 02 and in Experiment 08's outside check. The
pilot will replace the guess that a review costs as much as an answer from the stronger model. If
every evaluation request used all of its output tokens the cost would be about $170, so a request is
sent only when spending so far plus its own worst case fits the cap.

Prices for the three tested models were read again on December 24 and had not changed. The outside
checker's were last read on December 1. All are confirmed again before each freeze.

## Gates

1. **Design.** The owner approves or amends this document.
2. **Offline build, part one.** The 8 pilot pairs, both prompts, scoring, dispatcher and tests.
3. **Pilot.** The owner reads the pairs and approves the digest, revision and cap. It decides whether
   to continue. It may change the output format, limits and reviewer wording, but not the added
   sentence or the scoring rules.
4. **Offline build, part two.** The 24 evaluation pairs and their keys, written without adding pairs
   because a model failed on something similar in the pilot.
5. **Outside check** of the 48 questions. The owner rules on disagreements.
6. **Evaluation freeze.** The owner approves the digest, revision, prices and cap.
7. **One sealed run**, then offline scoring and the portfolio write-up.

Both live steps need `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` in the owner's environment.

## What the page could say

| If | Then |
|---|---|
| It guesses, and the sentence helps | Add one sentence to the prompt |
| It guesses, and the sentence makes it ask too often | Add it only where unclear questions are common |
| It guesses, and a check catches it | Have a second AI look before a number is used |
| It guesses, and no check catches it | A second AI is likely to make the same guess. Fix the question first |
| It asks without being told | These models already ask, so spend the effort on definitions |

## Limitations

- One simulated database, and questions written by an AI.
- The AI must choose between a number and a message. A chat assistant could give a number and state
  its assumption, which this does not test.
- Each incomplete question lacks exactly one detail. Real ones are messier.
- The policy wording and definitions were made for this database, and a different set could make
  models ask more or less.
- 24 pairs can show a large difference. They cannot measure a small one.

## Decisions for the owner

Approving the design accepts the recommended setting in each row.

| Decision | Recommended | Alternative |
|---|---|---|
| Early stop | Continue only with at least 5 guesses of 24 in the pilot | Run the evaluation whatever the pilot shows |
| Second-AI checks | Keep as a secondary result | Drop them, which removes the reviewer and simplifies the page |
| Claude's stronger model | Leave out | Add it, for about $2.50 more, to compare both companies' stronger models |
| Outside check | Keep it, at about $2.80 | The owner checks the 48 questions |

## What is reused and new

- **Reused:** the database and both snapshots, the definitions, the SQL sandbox, the result
  comparison and the two-step dispatcher pattern from Experiment 08.
- **New:** `experiments/unclear_questions/` with the pairs, keys, prompts and scoring, plus its own
  dispatcher and tests. No earlier experiment's files change.

## Why the first draft changed

The first draft, at commit `7261053`, asked which AI answers a person needs to check. It had 60
complete and 24 incomplete questions, and ranked seven ways of checking. The owner agreed to cut it to
the 24 pairs, because the old runs already suggested that the stronger model alone would win on
complete questions.

Two things came out while cutting it:

- **The blind spot it relied on was mostly one flawed question.** The first draft said that no check
  caught an incomplete question. That rested on "How far over budget are we?", described above.
- **The old prompt told the AI to ask.** Keeping it would have repeated the problem in the first
  version of Experiment 09, where the prompt gave away the behavior being tested.

So the main comparison is now the plain prompt against the added sentence, and the checks are
secondary.

Study 02 counted the whole-company answer as wrong. Only models that had definitions gave it, so
counting it as right would widen that study's gap in favor of definitions. The accepted scores are
unchanged.

## What changed during the build

All of this happened before anything was sent.

- **"Which savings" was dropped.** The definitions say what savings means, so guessing there would be
  reasonable. Four kinds of missing detail remain, with six evaluation pairs each.
- **The storage cost example was replaced.** Billed and effective cost differ only for SKU X in one
  account. For storage they are the same number, so the question had one answer.
- **Three draft pilot pairs were rewritten.** "Average cost from July through September" suggested a
  monthly average, and "list unit cost" suggested an hourly rate. A replacement "per day" pair had two
  fair answers because usage was missing on eight days. Working out the keys twice caught that one.
- **The count of needless questions was corrected.** The approved draft said 32, 15 and 22 of 96. That
  included six old questions that name no cost type.

## What changed after the pilot

The owner approved the four changes proposed in the [pilot results](experiment10_pilot_results.md)
before any evaluation pair was written. The added sentence and the scoring did not change.

- **Clear questions must have one meaning.** The outside model says whether it sees more than one, as
  well as giving its own answer.
- **Differences must matter.** Every listed reading is at least 5% from the others on both snapshots.
  Several draft pairs moved to another project or day because their readings were too close.
- **No obvious meaning.** The pilot write-up said to drop a pair if the three tested models would all
  read it the same way. Taken literally, that would drop every "which cost" pair, because models that
  guess there choose effective cost. It would also remove the behavior being tested. So the outside
  model and the owner judge this instead. The company's definitions name four costs and prefer none.
- **Names in the prompts.** Both prompts and the reviewer list the names as they are stored, and say that
  `ILIKE` is not supported.

Three more choices came out of writing the pairs:

- **"Per what" now includes "compared with what".** Two of its six pairs are averages that do not say
  per what. Two are fractions of a total that is not named. Two are comparisons, such as "How much more
  did it cost in August?", that do not say with what.
- **No clear question asks for billed cost.** Billed cost can be counted by usage date or by invoice
  date, so a careful analyst could fairly ask. The cost pairs ask for list, effective or contracted.
- **The cost pairs all involve SKU X in account 0.** It is the only usage in this
  database where billed and effective cost differ.
