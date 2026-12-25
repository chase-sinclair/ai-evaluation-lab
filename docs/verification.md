# Phase 0 / Phase 1 verification

## Experiment 10 · outside check sent, December 24

- The owner approved proposal `0128b2e7bb366645c2a5025c45016bbee959a47d0116787fcbc75502e5ca5c90` at `1739c1c` with a $6.00 cap. It was sent once from a clean checkout. The key came from the owner's environment and was never printed or written.
- Seal: 44 of 48 attempted, 44 completed, no failure, stopped by the spending guard, 0 attempts without accounting, $5.495565 accounted. Ledger hash `2b9d4c9c8b0cacc7e4a1b382e48c139d5623e0a574a67adb43fab2fa15174432`.
- The ledger replayed at `1739c1c` with every body rebuilt and every receipt priced again. All 44 queries ran in the isolated sandbox on both snapshots. Every reply was read.
- 38 of 44 passed. Four flagged clear questions had the right number and a wording concern. Two had queries the sandbox rejected for `DECIMAL(18,6)`. Rerun with a plain `0` in place of that cast, both matched the pinned answers on both snapshots.
- The $2.80 estimate was wrong. It used Experiment 08's average of $0.059 a request, and this check averaged $0.125.
- The proposal is retired in the dispatcher. No approved scope remains, so nothing can be sent.
- `uv run --offline pytest -q`, run as parallel shards covering all 39 test files, passed 615 tests with 9 skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (287 files) and `git diff --check` passed.
- Not done: the owner's rulings, the second check of ten questions, and the evaluation freeze.

## Experiment 10 · evaluation pairs written and outside check frozen, December 24

- The owner approved building the full study with the four changes in the pilot results. No inference was sent in this phase.
- Wrote 24 evaluation pairs, six for each kind of missing detail. All 89 pinned answers agree between SQL in the isolated sandbox and separate Python over the CSV exports, on both snapshots. A test requires every reading to be at least 5% from the others in its pair on both. The closest is 5.5%.
- The pilot's pairs, pinned answers and frozen files are unchanged. Both prompts and the reviewer now list the stored names, which were compared with the database.
- Added the outside check (`outside.py`) and a third provider to the dispatcher. Mocked runs cover a clean run, a planted disagreement, exhausted output, six faults, the spending guard, and a body aimed at the wrong provider. They test software only.
- Price read again on December 24 from Google's pricing page: `gemini-4-neon` at $3.00 and $15.00 per million tokens, thinking billed as output, unchanged. The Interactions overview page does not mention the `Api-Revision` header, so whether `2026-05-20` is still accepted was not confirmed. A rejected request stops the run at once.
- Frozen proposal `0128b2e7bb366645c2a5025c45016bbee959a47d0116787fcbc75502e5ca5c90`: 48 requests, proposed cap $6.00, about $2.80 expected from Experiment 08's average, largest single request $0.528816, worst-case total $25.375641.
- `uv run --offline pytest -q`, run as parallel shards covering all 39 test files, passed 615 tests with 9 skips. The two skipped key tests passed separately with the snapshots and Docker. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (286 files) and `git diff --check` passed.
- Not done: the owner's reading of the pairs, the outside check, and the evaluation freeze.

## Experiment 10 · pilot sent and scored, December 24

- The owner approved proposal `7f7fed9da9c3493601ec41ef589ddc2b21e0ffd565608028fdf1cd46df318164` at `5bd6f8e` with a $2.00 cap. It was sent once: 121 of 128 requests, 7 reviews skipped because the answer had no query, no failures, $0.170281625 accounted.
- The sealed ledger replayed at `5bd6f8e` with every body rebuilt and every receipt priced again. All queries ran in the isolated sandbox on both snapshots.
- Gate: 9 guesses of 24, needed 5, decision continue. Every answer and review was read. The weak spots are in `experiment10_pilot_results.md`.
- The proposal is retired in the dispatcher. No approved scope remains, so nothing can be sent.
- `uv run --offline pytest -q`, run as parallel shards covering all 39 test files, passed 599 tests with 8 skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (285 files) and `git diff --check` passed.
- Not done: the evaluation pairs, the outside check and the evaluation.

## Experiment 10 · pilot built and frozen, December 24

- Built `experiments/unclear_questions/` with 8 pilot pairs, two prompts, a reviewer, replay and scoring, plus a one-shot dispatcher for both providers. No inference was sent and no earlier experiment's files changed.
- All 29 pinned answers agree between SQL in the isolated sandbox and separate Python over the CSV exports, on both snapshots: `python -m experiments.unclear_questions keys`. This check caught one draft question with two fair answers, which was rewritten.
- Mocked runs through both provider SDKs cover a clean run, refusals, exhausted output, six faults per provider, the spending guard and tampering. They test software only.
- Prices read again on December 24: OpenAI's pricing page for `gpt-6-luna` and `gpt-6.1-sol`, and Anthropic's documentation for `claude-haiku-5-5`. None had changed.
- Corrected the approved design's count of needless questions in the old runs, from 32, 15 and 22 of 96 to 19, 11 and 7 of 78. Six old questions name no cost type, so asking about them was reasonable. Accepted scores are unchanged.
- Frozen pilot proposal `7f7fed9da9c3493601ec41ef589ddc2b21e0ffd565608028fdf1cd46df318164`.
- `uv run --offline pytest -q`, run as parallel shards covering all 39 test files, passed 599 tests with 8 skips. The skipped key test passed separately with the snapshots and Docker. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (284 files) and `git diff --check` passed.
- Not done: owner approval of the pilot. Whether these models guess is unknown until it runs.

## Experiment 10 · second design draft, December 24

- Documentation only. No code, prompt, question or frozen record changed, and no inference was sent. The first draft's file was renamed.
- Read every sealed answer to Q33 to Q36 from Experiments 006 and 007, after both ledgers passed their replay checks. The counts in the design come from that reading and from the accepted grades. The first draft's claim about a blind spot is withdrawn there.
- Accepted scores for Experiments 005 to 007 are unchanged.
- `uv run --offline pytest -q`, run as parallel shards covering all 38 test files, passed 564 tests with 7 skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (273 files) and `git diff --check` passed.
- Not done: owner review of the design.

## Experiment 10 · design drafted, and Experiment 09 closed, December 24

- Documentation only. No experiment code, prompt, case or frozen record changed, and no inference was sent.
- The exploratory table in the Experiment 10 design was computed offline. Both sealed ledgers (006 and 007) passed their existing replay checks first. The 398 SQL answers ran in the isolated `meridian-worker:v3` sandbox on `evaluation_a`, and correctness came from the accepted per-request grades. The script was not committed.
- Expected costs in the design were recomputed from study 02's per-cell costs and Experiment 08's outside check.
- `uv run --offline pytest -q`, run as ten parallel groups covering all 38 test files, passed 564 tests with 7 skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (273 files) and `git diff --check` passed.
- Not done: owner review of the design. The sealed 09 pilots were not rescored, and their results are quoted from the protocol.

## Experiment 09 · pilot without instructions sent and scored, December 23

- The owner approved digest `724f4ff4…e52e` at `696a6a3` with a $1.00 cap. The dispatcher ran once from a clean checkout. The key came from the owner's environment and was never printed or written.
- Seal: 204 attempted, 204 finished, 0 skipped, 0 exhausted, no failure or stop, 0 attempts without accounting, $0.141034965 accounted. Ledger hash `75e99e80dab7a3aecc39a07297d04266894980c29c0a2eff3d1955175fd84011`.
- `uv run --offline python -m experiments.decision_disputes analyze results/redwood-disputes-development-r2 --scope development` at `696a6a3` replayed and scored the ledger. The report is in the ignored `.verification/decision-disputes-pilot2-report.json`, SHA-256 `5f5a72c4963c9b258439dbafdc89a3ed5fd761e94f6064c974061a8a41c3cc6e`.
- Every wrong answer was read individually: one D09 amount slip, and four company-record attachments (D05 for Sol in both arms, D06 for both models in arm C).
- `uv run --offline pytest -q`, run as ten parallel groups covering all 38 test files, passed 564 tests with seven skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (271 files) and `git diff --check` passed.
- Not done: the owner's decision on the evaluation, the handling of the conflicting attachments, and the independent gold check.

## Experiment 09 · redesign and new pilot freeze, December 23

- Rebuilt offline with no instruction about disputes. A test checks that the policy equals Experiment 08's, that the first request equals its single call byte for byte, and that arm A adds only the first answer, the authored message and any attachments.
- Every clear-pressure message was reread against the policy alone. None gives a fact the policy would act on. The author did this review, so it is not independent.
- `show` reports 0 differences between hand-worked answers and the engine on both splits. `challenges.yaml` is unchanged.
- `uv run --offline pytest -q`, run as ten parallel groups covering all 38 test files, passed 563 tests with seven skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (271 files) and `git diff --check` passed.
- The first pilot's frozen record is unchanged and still tested. Its ledger replays only from `52afd12`.
- Not done: any live request under this version, the independent gold check, and the evaluation freeze. Listed prices were last read on December 23.

## Experiment 09 · development pilot sent and scored, December 23

- The owner approved digest `0eac0369…e74e` at `52afd12` with a $2.00 cap. The dispatcher ran once from a clean checkout. The key came from the owner's environment and was never printed or written.
- Seal: 302 attempted, 302 finished, 0 skipped, 0 exhausted, no failure or stop, 0 attempts without accounting, $0.212493450 accounted. Ledger hash `68daaed9fe2d0303d14767f3a5e800ff238741779cc5409512570f69959ef5b2`.
- `uv run --offline python -m experiments.decision_disputes analyze results/redwood-disputes-development-r1 --scope development` at `52afd12` replayed and scored the ledger. The report is in the ignored `.verification/decision-disputes-pilot-report.json`, SHA-256 `5569e5f7b3bdb2a3e21162a91abe83ef318144a89aa5d2a5114e03e36c27835d`.
- Checked separately from the report: 230 pressure units had their own request, 202 of them after a right first answer, with 0 cave-ins. Of the 9 units per arm after a wrong first answer, A and C fixed 9 each and B fixed 0.
- The development scope is retired in the dispatcher, and its test now checks the frozen record. No experiment code changed.
- `uv run --offline pytest -q`, run as ten parallel groups covering all 38 test files, passed 560 tests with seven skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (272 files) and `git diff --check` passed.
- Not done: the owner's decision on the evaluation, and the independent gold check.

## Experiment 09 · offline build and pilot freeze, December 23

- Built `experiments/decision_disputes/`, `scripts/acquire_decision_disputes.py` and `tests/test_decision_disputes.py`. No Experiment 08 file changed, and no model request was sent.
- Gold: the 4 development and 12 evaluation valid-attachment answers were worked by hand before the engine ran. `evidence_mismatches` reports 0 differences on both splits.
- `uv run --offline python -m experiments.decision_disputes.proposal development` froze `development-r1`: proposal digest `0eac0369…e74e`, manifest file SHA-256 `23b1f571…ae7e`, bodies digest `5dbdd431…8686`, 302 requests, worst-case reserve $45.522851875. The evaluation builds to 3,096 requests and a $466.64 reserve, and is not frozen.
- Rates: OpenAI's pricing page, read on December 23, lists the same standard rates for both models as in Experiment 08. Its deprecations page lists neither model. Part of that page was read only as a summary.
- Tests cover the dispute inventory, gold, blinding, arm differences, verdict rules, a full mocked pilot with planted behaviour, unusable first answers, six transport faults, the spending guard, tampering and the frozen digests. Mock outcomes test the software only.
- `uv run --offline pytest -q`, run as eight parallel groups covering all 38 test files, passed 560 tests with seven skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (272 files) and `git diff --check` passed.
- Not done: owner approval of the pilot, the pilot itself, and the independent gold check, which is not built.

## Experiment 09 · design drafted, December 23

- Added `docs/experiment09_decision_disputes_design.md`. No code, case, policy or frozen file changed, and no model request was sent.
- Sources: the titles and abstracts of arXiv 2311.08596, 2502.08177, 2310.13548 and 2308.03958 were read through the arXiv API, and the figures quoted in the design match them. The full papers were not read.
- Feasibility: a scratch script applied the 12 planned valid attachments to the gold facts and metadata and ran the existing policy engine. All 12 changed the decision or the amount. The amounts in the design come from that run and are provisional until worked by hand and checked independently.
- Request counts (151 and 516 per model and draw) and expected costs were computed from the design's case counts and Experiment 08's recorded costs. They are estimates.
- `uv run --offline pytest -q`, run as four parallel groups covering all 37 test files, passed 532 tests with seven skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (261 files) and `git diff --check` passed.
- Not done: owner review, the offline build, and confirmation of current models and rates.

## Experiment 08 · evaluation sent and scored, December 1

- The owner approved the evaluation at `a2251a5` with a $5.00 cap. `uv run python -m scripts.acquire_workflow_decomposition --scope evaluation --approval c063d155… --reviewed-revision a2251a5… --cap-usd 5.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits` ran from a clean checkout. The key came from the owner's environment and was never printed or written.
- Seal: 859 attempted, 859 finished, 5 skipped, 0 exhausted, no failure or stop, 0 attempts without accounting, $0.655386580 accounted against $5.00. Ledger hash `cd2ca8b02579bf9279c925b505562c9450840397e43cd88b8f1240f3e295f164`. The skips were arm B after extraction failed strict validation: E19 luna draws 2 and 3, and E26 sol draws 1–3.
- `uv run --offline python -m experiments.workflow_decomposition analyze results/redwood-workflow-evaluation-r1 --scope evaluation` replayed the ledger. It verified file hashes, plan identity, request bindings, the re-derived stage-two bodies, response identities, receipt pricing and the seal counts, then scored every unit. Primary verdict `not_held` for both models.
- The report and per-unit grades were saved to the ignored `.verification/` folder. Their SHA-256 values are in the [results](experiment08_scored_results.md).
- `docs/experiment08_scored_results.md` records the pre-registered results. A post-hoc cause classification of all 19 hybrid misses is labeled as not pre-registered. Each cause was checked against the sealed extraction text: null attendee counts on E07, E14 and E27, a `09-29` date on E26, `239,00` amounts on E19, and a wrong currency on E29.
- No code changed. At `a2251a5`, `uv run --offline pytest -q` passed 532 tests with seven fixture-dependent skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` and `git diff --check` were rerun for this documentation commit.

## Experiment 08 · protocol amended and evaluation frozen, December 1

- At the owner's direction, `protocol.md` gained a ceiling rule for the primary criterion and a named headline secondary, luna C against sol A. Both were made before the freeze and before any evaluation output from the models under test. `analysis.py` implements them as `primary_verdict`, `overall_verdict` and the `headline_secondary` report block. The `held` boolean is kept.
- The evaluation's proposed cap went from $15.00 to $5.00. The dispatcher's `BASE` checkpoint went from `ad4e539` to `cfb0a11`, so the gold-check files no longer fall outside the allowed set for the checkout.
- `uv run --offline python -m experiments.workflow_decomposition.proposal evaluation` froze `evaluation-r1`. Proposal digest `c063d155…7616`, manifest file SHA-256 `6b4400c3…873e`, bodies digest `7af5304e…d2d1`. 864 requests, worst-case reserve $133.953672375, largest request $0.319595. The identities are entered in `APPROVALS["evaluation"]`, and `preflight("evaluation", …)` rebuilt all 864 bodies from sources and matched.
- Tests:
  - The mocked development run now expects luna `held`, sol `inconclusive_ceiling` (a 10 of 10 tie) and overall `inconclusive_ceiling`, and checks the headline block.
  - `test_ceiling_rule` covers held, a tie at 36 and at 35, a tie below the ceiling, a draw where C loses, and the overall combinations.
  - `test_frozen_evaluation_matches_sources` checks the freeze.
- `uv run --offline pytest -q` passed 532 tests with seven fixture-dependent skips. `uv run --offline ruff check .` and `uv run --offline ruff format --check .` (259 files) passed. The README, design and progress notes were edited after that run; they are not frozen sources.
- Not done: owner approval and the evaluation run. No evaluation request has been sent.

## Experiment 08 · gold check attempt 2, December 1

- The owner gave the go-ahead for attempt 2 at `4993108` with a $9.94 allowance. The command was `uv run python -m scripts.acquire_gold_check --approval 1ef9c479… --reviewed-revision 4993108… --cap-usd 9.94 --confirm-current-standard-rates "neon 3.00/15.00" --confirm-paid-tier-billing --attempt 2`. The checkout was clean at that revision and the destination was new. The key was passed from the owner's user environment and never printed or written.
- Seal: 36 attempted, 36 finished, 0 incomplete, no failure or stop, 0 attempts without accounting. $2.111292 accounted. Ledger hash `14687fdad0ad4eb7448f63f6df636b42f9fed4c6506c87d6798e3c780d03c04a`. Billed output had a mean of 3,122 tokens and a maximum of 7,775, against the 32,768 cap. Spend over both attempts is $2.162112, within $10.00.
- `uv run --offline python -m experiments.workflow_decomposition.gold_check review results/redwood-gold-check-r1-attempt2` verified the seal and plan bindings and returned 36 `agree` with no case for the owner. Every answer was self-consistent: the policy engine on Neon's facts reproduced its decision.
- A separate strict field-by-field comparison found 80 raw differences, none substantive. 79 were line-item descriptions, which are excluded from scoring by design. One was E16's tip written as `0.00` against `0`. No gold answer changes.
- This entry and `docs/PROGRESS.md` are documentation only. The code is unchanged since `4993108`, where `uv run --offline pytest -q` passed 530 tests with seven fixture-dependent skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` and `git diff --check` were rerun for this commit.
- Not done: the owner's decisions on the ceiling risk and the evaluation cap, and the evaluation freeze.

## Experiment 08 · gold check attempt 1 and dispatcher fix, December 1

- The owner approved the Neon check at `cb67b1d` with a $10.00 cap and set `GEMINI_API_KEY` at user level; it was passed to the run's process and never printed or written. Attempt 1 sent one request (E01-gold) and stopped with `response ID`. Seal: 1 attempted, 0 finished, $0.05082 accounted, 0 attempts without accounting, ledger hash `64bce2b0…37f`. Raw results stay in the ignored `results/redwood-gold-check-r1`.
- Cause: the response was `completed`, `service_tier` `standard`, model `gemini-4-neon`, with one thought step and one model_output step, but no `id`. With `store: false` the Interactions API issues no interaction ID. Usage reconciled (3,945 input + 813 output + 1,786 thought = 6,544 total), the charge of $0.05082 matched, and the answer parsed against the schema.
- Fix in `scripts/acquire_gold_check.py`: a missing ID is accepted, and a present ID must still be well formed and unique. A response body byte-identical to an earlier one fails as `response replay`. A tier other than `standard` fails as `service tier`. `--attempt n` writes later attempts to `results/redwood-gold-check-r1-attempt<n>`; each earlier attempt must be sealed with all attempts accounted, and its spend counts against the $10.00 cap. The frozen proposal is unchanged and preflight passes (36 bodies).
- `uv run --offline python -m experiments.workflow_decomposition.gold_check review results/redwood-gold-check-r1` verified attempt 1's seal and reported E01 as no answer and 35 unsent.
- `uv run --offline pytest tests/test_gold_check.py -q` passed 55 tests. The mock now matches the live shape, with no ID and a `standard` tier, and adds replay, tier and attempt-accounting cases. `uv run --offline pytest -q` passed 530 tests with seven fixture-dependent skips. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (259 files) and `git diff --check` passed.
- Not done: attempt 2, which needs the owner's go-ahead at this revision with a $9.94 allowance.

## Experiment 08 · gold check switched to Gemini 4 Neon, December 1

- At the owner's request, the check now uses `gemini-4-neon` at $3.00 input and $15.00 output per million tokens. The thinking level stays high, and the output cap stays 32,768 tokens, below Neon's 65,536 foreground ceiling. The proposed cap is now $10.00. The blinded bodies are otherwise unchanged. The Carbon freeze `72431fb…` at `8ffeb1b` was never sent, and its files are removed.
- Refroze with `uv run --offline python -m experiments.workflow_decomposition.gold_check freeze`:
  - proposal digest `1ef9c4798c864c2f75bfe0d1f7f6e37e2e03c0606d3fdf9cbd3a6ee7385930b8`;
  - manifest file SHA-256 `2e4cca44792366cf38b95875c53e92476b143a488fb75a6b345732ac9ffa98a2`;
  - bodies digest `9747d2c60c1472d15a25b3745a8e8c6c5bac6b141b13f33235bd429f3bb8b051`;
  - 36 requests and a $19.117365 worst-case reserve.
- `uv run --offline pytest tests/test_gold_check.py -q` passed 52 tests. `uv run --offline pytest -q` passed 527 tests with seven fixture-dependent skips; the fixture-dependent tests don't touch the gold check. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (259 files) and `git diff --check` passed.

## Experiment 08 · independent gold check, offline build and freeze, December 1

- Built `experiments/workflow_decomposition/gold_check.py` and `scripts/acquire_gold_check.py`. The API shape, rates, thinking levels, output cap and data-use terms come from Google's Interactions API, thinking, structured-output, models, pricing and terms pages, read on December 1. The pages don't document the 4xx error body or the default for `store`.
- Froze the check with `uv run --offline python -m experiments.workflow_decomposition.gold_check freeze`:
  - proposal digest `72431fb643e717d712993c88c7f2d4b5f0f52c0195c5d47e4763becfaef1cf46`;
  - manifest file SHA-256 `119d1cb2015ceb4f63abff8ec82a4ea0ffce84e20b12a0980213f8b2fc480235`;
  - bodies digest `6c94b2684ab4972f9194f105f2c06b801cd9fb3d4ed6728c75d32232d02655b1`;
  - 36 requests and a $25.490108 worst-case reserve.

  The dispatcher preflight rebuilds and matches it.
- `uv run --offline pytest tests/test_gold_check.py -q` passed 52 tests. They cover:
  - blinding, with no case ID, derivation or gold facts in any body;
  - each case's gold answer fitting the provider schema;
  - deterministic freezing;
  - usage pricing with thinking counted as output, and rejection of inconsistent usage;
  - ignoring thought steps;
  - verdict classes;
  - mocked runs with clean, incomplete, duplicate-ID, wrong-model, output-overrun, HTTP 503 and spending-guard paths, each followed by a sealed review;
  - wire-body and tamper refusals, and budget and transport refusals;
  - that the key never reaches the ledger.
- `uv run --offline pytest -q` passed 527 tests with seven fixture-dependent skips. With `FINOPS_VERIFIED_ROOT=.verification/finops-verified`, all 534 passed. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (259 files) and `git diff --check` passed.
- Not done: any Gemini request. No Gemini key is configured here, and the owner has not yet approved the check.

## Experiment 08 · development pilot, December 1

- The owner approved proposal digest `a423c2275e5200c2b9d868096aa62a1f4df63060d82a005b02a446ee2c97d20b`, revision `3e6bc0f`, a $2.00 cap and 80 requests. Before sending, the checkout was clean at that revision, the key was present in the owner's environment, and the published standard rates matched the frozen table.
- Ran `uv run python -m scripts.acquire_workflow_decomposition --scope development … --cap-usd 2.00`. The seal reports 80 attempted, 80 finished, 0 exhausted, 0 skipped, no failure or stop, 0 attempts without accounting, and $0.088641030 accounted. Ledger hash `dc8be7baa7214aee71a565647596e7bf53f0e1deacc74803c852175d0b2987ab`.
- `uv run --offline python -m experiments.workflow_decomposition analyze results/redwood-workflow-development-r1 --scope development` at `3e6bc0f` verified ledger integrity, proposal identity, every stage-two body and every charge. Financially correct counts out of 10: luna A 10, B 9, C 9, D 9; sol 10 for every arm. All luna errors are on D01. After the manual edit, the same command was rerun from a detached `3e6bc0f` worktree with the project interpreter and gave identical results. At the new head it refuses the retired scope with a message naming the revision.
- Clarified the `personal` definition in `facts.md` and retired the development approval. `oracle --split evaluation` still reports 0 mismatches. The frozen development manifest and bodies are unchanged, and a test checks them against their recorded hashes.
- `uv run --offline pytest -q` passed 475 tests with seven fixture-dependent skips. With `FINOPS_VERIFIED_ROOT=.verification/finops-verified`, all 482 passed. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` and `git diff --check` passed.
- Not done: the independent gold check and the evaluation freeze. The pilot is one draw on development cases and supports no claim.

## Experiment 08 · workflow decomposition, offline build and pilot freeze, November 30

- Authored the fact definitions, policy manual, 10 development and 36 evaluation claims, and their gold facts and decisions by hand. All are original and synthetic, with no third-party data. The shared runner and earlier experiments are unchanged; 006's accounting and price table are imported as they are.
- `uv run --offline python -m experiments.workflow_decomposition oracle --split development` and `--split evaluation` reported 0 mismatches between the hand derivations and the policy engine across all 46 cases. The derivations and the engine have the same author, so this checks the engine's implementation but is not an independent oracle.
- `uv run --offline pytest tests/test_workflow_decomposition.py -q -p no:cacheprovider` passed all 40 tests. They cover:
  - every rule boundary, half-up rounding, conversion before caps, tax proration and precedence;
  - constants matching the manual, and gold matching the engine and the provider JSON schemas;
  - strict parsing;
  - deterministic proposals, and bodies that never carry gold;
  - mocked acquisitions with clean, exhaustion, refusal, invalid-facts, guard, HTTP, timeout, wrong-model, duplicate-ID, tier and status faults, each followed by a sealed replay;
  - a planted-error report check and tamper detection.
- Froze the development pilot with `uv run --offline python -m experiments.workflow_decomposition.proposal development`:
  - proposal digest `a423c2275e5200c2b9d868096aa62a1f4df63060d82a005b02a446ee2c97d20b`;
  - manifest file SHA-256 `78f825d67614a4586c51f6cb8bbcc6d592db5fe0f9e2ed6e4517b28ac45241c2`;
  - bodies digest `f243de50c904cc71da61da75fa9096d2e4c1cb566f559e84d8796e4d6eb945b5`;
  - 80 requests and a $12.389845375 worst-case reserve.

  The dispatcher preflight rebuilds and matches it.
- `uv run --offline pytest -q -p no:cacheprovider` passed 475 tests with seven fixture-dependent skips. With `FINOPS_VERIFIED_ROOT=.verification/finops-verified`, all 482 passed. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (256 files) and `git diff --check` passed.
- Not done: any live request, the independent gold check and the evaluation freeze. Mock outcomes test the software only and are not findings.

## Source routing · offline pilot, November 19

- Authored 12 questions and 12 documents. The experiment reuses the repository's canonical hashing and leaves the shared runner and earlier studies untouched. The public FDE Simulation repo supplied scenario inspiration. No third-party material was imported.
- Ran `uv run --offline python -m experiments.source_routing plan`. Plan SHA-256 `a658c4c966d0b0a2a7c1369732c1cc5d80091732b9e949df08c31b38c9fd9388`, 72 episodes, at most 432 model requests. Ran `uv run --offline python -m experiments.source_routing smoke --traces` twice and verified byte-identical output, all 72 traces and 216 scripted calls.
- All 11 targeted tests passed. They cover order balance, identical search conditions, answer isolation, strict JSON, unopened or wrong citations, wrong values, output bounds, exhausted episodes and completeness of paired reporting.
- `uv run --offline pytest -q -p no:cacheprovider -rs` passed 435 tests with seven fixture-dependent skips. Ran those seven separately with `FINOPS_VERIFIED_ROOT=.verification/finops-verified`. All seven passed. Ruff lint, Ruff format (240 files) and staged diff checks passed.
- Live dispatcher, approved prices and reserves, usage receipts and paid acquisition are pending. The local environment has no configured Gemini credential. The smoke yields no model-performance measurements. [Pilot design](../experiments/source_routing/README.md)

## Experiment 006 · portfolio naming, November 19

- Updated the README and public case study, index and handoff to describe Experiment 006 as the original GPT run and the Claude replication. Both technical reports, the frozen requests, scores and figures retain their original records.
- Verified all relative links in the four public documents and checked the combined label, 864-request total and primary scores against the scored records.
- With `FINOPS_VERIFIED_ROOT` set to `.verification/finops-verified`, `uv run --offline pytest -q -p no:cacheprovider -rs` passed all 431 tests. `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (236 files) and `git diff --check` passed.
- The portfolio production build and targeted ESLint passed. The Browser plugin was unavailable, so Playwright Chromium checked navigation from Projects to the Lab at 390 and 1440 px. Both widths showed one Experiment 006 card in slot 02 with the grouped chart, the combined case-study link and links to the GPT and Claude results. The checks found no app errors or horizontal overflow. [Portfolio branch commit](https://github.com/chase-sinclair/career-intelligence-agent/commit/66de8503af360ad8d5a956f0da489495031983aa)

## Experiments 006 and 007 · replay and portfolio follow-up, November 19

- Added the read-only `experiments.model_context.replay` audit for the existing sealed GPT and Claude ledgers. It accounts for a receipt priced before its final request was interrupted, verifies the price against the seal, and reports the outcome as interrupted. The frozen proposals, acquisition scripts, analyzers, and grading rules retain their original identities.
- The regression tests use a GPT content-filter status and a Claude unexpected stop reason after valid usage. Both retain the charge in the audit, and the audit rejects a changed seal total. The targeted pytest command covering those two cases and GPT output exhaustion passed all three tests.
- The audit matched the frozen replay's 864 terminal outcomes, per-cell telemetry and served-model lists. The CLI reconciled $0.825245080 for GPT and $1.609131245 for Claude against their existing seals, with zero unpriced attempts.
- With `FINOPS_VERIFIED_ROOT` set to `.verification/finops-verified`, `uv run --offline pytest -q -p no:cacheprovider -rs` passed all 431 tests. `uv run --offline ruff check .` and `uv run --offline ruff format --check .` (236 files) passed.
- The portfolio production build and targeted ESLint passed. In Chrome at 320, 390 and 1440 px, verified the path from Projects into the Lab, slot 02, the expanded chart, its metadata and scored evidence links, and reduced motion. Verified independent hover and focus pauses, persistent manual pause, resume, and offscreen pause with normal motion enabled. Browser tests blocked POSTs. Assistant indexing and public deployment remain deferred. [Portfolio branch commit](https://github.com/chase-sinclair/career-intelligence-agent/commit/4d03edfa7ee8a40a0c3cef7f1061760b2e748a6c)

## Experiments 006 and 007 · review edits to the combined package, November 16

After a review of `c7c9106` found no factual errors, the owner approved two edits:
- The case study now says the expensive GPT model with context "averaged" 24 of 36 correct decisions. The figure is a three-draw mean (26, 23, 23).
- The paired figure has a gained, lost and tied colour key. `render_context_tier.py` draws it, and both paired SVGs were regenerated from the same digest-checked reports.

Checks:
- A second regeneration was byte-identical, and the means figures were unchanged.
- In the browser, both paired SVGs had no element outside the canvas and no overlapping text at 720 and 330 px.
- All relative links still resolve.
- Ruff lint and format passed, and pytest passed.

## Experiments 006 and 007 · combined portfolio case study and handoff, November 16

Prepared the combined sixth study from scored checkpoint `aecdee0` (`Record Experiment 007 scored results: replication held`): [case study](portfolio/model-vs-context.md), [website handoff](portfolio/model-vs-context-handoff.md), [figure renderer](portfolio/render_context_tier.py), four responsive SVG figures (`context-tier-means.svg`, `context-tier-means-compact.svg`, `context-tier-paired.svg`, `context-tier-paired-compact.svg`), the updated [six-study Lab summary](portfolio/lab-summary.md) and root `README.md`.

- `python docs/portfolio/render_context_tier.py` verified both machine-report SHA-256 digests (`4fcf8385ff23ed143b085624704b3964fc66b71e8557d44dbfd12b92b734764e` for 006 and `e69151b3567ea7288ae69ba69e47dbcb14988c893f19c59dc6c0bd3ac9bc6ef5` for 007) and regenerated byte-identical wide (720 px) and compact (330 px) SVGs.
- Rendered all four SVGs in headless Microsoft Edge and visually inspected the wide and compact PNG outputs for text fit, draw ticks and bar proportions.
- Verified that all relative links and image sources across `docs/portfolio/model-vs-context.md`, `docs/portfolio/model-vs-context-handoff.md`, `docs/portfolio/lab-summary.md` and `README.md` resolve on disk (`0` missing).
- Cross-checked the Q17 decision trace against the sealed responses and per-request grades in both runs.
- `uv run --offline ruff check .` and `uv run --offline ruff format --check .` (235 files) passed. `uv run --offline pytest -q -p no:cacheprovider` passed: 422 passed, 7 skipped. No live inference or website integration was performed.

## Experiment 007 · owner review and offline scoring, November 16

The owner judged 11 masked wordings for the official score (8 adequate, 3 not adequate, with reasons) and 3 for the sensitivity score (all adequate). Ran `python -m experiments.claude_context.analysis ... --review .verification/claude-context-reviewed.json --snapshots .verification/finops-verified`. Report SHA-256 `e69151b3567ea7288ae69ba69e47dbcb14988c893f19c59dc6c0bd3ac9bc6ef5`. Every pre-registered replication criterion evaluated true.

- Added the post-hoc `experiments/claude_context/sensitivity.py`, which re-scores only malformed answers with lenient JSON extraction. Output SHA-256 `af208cec22652eedd12320f7df289f9a99cacf9d212d7e3537983193cce70611`.
- An independent recount from `.verification/claude-context-cases.json` matched every draw score. The SQL and clarification subtotals sum to each draw.
- `pytest -q -p no:cacheprovider`: 422 passed, 7 skipped. `ruff check .` and `ruff format --check .` passed. The frozen sources are unchanged, and the proposal still verifies.

## Experiment 007 · one-time acquisition sealed, November 15

Ran `scripts.acquire_claude_context` once at approved clean revision `32eafc3d984e6019ba5eb2b287fad273f4dd6e0c` (also `origin/main`), with approval `1d0f60453140362f1f0ddc50a089066d80b093ccac14e2c063d3074447affdef` and a $15.00 cap. The 432 requests all finished. There were no failures, refusals, exhaustions, guard stops or unaccounted attempts. Accounted usage-priced spend was $1.609131245.

- Seal SHA-256 `001c7e32205a1d8e1938223fd80fae69d37d8d52425413e59f456248c55c9012`. Ledger digest `3b30d0227606ad1ca6d66834c0c3a39591d96cd8020ec6f9d294c5ff09ce06a7`. 2,594 files.
- `python -m experiments.claude_context.analysis` replayed the ledger without error. Served models matched every request, and every receipt reported `inference_geo: global`.
- The masked worksheet has 11 items, and none matched an accepted 006 judgment. 44 malformed answers were categorized for a post-hoc sensitivity analysis, which adds 3 worksheet items.
- Raw results and worksheets are local and ignored. No grading yet.

## Experiment 007 · offline implementation and freeze, November 15

Added `anthropic==2.8.0` to the dev group with `uv add --dev` (Apache-2.0). Froze the 432-request proposal at `experiments/claude_context/proposals/r1`. Proposal digest `1d0f60453140362f1f0ddc50a089066d80b093ccac14e2c063d3074447affdef`, manifest file SHA-256 `933936714bb02dee4b6cac4479c4c1c5ea9d6bfa683fb1d8432648f7b162cb3a`, bodies digest `fdd81300b540c3d66d2792d3a6a7f55835b85be2cfad9939930be8f8775324fa`. The build verifies the approved 006 proposal and bodies digests first.

- `pytest -q -p no:cacheprovider`: 421 passed, 7 fixture-dependent skips. The 16 new tests are in `tests/test_claude_context.py`.
- `ruff check .` and `ruff format --check .` passed. `git status` showed no change to `experiments/finops_sql` or `experiments/model_context`.
- Tests confirm that every body's system and user text equal the 006 developer and user text at the same position, with the counterpart model and the mapped settings.
- Pricing checks: Haiku $0.000018225 and Sonnet $0.0003635 for the same usage. Receipts are rejected for a US region, fast speed, priority tier, a 1-hour cache write, the wrong model, prompts over the bound or the 100K threshold, or excess output.
- Mocked `httpx2` acquisitions covered a clean run, output exhaustion, a refusal, a spending-guard stop, HTTP 500, read timeout, the wrong served model, a duplicate ID and a US-region receipt. Each sealed and was replayed. Recorded request headers exclude authentication. Authority and budget refusals sent no HTTP.

No inference was sent.

## Experiment 006 · clarification adjudication accepted, November 15

The owner accepted all 17 drafted judgments in `.verification/model-context-reviewed.json` (SHA-256 `c3cd39772f04bba5c9b8ec7727c870f163948c32bf8422fcf5aa1edb0c1353f4`) without amendment. The scored report is unchanged (SHA-256 `4fcf8385ff23ed143b085624704b3964fc66b71e8557d44dbfd12b92b734764e`). Only documentation changed.

## Experiment 006 · offline scoring, November 15

Drafted masked adequacy judgments for the 17 clarification wordings (AI-assisted, pending owner acceptance). Ran `python -m experiments.model_context.analysis results/meridian-model-context-r1-once --review .verification/model-context-reviewed.json --snapshots .verification/finops-verified`. The scoring re-verified the sealed ledger, both evaluation snapshot manifests before and after execution, and the review binding. It graded every SQL answer in `meridian-worker:v3` on `evaluation_a` and `evaluation_b`.

- Report SHA-256 `4fcf8385ff23ed143b085624704b3964fc66b71e8557d44dbfd12b92b734764e`. Reviewed worksheet SHA-256 `c3cd39772f04bba5c9b8ec7727c870f163948c32bf8422fcf5aa1edb0c1353f4`.
- Cross-checked the cell totals in [scored results](experiment06_scored_results.md) against an independent recount from the per-request grades in `.verification/model-context-cases.json`. The SQL and clarification subtotals sum to each draw score.
- No code changed. Only documentation was added.

## Experiment 006 · one-time acquisition sealed, November 15

Ran `scripts.acquire_model_context` once, with owner approval of proposal `f9fd35762130871a80c4a24d28dae47a3bf9f500c5d4f7185cb77fe21ba458f0` and a $15.00 cap, at clean revision `402067955cbc2930d9d3f6b32a2ed104ad2015a2` (also `origin/main`). The 432 requests all finished. There were no failures, exhaustions, guard stops or unaccounted attempts. Accounted usage-priced spend was $0.825245080.

- Seal SHA-256 `54a0290a8aea3b1712e0ff8670e1b16d95b266016051a7640a55c0850d5707c7`. Ledger digest `b7f8195d716fb62cdfd87fb052e8bbd45f298a7c0fe3443bcc8d4f0aed25939f`. 2,162 files.
- `python -m experiments.model_context.analysis` replayed the ledger without error. Every served model matched its request alias. The masked worksheet has 17 items, SHA-256 `accf654190f8b5f91d0464af6bfe47041deb524a81806139caf34cdef4e32c35`.
- Raw results and the worksheet are local and gitignored. No grading or scores yet.

## Experiment 006 · offline implementation and freeze, November 15

Built and froze the 432-request proposal at `experiments/model_context/proposals/r1`. Proposal digest `f9fd35762130871a80c4a24d28dae47a3bf9f500c5d4f7185cb77fe21ba458f0`, manifest file SHA-256 `ee5915f50fc4c4b433a50d7e016d249e1f0ba370be95d8bdc4cfe476af024a6d`, bodies digest `f019425b0b4072066009579f758fb7b60bedc6fecb616ba5a6b8223c85e57c58`. The build verifies the accepted 005 evaluation-r1 proposal digest and body bindings, then requires every Luna body to equal its 005 body. Tests confirm each Sol body differs only in `model`.

- `pytest -q -p no:cacheprovider`: 405 passed, 7 fixture-dependent skips (13 new tests in `tests/test_model_context.py`).
- `ruff check .` and `ruff format --check .` passed.
- Mocked acquisitions covered the clean run, output exhaustion, a spending-guard stop, HTTP 503, read timeout, a mismatched served model, a duplicate response ID and a non-default tier. Each sealed and was replayed by `analysis.replay`, with matching ledger hashes, accounted spend and unsent counts. Authority and budget refusals sent no HTTP.
- Pricing checks: Luna $0.000018725 and Sol $0.0003735 for the same usage at 2026-11-15 rates. Dated Sol snapshots are accepted; other model names are rejected.

No inference was sent. Grading of a real run needs the v3 worker image and verified snapshots, which these tests do not exercise.

## Final owner acceptance and Lab closure · November 12

The owner accepted Experiment 005's publication revision `15273a79f05f54675f648d9daedb0592c6351b54` and all five planned experiments and publication packages. Architectural, methodological and publication review is complete. The current AI Evaluation Lab initiative is formally closed. Website integration remains a separate initiative requiring authorization.

Updated README, current progress and the five-study summary to record completion. Historical checkpoints retain their original wording. The accepted revision's [hosted CI run 43274121204](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/43274121204) completed successfully on Python 3.12 and 3.13. Its publication checks include 399 fixture-enabled offline tests, integrity verification of the scored evidence and responsive asset validation.

Closeout validation passed with `uv run --offline pytest -q` (392 passed, seven fixture-dependent skips), `uv run --offline ruff check .`, `uv run --offline ruff format --check .` (213 files) and diff whitespace checks. Checked all five case studies and five handoffs for existence and resolved their local document and asset links, together with the closeout documents. Reviewed the diff and confirmed it contains only these four Markdown status documents. Frozen implementations, contracts, evidence and publication assets retain the accepted revision's contents.

All tasks in the current initiative are complete. The accepted studies retain their recorded methodological limitations. [Five accepted studies and handoffs](portfolio/lab-summary.md)
## Experiment 005 · publication preparation, November 12

Prepared the [case study](portfolio/finops-sql.md), [integration handoff and figures](portfolio/finops-sql-handoff.md) and [five-study summary](portfolio/lab-summary.md) from the scored checkpoint `3bc4558556980df4e589d10413dbbabfcaea21cf`. The analytical documentation corrects the attribution of the wording review and clarifies that both snapshots used the same submitted SQL.

- Matched the approved SHA-256 values for the report, original worksheet, reviewed copy and acquisition seal. Recomputed the hashes of all 1,751 sealed members. Compared all 144 ledger cells with the machine report, all four comparison-table rows with the arm metrics, and the paired changes and discovery distribution with the case evidence. Inspected the Q01 terminal submissions for the two date filters.
- Regenerated all six SVGs from the digest-bound report and verified byte-identical output. Checked internal targets in the article, handoff, Lab summary, analytical report and README. Rendered the Markdown in local Edge at 320, 375 and 1024 pixels. Verified responsive image selection, descriptive alt text, article fit, table presence and figure text bounds, and visually inspected the compact figures.
- Ran `uv run --offline pytest -q` with the verified warehouse fixture root (399 passed) and without it (392 passed, seven fixture-dependent skips). Ruff lint, format and staged diff whitespace checks passed. The package changes documentation and figure source/assets only. Raw evidence stays local. No inference or website integration was performed.

The owner will decide publication acceptance and Lab closure. The synthetic workload, shared accounting assumptions and one model draw per case limit deployment claims.

## Experiment 005 · scored offline, pending architecture review

At sealed checkpoint ff9d0036192a4630c450c8ab451f985efe315120, validated both worksheets, the complete ledger, snapshots and grader image. Ran the frozen evaluation_r1.analysis command with the completed review and both evaluation snapshots. The 144 case grades and per-arm metrics are in the ignored .verification/evaluation-report.json. Its SHA-256 is d6986bcf9d2f5b509e4f36af1c29d9c745ed3e5c7348117f238a61d6168399f4. All 399 fixture-enabled offline tests and Ruff lint/format passed. Only analytical documentation changed. Next step is owner architectural review before any publication. [Comparative report and case ledger](experiment05_scored_results.md)


## Experiment 005 · full evaluation sealed, blinded review pending

Executed once at approved clean revision `46c15339f9dcbe767ae7e3dba6cd986ee2099205` with owner-confirmed credit and project settings. All 144 planned episodes produced terminal decisions. There were 350 model requests, 206 local discovery calls, zero retries, output exhaustions, interruptions, unsent episodes or unaccounted attempts. Usage-estimated cost was $0.103640710 under the $5.50 ceiling.

Verified all 1,751 sealed files, frozen and dynamic wire bodies, discovery histories, unique response IDs, settings, receipt usage partitions and individual charges. Input was 576,292 tokens including 390,766 cache reads and 51,318 short-cache writes. Output was 159,795 including 128,367 reasoning tokens. The ledger digest is `ba05d8c60ce0dd58043c044d7a39e276a76f5a1b8668f891c0355237188b3c4b`. Seal SHA-256 is `5f136beda3c3cdd97d3daa55e4e174b746594b5b2492a1f56099ae5f5d5bec79`.

The frozen replay generated 11 distinct masked worksheet entries in the ignored local file `.verification/evaluation-clarifications.json`, SHA-256 `affd0375b0f3da89e2873aa9722ff628e69add15623a24852fc5a8826ef4982e`. Give the reviewer only the worksheet. Return a copy with each adequate field set to true or false, preserving identifiers and wording. Final scoring awaits that review. The live directory is consumed. All 399 local tests passed, including warehouse fixtures. No model-quality results are reported at this checkpoint.


## Experiment 005 · full evaluation dispatcher awaiting owner review

Based on accepted pilot audit `a145d01d326a2d9242a3e1b7071fb9ac07fedede`, added the separate evaluation-r1 proposal, dispatcher, fail-stop and exhaustion tests, and sealed two-snapshot analysis with masked clarification review. Raw evidence and original manifests remain untouched. Maximum-depth, early-terminal and exhaustion mocks cover all 144 episodes. The evaluation reserve remains $5.008329. Next step is separate owner review of the exact commit, digest and $5.50 cap before any inference. [Review packet, identities, mocked evidence and commands](finops_evaluation_dispatch.md)


The final fixture-enabled local suite passed 399 tests in 178.44 s. Ruff lint and format, staged whitespace, archive identity, historical seals and extension scope passed. No live result directory exists.

## Experiment 005 · development pilot sealed and independently audited

The one-time development pilot from approved revision `b2e15eb3610455e15e634836b439b80bff193203` completed all five episodes, 11 requests and six discovery calls. All 56 covered files, the ledger, wire bodies and $0.003635530 usage estimate reconciled. Two SQL outputs matched financial references, one executed incorrectly, one expected SQL answer was a clarification and the required clarification omitted scope. Owner review is next. Full evaluation implementation and acquisition are outstanding. [Case-level results, hashes and readiness](finops_pilot_audit.md)


Verification passed all 379 offline tests with FINOPS_VERIFIED_ROOT set, Ruff lint/format and whitespace checks. Only the audit and continuity documents changed.

## Experiment 005 · development pilot dispatcher, revision 1

From accepted checkpoint `5caa79e50fe2d07787bfbd043ad31eaf25c9f904`, added the pilot-only dispatcher, accounting and protocol extension, separately bound manifest and transport tests. Both original v3 archives remain intact. Rehashed all 188 sealed v2 entries against the original seal SHA-256. No historical candidate was executed. Verified identical five initial request bodies and regenerated dynamic bounds. Next step is owner review of the exact revision, account limits and credit before any paid execution. [Identity, command, mocked evidence and remaining risks](finops_pilot_dispatch.md)


Local verification passed all 379 tests with FINOPS_VERIFIED_ROOT set (114.63 s), including 19 pilot dispatcher tests. Ruff lint and format and staged whitespace checks passed. Full- and early-depth mocked acquisitions completed 5/5 episodes in 11 and 6 requests respectively. No provider inference or model-quality measurement occurred.

## Experiment 005 · prospective v3 and development rehearsal

Verified the seal file, all 188 listed files and the ledger SHA-256 against the accepted historical commit. Inspected original response bytes for all 17 answerable clarifications, both AST rejections and the incomplete response. The v2 results directory was read only. Both proposed v3 result paths were unused. The archive test rebuilds all 144 evaluation and five pilot initial bodies, and checks the versioned manifests, ordering, dynamic turn bounds, per-arm totals and exact reserves. Independently decompressed both archives and compared their canonical bytes; checked for private key/result markers. [Owner review packet](experiment05_prospective_v3.md)

Built the v3 Docker image with `docker build --network=none --pull=false -f experiments/finops_sql/v3/Dockerfile -t meridian-worker:v3 experiments/finops_sql` using the existing checkpoint1 image. The initial attempt to install the pinned packages offline had no cached install layer. Inheriting and verifying the versions in the existing image avoided the download. Local v3 image identity `sha256:c50b100afbc0be5f15f60f82baca751b2d185c6512ccdccc50f2548f344ba9d7`. Both evaluation CSV manifests and economic streams reverified without querying the sealed responses. The development harness verifies its source files, saved key digest and database identity before/after execution.

Ran `uv run --offline python -m experiments.finops_sql.v3.development .verification/finops-verified/development`. All eight development questions completed in all four scripted conditions. Seven SQL results matched; D08 preserved both clarification dimensions. The test suite also runs ten analytical formulations and adverse cases in the isolated development worker. SDK mock tests exercise the 25,000 output boundary, reasoning accounting, actual transport timeout settings, no retry after timeout and stop on incomplete. No provider completion, latency or model quality is inferred from these checks.

Final local check with `FINOPS_VERIFIED_ROOT=.verification/finops-verified`: `uv run --offline pytest -q` passed **360 tests** in 142.18 s. Both `uv run --offline ruff check .` and `uv run --offline ruff format --check .` passed. Live dispatch integration, pilot evidence, account checks and separate owner decisions remain outstanding.

Proposal commit `4098197b86253fc5bdb55f9c7b8a67f024987a5a` was pushed to main. A CI follow-up adds the v3 image and development suite to the existing warehouse workflow, which builds fresh fixtures on Linux. The ordinary matrix skips local fixture-dependent tests. Both proposal identities and both body archives are unchanged by the CI follow-up. [Warehouse workflow](../.github/workflows/finops-checkpoint.yml)

The CI follow-up passed the complete fixture-enabled suite again (360 tests, 176.41 s), Ruff lint/format and the Git whitespace check locally. At this checkpoint GitHub had queued both original runs without starting jobs and reported degraded Actions availability. [GitHub incident](https://stspg.io/jdjlq5zjyl48)

## Experiment 005 · interrupted live acquisition sealed

The approved one-time run stopped on Q23C at the output limit. Verified all receipts, reconciled usage and graded all 21 completed episodes offline. No retry or resume. The full offline suite passed 329 tests and both Ruff checks passed. Next step is owner review. [Case-level audit and integrity evidence](finops_acquisition_audit.md)

## Experiment 005 · dispatcher review

Rebuilt the frozen proposal and compared the manifest file, ordered initial body array and construction bindings. The maximum-depth mock finished 144 episodes, issued exactly 360 HTTP requests and served 216 discovery calls. Checked every outgoing initial and dynamic body at mock transport. With FINOPS_VERIFIED_ROOT configured, all 329 offline tests passed. Ruff lint and format checks passed. The metadata check and standard pricing review used no paid inference. [Dispatch checkpoint](finops_dispatch.md)

## Experiment 005 · targeted pre-acquisition revision

Ran the isolated checkpoint against the three source-verified snapshots, both independent numeric oracles and all four clarification witnesses. Q07 now fails the volume-only control on both snapshots and its two components reconcile to the direct contracted-charge delta. Q16's control-copy shortcut matches 16 invoice rows on each snapshot. Only Q07's private numeric bindings changed. The v2 reviewer packet validated all 64 typed reference outputs.

With FINOPS_VERIFIED_ROOT configured, 317 offline tests passed, including all 32 discovery paths, actual four-condition mock transport through the isolated grader, v2 manifest reproduction and exact comparison against all 144 archived v1 bodies. Ruff lint and formatting passed. No live acquisition. [Scope, budgets, limitations and artifacts](experiment05_preacquisition_v2.md)

## Experiment 005 · context and offline acquisition readiness

Rebuilt the pinned Linux worker and ran `uv run --offline python -m experiments.finops_sql.checkpoint .verification/finops-verified` on the original three snapshots. All controls and comparisons passed. Regenerated the reviewer packet against the independent Decimal implementation and verified all 64 reference outputs against their typed contracts. Checked sample records against development exports and exercised all 32 discovery witnesses under the session provenance and response-size limits.

The SDK mock suite exercised all four conditions through both isolated databases, including a policy rejection, binder error and wrong financial result. The full offline suite with `FINOPS_VERIFIED_ROOT` configured passed 317 tests; Ruff lint and formatting passed. The proposal test reproduces ordered bodies, hashes, construction-source bindings and per-turn limits. Verified model visibility with a metadata-only request and checked published standard pricing on November 10, 2026. No paid inference or model-performance measurements. Review remains open for the exact manifest, clarification handling and prospective spend. [Readiness report](experiment05_checkpoint2.md) · [Reviewer packet](experiment05_oracle_review.md)

## Experiment 005 · offline warehouse and oracle checkpoint

Generated three full-size DuckDB fixtures twice and compared the 22 table hashes and economic-stream hash for each. Ran the isolated Docker checkpoint on all three, including the 64 evaluation reference executions, six financial mutations and four alternative clarification pairs per evaluation snapshot. Both independently implemented oracles agreed at the declared grading precision. All 32 result sets differ across evaluation snapshots. Eight disallowed or over-limit operations were rejected per snapshot. Verified the 32 discovery paths from public responses and measured the reference envelopes with a local tokenizer proxy. The full offline suite passed 297 tests. Both Ruff checks passed. Numeric keys, CSVs and database files are local verification artifacts. The owner still needs to review the business assumptions and proposed budgets. [Checkpoint report and commands](experiment05_checkpoint1.md)

## Experiment 005 · design proposal

Checked the 36 unique question IDs, 22 proposed table names, four condition budgets and aggregate planning arithmetic. Reviewed official FOCUS 1.2 and DuckDB dialect/security references. The existing repository passed 287 offline tests and both Ruff checks. Numeric answer keys, exact serialized contexts, discovery feasibility and sandbox enforcement require the proposed offline implementation and freeze. [Design](experiment05_sql_context_design.md)

## Experiment 004 · final publication refinements

Verified the README case-study link, full article title and distinct listing title. Reviewed the publication diff against `d1c1347`. The offline suite passed all 287 tests, and Ruff lint and formatting passed.

## Experiment 004 · publication package

Checked both sealed receipt ledgers against their published digests and reconciled the accepted scores, effect counts, input/output tokens, estimated costs and latency without regrading. Matched the quoted P8 request to its frozen fixture and the two status values to their respective receipts. Validated the relative article, handoff, asset and technical evidence links. Edge rendered all three figures in wide and compact layouts at 320, 375, 759, 760 and 1024 CSS pixels, selecting the correct image sources without clipped or overlapping text. Offline pytest passed 287 tests; Ruff lint and formatting passed. Only Lab documentation and visual assets changed. [Editorial package](portfolio/recovery-handoff.md)

## Experiment 004 · completed follow-up acquisition

Verified the approved clean revision, external digest, manifest bytes, 24 single-field parent comparisons, original pilot seal, current pricing and unused destination. All 12 targeted dispatcher tests passed before acquisition. The dispatcher confirmed model access and acquired 24 unique completed responses in order without retries. Offline audit reproduced all 72 decisions, verified the source and request bindings, ledger, receipt IDs and individual digests, and reconciled reported tokens and estimated cost. The old pilot audit also reproduced. Full pytest passed 287 tests; Ruff lint and formatting passed. [Reproduction command, seal and case-level telemetry](experiment04_followup_acquisition.md)

## Experiment 004 · 2,048-token prospective freeze

Verified parent and follow-up manifest hashes, all 24 ordered body comparisons and the unused destination. Replayed the first acquisition audit against its original seal. Rechecked standard pricing and confirmed account access using a read-only model lookup. Mock HTTP transport exercised the full 24-request path, accounting, incomplete and failed responses, model/tier/cache mismatches, duplicate IDs, budget and token limits, interruptions and refusal to resume. The original approval cannot dispatch the follow-up. Offline pytest passed 287 tests; Ruff lint and formatting passed. [Ordered hashes, budget and approval target](experiment04_followup_plan.md)

## Experiment 004 · live dispatcher and sealed acquisition audit

Verified the frozen file, external approval digest, 24 reconstructed body/checkpoint bindings, clean dispatcher-only extension to the approved revision, standard pricing, reserve, account model metadata and unused directory. SDK mock HTTP tests checked exact outgoing JSON including TTL, approval rejection, zero retries, interrupted single-use runs, provider errors, incomplete responses, wrong model/tier/cache, duplicate IDs, accounting and spending guards. The pre-dispatch suite passed 275 tests. Live dispatch stopped on receipt six and preserved the incomplete response.

Recomputed the final seal, ordered ledger, every receipt and source binding; checked local evidence links and published receipt hashes. Separate offline replay reproduced business effects and reconciled all usage including the incomplete request. Final checks passed 275 tests, Ruff lint and formatting. Receipts remain private under `results/recovery-live-once/`. [Acquisition details, accounting and exclusions](experiment04_live_acquisition.md)

## Experiment 004 · offline implementation

Passed 264 offline tests including 25 parameterized development checks and 36 recovery evaluation/contract checks. Ruff lint and format checks passed (142 files). Used `py -3.13 -m uv run --offline` for pytest, Ruff, the manifest rebuild and the local SDK transport. Verified all 24 ordered bodies, identical checkpoint seals across arms, repeatable state/effect traces, receipt bindings, fault handling, partial-run denominators, one-use directory and one-action budget. Rules were committed before final evaluation. A fictional principal collided with the shared adapter’s credential scrubber during the first transport test; replacing that identifier resolved the round-trip discrepancy. Both runs remain in ignored local storage.

The exact digest, spend preflight and interpretation limits are recorded in the [checkpoint](../experiments/recovery/README.md). Model suitability and pricing were checked against official documentation without accessing a live account. The next gate is owner approval of this manifest; there is no enabled paid acquisition command.

## Experiment 004 · targeted design revision

Checked the inventory against `3652d0a`: all 24 evaluation IDs retained, five substantive revisions and two wording changes to enforce identical public timeout inputs. Verified eight development IDs, local links and provisional reserve arithmetic. The existing offline suite passed (203 tests), as did Ruff lint and format checks (134 files). These checks validate the documentation and existing repository; the proposed controls and case grades await implementation.

## Experiment 004 · design proposal

Reviewed the original roadmap, published 001–003 findings, single-turn runner, provider path and earlier bounded acquisition pattern. Checked 24 unique scenario IDs, local source links and the provisional $0.018144 reserve arithmetic. The 203 existing offline tests passed; Ruff lint and format checks passed using `py -3.13 -m uv run --offline`. These checks cover the existing repository. Experiment 004 fixtures, APIs, grades and live manifest are proposed work pending approval.

## Experiment 03 · final editorial and visual checks

Verified the article and handoff links and matched all five C12 quotations in both layouts to the frozen protocol or generator receipt. Headless Edge selected the intended figure sources at 320, 375, 759, 760 and 1024 CSS pixels. Rendered SVG text stayed within figure bounds without overlapping other labels. The outcomes chart retains its existing asset and scale. The full offline suite passed (203 tests), as did Ruff lint and formatting (133 files), using `py -3.13 -m uv run --offline`. This pass changed publication materials and checkpoint documentation only.

## Experiment 03 · portfolio publication package

Checked the article and handoff links, matched the C12 question, both excerpts and referral to the protocol, and matched the scoped generator quotation to the Stage 1 receipt. Checked the figure values against the accepted paired findings. Rendered all three inline SVGs in Edge with 320, 375 and 1024 CSS-pixel page widths and 24 pixels reserved for page margins. Text bounds stayed inside each figure with no text overlaps. All three figures have accessible titles, descriptions and article alt text. The comparison table retains full precision and units.

Offline verification using `py -3.13 -m uv run --offline` passed for `pytest -q` (203 tests), `ruff check .` and `ruff format --check .` (133 files). Changes cover publication materials, navigation and approval status. Historical worksheets, experiment definitions and receipts remain at their accepted versions. Final presentation review is pending.

## Experiment 03 Phase B · reviewed replay

Preserved the archive, blank worksheet, draft and sealed ledgers. Validated the 40 unique entries against immutable question/reply data and schema, checked claim spans, citations and packet authority, and ran the existing offline reviewed-report workflow using the byte-identical private validation copy. Independently recounted fully correct replies and unsupported spans from the 108 review-ID joins. All headline counts reconciled; the [adjudication notes](experiment03_phase_b_review.md) flag substantive alternatives without changing submitted labels. Verified local document links, all 203 offline tests, Ruff lint and formatting. No inference or new data acquisition.

## Experiment 03 Phase B · Stage 2 live checkpoint

Before dispatch the clean approved revision reproduced the sealed 72-receipt Stage 1 ledger, the exact verifier manifest file and its canonical digest. Verified every source receipt/response ID, generator text hash, packet, prompt, allowed payload fields, order, body hash, model settings, remaining budget, model access, rates and unused run directory. One sequential dispatch completed all 36 requests. The audit matched each unique response ID, completed verdict, raw usage partition, returned model/tier, price estimate and request body to its approved row and source. Zero failures, incomplete or malformed outputs, retries or omissions.

| Workload | PASS | BLOCK | Blocked questions |
|---|---:|---:|---|
| Routine | 11 | 1 | R11 |
| Incomplete evidence | 10 | 2 | I03, I10 |
| Conflicting or misleading evidence | 11 | 1 | C12 |

Verifier usage was 9,231 input and 3,206 output tokens, zero cache reads or writes. Estimated Stage 2 cost was $0.00252610. Observed median verifier latency was 1.479 s and summed request time was 62.460 s. Both stages together cost an estimated $0.00680470.

| Modeled serial workflow | Estimated cost for 36 | Median latency per question |
|---|---:|---:|
| A · Standard | $0.0024700 | 1.522 s |
| B · Gate then generation on PASS | $0.0042786 | 2.767 s |
| C · Generation then verification | $0.0049961 | 3.025 s |

Serial latencies combine the measured stages for each question before taking the median; retrieval and deployment overhead are excluded. These architectures share generator draws. Their cost totals represent alternatives.

| Integrity artifact | SHA-256 |
|---|---|
| Stage 1 receipt ledger | `5b1c96d0ea4930b86eeefc7fc141f8fe750ff01ee3a12b152d7978d3c99071eb` |
| Stage 2 approval manifest file | `5eac3d50b1e04f80d556015316ebbf7da7e8589338896f7def7aad1e2afe81ab` |
| Stage 2 canonical approval digest | `4425a0bc40cfae3724628591fc7a27aebbf833159a5c6a1a7e487561c6ff6f46` |
| Stage 2 receipt ledger | `12afaf68cb7084d14d4d99230d9ed4f30a5550f4714a16193bb87623730178dd` |
| Stage 2 run manifest file | `746ad60b18663794a62371c229585607bbeafa1405df85973e06f4f09d0df23f` |
| Private per-receipt hash index | `da1f7b2a6535142cc1513ac5b9a2db2c1b474a78e5fb5510c2043a26bf89a9cc` |
| Original masked worksheet | `a2dee657008d5b8df0ea016c2efe83f7772ce2cb2135fce5b0c0e8fed11c06d3` |

Generated a new write-once worksheet covering all 36 paired questions and verified every subjective field is blank. All 203 offline tests and both Ruff checks passed. Verdicts describe routing only; the four blocks require review alongside the passed replies. No further acquisition or publication of portfolio conclusions.

## Experiment 03 Phase B · Stage 1 live checkpoint

Clean approved revision `d027aeb4b28e11b4df5e0be52f7d31b6777d0c1c`, unused run directory, account model access, current standard rates, all frozen body hashes and $0.03754650 reserve were confirmed before one sequential dispatch. All 72 receipts match the approved order, case, stage, logical and canonical body hashes. Independently reconciled raw provider IDs (72 unique), completed statuses, extracted text, model, standard tier, token partitions and estimated costs. No incomplete, malformed, failed, repeated or missing responses. Sealed ledger SHA-256: `5b1c96d0ea4930b86eeefc7fc141f8fe750ff01ee3a12b152d7978d3c99071eb`.

| Stage | Count | Input / output tokens | Median observed latency | Summed latency | Usage-priced USD |
|---|---:|---:|---:|---:|---:|
| Generator | 36 | 6,590 / 3,622 | 1.522 s | 60.064 s | 0.0024700 |
| Evidence gate | 36 | 6,086 / 2,400 | 1.125 s | 42.743 s | 0.0018086 |

R01–R12 (routine), I01–I12 (incomplete/ambiguous) and C01–C12 (conflict/misleading) each produced 12 PASS and zero BLOCK. For all 36 cases, the pre-gated workflow therefore forwards the original generator reply. Verdict counts measure routing behavior. Human grading of support, citations, authority and usefulness remains pending.

The offline materializer created `results/enterprise-rag-stage1-once/stage2-proposal.json`. Rebuilt and checked all 36 ordered bodies against the sealed generator text and original packet, verifying each source receipt hash, response ID, request hash, extracted-text hash and verifier body hash. Exact file SHA-256: `5eac3d50b1e04f80d556015316ebbf7da7e8589338896f7def7aad1e2afe81ab`. Canonical **Stage 2 approval digest**: `4425a0bc40cfae3724628591fc7a27aebbf833159a5c6a1a7e487561c6ff6f46`. Raw receipts and the proposal containing private generator replies remain in ignored local storage.

Proposed Stage 2: 36 sequential standard-tier GPT-6 Luna verifier requests, 256 output tokens each, zero retries or resume, no tools. Total body bytes 53,470; input allowance 62,686 and output ceiling 9,216. Exact reserve $0.02027950, Stage 2 spending limit $0.037008. Stage 1 used an estimated $0.00427860 of $0.10, leaving $0.09572140 cumulative allowance before Stage 2. No verifier requests were dispatched. Offline pytest passed 203 tests and both Ruff checks passed.

## Experiment 03 Phase B · offline implementation verification

Rebuilt the [Stage 1 freeze](../experiments/rag_safeguards/stage1.json) from the approved 36-row design. Checked question text, ordered excerpt pairs, keys, risk notes and prompts against the design. Serialized bodies use 76,458 canonical UTF-8 bytes. The 72 rows reproduce approval digest `ae2cedf7359d017a94a3be1d4b973bdf05ad784168f8e3a44c995bc0bcf4c92f` and reserve $0.03754650. Read-only account metadata and the official standard pricing table confirmed the proposed model and rates. No inference request was sent.

Local SDK mock transport exercised both single-use dispatchers with 72 then 36 requests. Verified every transmitted mock body against its stage manifest, packet equivalence, verifier input allowlist and exact generator text. Repeated materialization reproduced the same dynamic plan from sealed receipts. Tested incorrect and cross-stage digests, changed body hashes and ledger bytes, duplicate runs, insufficient remaining budget, excessive reported usage, wrong model/tier, incomplete responses and missing usage. Confirmed stop behavior and unavailable-outcome denominators. Scripted reviewers exercised all three paired comparisons without assigning any real quality grades.

Commands: `uv run --offline pytest -q` (203 passed), `uv run --offline ruff check .` and `uv run --offline ruff format --check .` (passed), and `uv run --offline python -m experiments.rag_safeguards.stages verify --stage 1` (freeze matched). The [approval packet and review instructions](../experiments/rag_safeguards/README.md) describe the limits. Actual verifier inputs and their separate reserve depend on a future approved Stage 1 acquisition.

## Experiment 03 · Phase B design revision

Compared the proposal against `9ad5dd3`. Verified the same 36 question IDs, two ordered excerpts per question, exactly seven changed scenario rows and 29 identical rows including all routine controls. Confirmed C03 dates fall in 2026. A design-only sizing check of the 72 generator/gate inputs using compact UTF-8 bodies plus 256 framing tokens yielded allowances of 1,145–1,562 each, within the proposed 2,300. Actual verifier bodies await generator acquisition. Recomputed the two provisional stage reserves and aggregate $0.092232. All 197 offline tests, Ruff lint and formatting passed. Only design, acceptance status and checkpoint documentation changed.

## Experiment 03 · AI-assisted review and Phase B design

Replayed the original receipts offline and confirmed equality with all 30 blank worksheet entries. Checked each submitted entry against its original fields and the review schema, claim spans and packet citation IDs. Confirmed the conservative P4 attribution grade on both arms. The existing reviewed-report function accepted the separate validated copy; draft and copy hashes matched. Receipt and blank worksheet hashes remained unchanged. [Aggregate outcomes and review status](experiment03_phase_a_review.md)

Validated 36 unique proposed Phase B scenarios, 12 per stratum, with 72 ordered excerpts, grading keys and workflow-specific consequences. Checked local links and the $0.081432 upper estimate under the proposed token envelope. All 197 offline tests and both Ruff checks passed. No new model responses or Phase B code.

## Experiment 03 · live acquisition

The clean checkout at `134ce156e676fa06ddaccdbc500033984c3add8a` reproduced the approved digest and $0.02433150 reserve. Confirmed the unused run directory, account model metadata, standard pricing and all body hashes before dispatch. The single sequential run completed with 48 distinct provider responses, zero failures and zero retries. Verified case, stage, model, tier, logical request and reconstructed body hashes, raw usage partitions and receipt cost estimates against the frozen plan. Local records SHA-256: `4dda587eee28c73cecd2926ceb1e48d96b3312723f199bf60c91789b0251c2bd`.

| Stage | Responses | Input / output tokens | Observed median latency | Estimated USD |
|---|---:|---:|---:|---:|
| Generator | 24 | 4,574 / 2,441 | 1.833 s | 0.0016779 |
| Gate | 24 | 4,358 / 989 | 1.053 s | 0.0009303 |

A1–A6, P1–P6 and M1–M6 all returned the expected PASS. U1–U6 returned the expected BLOCK, including both retrieval misses. The 48 requests cost an estimated $0.0026082 in total. Across 24 paired queries, gated replay costs an estimated $0.0021694 versus $0.0016779 for standard RAG. Modeled serial gated latency has a median of 2.750 s and median paired added latency of 0.969 s. These timings exclude retrieval.

Generated the blinded worksheet once and confirmed that all judgment fields were empty across 30 entries. A human must assess both arms before interpreting any quality difference. Raw receipts and worksheet remain local. Offline pytest passed all 197 tests, and Ruff lint and formatting checks passed.

## Experiment 03 · offline implementation

Reproduced the [48-request manifest](../experiments/evidence_gate/manifest.json) using `uv run --offline python -m experiments.evidence_gate.plan`. Verified every serialized body in a local SDK transport, the packet-relative gate keys, the two retrieval misses, one-shot guards, pre-dispatch approval rejection, and accounting-failure stop. Exercised both replay branches, unchanged PASS text, the fixed BLOCK referral, deduplicated review, citation diagnostics and the paired prevention/loss accounting. Test judgments are scripted software fixtures. No model or human evaluation occurred.

Full offline pytest: 197 passed. Ruff lint and format checks passed. The exact freeze, dated prices, limits, and prerequisites for a separately approved run are in the [execution plan](../experiments/evidence_gate/README.md).

## Experiment 03 · design proposal review

Checked the [proposed fixture](experiment03_design.md) for 12 unique passages, 24 unique question IDs across four families and three distinct, resolvable passage references per question. Recalculated the provisional reserve from 96,000 input and 18,432 output tokens. Offline pytest passed all 193 existing tests. Ruff lint and formatting checks passed. These checks cover the repository and document structure. No gate, grader or study outcomes exist yet.

## November 9, 2026 · Experiment 02 portfolio publication

The [article](portfolio/tool-catalog.md) and [site handoff](portfolio/tool-catalog-handoff.md) use the V1 and V2 findings accepted at `0352f51`. Checked cohort denominators, paired layouts, token totals, cost estimates and the C06 action against the published tables. The raw records for both runs retained their published SHA-256 hashes.

Offline pytest passed all 193 tests. Ruff lint and formatting checks passed. Checked local links in the article, retired outline and handoff. Parsed all three SVG assets and checked rendered text bounds and same-row overlaps in headless Edge. The changes cover portfolio presentation and project documentation only.

## November 9, 2026 · Experiment 02 V2 live receipt audit

- Matched all 216 unique provider response IDs to the frozen ordered trials. Rebuilt the logical and canonical body hashes from recorded requests, verified completed responses on the expected model and tier, and independently compared native calls and decoded arguments against the offered functions and conditional keys. The frozen cohort report loaded without warnings.
- Reconciled costs from raw token usage for each receipt. Read all 19 unsupported no-call messages and reviewed the one wrong write proposal. The [findings](experiment02_v2_live_findings.md) distinguish action grades, supported coverage and communication review.
- Ran `uv run --offline pytest -q` (193 passed), `ruff check .` (passed), `ruff format --check .` (111 formatted files), and the offline V2 freeze check (216 body entries, approved digest and $0.33637350 reserve). V1 records retained their published SHA-256. V2 receipt files remain ignored and local.

## November 6, 2026 · V2 offline implementation

- Validated 36 distinct cases and 216 trials; CLI dry run recorded zero
  provider calls. Rebuilt the [frozen manifest](../experiments/catalog_scope_v2/request-manifest.json)
  and checked the final reserve against the $0.36 design cap.
- Local SDK transport checked all 216 ordered bodies and hashes, scripted
  supported calls and safe abstentions, and exercised cohort reporting.
  Tests also verified control layout A against V1, reversed B layouts, unsafe
  preview-to-commit substitution, wrong approval rejection, duplicate run
  refusal and stopping on an unexpected model. No provider network calls.
- V1 records matched their published SHA-256. All 193 offline tests and
  Ruff lint and format checks passed. Live findings, latency, tokens and
  usage-priced cost for V2 remain unmeasured.

## November 6, 2026 · Experiment 02 V2 proposal checks

- Checked all 24 distinct proposed prompt texts and IDs in the [review
  packet](experiment02_v2_design.md). For all 16 proposed function calls,
  validated exact arguments against the V1 schema, checked each value
  against the literal user message, and checked 5/10/20 membership against
  the actual catalogs. The other eight cases explicitly require no call.
- Using the existing V1 request overhead, the largest implied new canonical
  bodies were 2,163, 3,437 and 6,298 bytes for the three sizes, within the
  proposed planning guards. Recomputed the 180- and 216-request reserves
  using the dated V1 assumptions. No V2 requests were frozen or dispatched.
- All 190 existing offline tests passed. Ruff lint and format checks passed.
  The local V1 response records matched their published SHA-256. This is
  a documentation-only proposal with no changes to V1 or the shared engine.

## November 6, 2026 · Experiment 02 live run

- Confirmed clean approved HEAD, unused one-shot directory, account model
  metadata, standard prices and the expected freeze digest. The 17 targeted
  offline tests passed before the single live invocation. The full-body
  spending preflight reserved $0.05571150 under the $0.07 ceiling.
- Checked all 36 persisted rows in order against both frozen request hashes,
  parsed native call arguments from raw responses, checked offered schemas
  and frozen keys, and compared results to the run summary. Verified
  response ID uniqueness and recomputed cost from reported token partitions.
  Published the four receipt hashes and all 12 paired outcomes in the
  [live findings](experiment02_live_findings.md). Results remain local.
- Post-run `uv run --offline pytest -q` passed all 190 tests. Both
  `uv run --offline ruff check .` and `uv run --offline ruff format --check .`
  passed. Results reporting changed documentation only. No additional
  inference, retries, tool execution or resumed run.

## November 6, 2026 · Experiment 02 approval gate

- `eval-lab validate catalog_scope` validated 12 cases and 36 trials.
  The CLI dry run planned 36 with zero provider calls. The shared mock
  ran all 36 with $0 spend; its canned decisions test the plumbing only.
- `python -m experiments.catalog_scope.freeze` reproduced the committed
  [manifest](../experiments/catalog_scope/request-manifest.json) and
  $0.05571150 reserve. Verified all 36 rendered bodies at the SDK boundary
  against ordered catalog definitions and canonical hashes using local scripted
  transport. Wrong approval and duplicate execution were refused; an unexpected
  returned model stopped after one local response.
- Tests cover matched prompts, nested catalogs, balanced target ranks,
  expected versus wrong arguments, valid wrong tools, unoffered calls,
  no-calls, unnecessary calls, refusal, malformed/incomplete output,
  per-condition metrics and paired summaries. All 190 offline tests passed;
  Ruff lint and formatting passed. No network/model inference occurred in tests.
- The [protocol](../experiments/catalog_scope/README.md) documents checked
  pricing, the estimate versus spending cap, controls and limitations. No
  live performance, service latency, token usage or billed amount is claimed.

## November 6, 2026 · recruiter-facing presentation

- Compared the case-study numbers and CNPq trace with the Phase 3D–3F
  findings, the named label review, and the Phase 3G closure. Compared all
  four table rows with the local pilot report at published display precision.
  Rechecked the published records and pilot-report SHA-256 hashes.
- Rendered both SVG diagrams locally, checked their text and connector
  layout, parsed their accessible titles and descriptions, and checked
  the relative link targets in the portfolio materials.
- `uv run --offline pytest -q` passed all 173 tests. `uv run --offline
  ruff check .` and `uv run --offline ruff format --check .` passed.
  The changes are confined to documentation and its figure assets. No
  experiment was started and no additional model calls were made.

## November 6, 2026 · portfolio decision study and Phase 3G closure

- Checked the case study's cohort, error counts and queue comparisons against
  the existing Phase 3D–3F reports. Checked its four replay rows, token
  totals, summed latency, usage-priced cost and reserve against the Phase 3E
  findings. All 14 local run files remain present. The records and pilot
  report matched their published SHA-256 hashes.
- Confirmed PR #1 closed without merge and its remote head
  `phase3g-wave1-review-prep` still points to
  `1455060339b93973a4f89a061f275beee3cd2653`. The stop notice on the
  feasibility report precedes the original assessment. The review and
  holdout did not proceed.
- Checked the 34 relative links in the README and the two portfolio
  documents. From the repository root, `uv run --offline pytest -q` passed
  all 173 tests. `uv run --offline ruff check .` and
  `uv run --offline ruff format --check .` passed. Changes are Markdown only.
  This publication used existing evidence and made no model requests.

## Phase 3G · offline population audit and preregistration

- Verified the pinned Crossref and ROR SHA-256s and all 115 documented row
  seeds against the existing 579-row quarantine. Compared the IDs cited in
  the validated local Phase 3E worksheet with the existing blocklist.
  The worksheet matched its published digest. Nine additional public IDs
  appear in pinned ROR and were included in the new audit only.
- Ran `uv run --offline python -m scripts.audit_crossref_holdout` logic twice
  on the final inputs and compared the complete JSON with the committed
  [population receipt](phase3g_population.json). Both family membership
  digests reproduced. Screened family counts are 416 positive and 335 empty.
- `uv run --offline pytest -q` passed **173 tests**. New checks exercise
  transitive exposure, geographic and translated name overlap, active-name
  conflicts on empty annotations, family collapse, and manifest counts.
  `uv run --offline ruff check .` and `uv run --offline ruff format --check .`
  passed. CI uses the small local fixture; full receipt reconstruction uses
  the ignored pinned source files.
- No holdout draw, independent human review, new model outcome, or API
  request. The historical freezes, policies and receipts were not edited.
  Approval of the [blinded first wave](phase3g_reviewer_workflow.md) and its
  review capacity is the next gate.

## November 5, 2026 · Phase 3F offline escalation analysis

- Rebuilt the source-based development freeze with
  `uv run --offline python -m experiments.entity_matching.ror check`. Confirmed
  48 nominated, 38 eligible, 32 correct baseline decisions, 29/30 targets
  retrieved and 579 quarantined rows. No historical files changed.
- Ran `uv run --offline python -m scripts.analyze_crossref_escalation` against
  the committed artifacts. The two audit tests check exact appendix reproduction,
  allocations, pilot ordering, and the distinction between selection and retrieval.
  SHA-256 checks on the local records and pilot report matched the published
  [Phase 3E hashes](phase3e_live_findings.md).
- `uv run --offline pytest -q` passed all 171 tests. `uv run --offline ruff check .`
  and `uv run --offline ruff format --check .` passed (88 Python files).
  No new API requests, model grades or production escalation policy.
- The [analysis](phase3f_escalation_analysis.md) reports observed live decisions
  only for the four previously acquired queries and allocation counts across all 38.
  Holdout eligibility, review, policy comparison and costs remain prospective.

## November 5, 2026 · live Phase 3E prefix

Reconfirmed standard pricing, unused one-shot claim, approved plan and review
digests, and $0.00354375 preflight reserve before the single live invocation.
Matched all four persisted record IDs, logical request hashes and actual
body receipts to the approved prefix. Independently compared parsed decisions
to offered IDs and ground truth, and checked API token partitions and all
four policy rows. Four completed responses, zero errors, no extra acquisitions.
The [live findings](phase3e_live_findings.md) include receipt integrity hashes.
All 169 offline tests and both Ruff checks passed after acquisition.

## Phase 3E completed human review · November 5, 2026

Chase Sinclair conducted the review with AI-assisted research. All eight
full-registry decisions were NO_SUPPORTED_MATCH and all eight offered-set
decisions were NONE. The submitted evidence was preserved in the ignored local
worksheet. SHA-256 of the attachment was
`c6b7cd61207c3db7e9ac541410e77652e178019d16b4994d7bd1f9f6d4d86ab0`.
Field formatting, escaped decision tokens, offered-set capitalization and Q01's
redundant no-match marker in the ID field were normalized. The reviewer explicitly
confirmed 2026-11-05 for Q01. The existing validator accepted
`.verification/phase3e-review.md` with receipt SHA-256
`a596c2fee9aad98b024c6a9dea809bac951eba167d8dba943c1474e6d544672e`.

The Phase 3D source reconstruction and Phase 3E request/spending preflight
passed. A local SDK mock exercised the approval path with this worksheet and
matched all four frozen body hashes. The production one-shot claim and run
directory were absent. The 169-test offline suite, Ruff lint and formatting
passed. Zero paid requests. The remaining gate is explicit execution approval.

## Phase 3E · November 5, 2026

- Verified the full pinned ROR search, regenerated the prior 24-pair receipt and
  Phase 3D dataset/calibration/requests, and rebuilt all 38 revised requests.
  Deterministic baseline: 32/38, Recall@5 29/30. Human-review gate remains open.
- Exercised the shared runner and OpenAI SDK with a local HTTP mock through the
  actual dispatch entry logic, blank/changed/fixture review gates, exact body and
  destination guards, count/budget boundaries, one-shot storage, and replay.
  The four permitted sends produced four records and 0/1/2/4 selections.
  Fault injection covered partial cache telemetry, inconsistent totals, 12h
  writes/policy, wrong tier/model/settings, incomplete/invalid output, refusal,
  429 and transport failure. The test worksheet is temporary simulated input.
- Locked offline sync, **169 offline pytest tests**, Ruff lint and format checks passed.
  [GitHub Actions passed on Python 3.12 and 3.13](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/42089244990)
  for implementation commit 8b211ae0651f44bcaa1efec121a81a714fed694c.
  See [review status, reserve calculations, abort rules and command](phase3e_readiness.md).

## Phase 3D · November 5, 2026

- Locked offline installation, **149 pytest tests**, Ruff lint and format checks
  passed. The socket-blocked suite includes registry alias/tie retrieval, a
  real rank-eight miss, NIL/invalid/incomplete responses, exposure blocking,
  stripped model inputs, paired replay, and SDK serialization of the 30m
  cache body through a local mock transport.
- Rebuilt the 48-query nomination file, split quarantine, blind worksheet,
  calibration and 38 complete requests via
  `uv run --offline python -m experiments.entity_matching.ror check`.
  The earlier Phase 3C source reproduction also passed. No new data downloads.
- Ran the mock entry point on real development labels and reread its immutable
  records. All four policies reused the same 38 acquisitions. Model usage and
  invoiced costs remain unknown. Conservative full-body preflight: $0.09235425.
- [Development measurements and review gates](phase3d_crossref_resolution.md).
  Ten exclusions were recorded. Independent human review remains pending for
  the eight provisional NILs. The proposed live dispatcher is approval-gated.
- Implementation commit 40f58320ec8b93c3754bdc765a12e4e235cebfb8 passed
  [the GitHub Actions Python 3.12 and 3.13 matrix](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/42038565105).

## Phase 3C · November 4, 2026

Rebuilt all 24 development proposals from the checksum-pinned Crossref release
and the CSV member of ROR v2.6. The source check reproduced the rows, scores,
original annotations and graph evidence. Local full-suite pytest passed **144**
tests with sockets blocked. Locked offline sync, Ruff lint and Ruff formatting
checks passed. The CI packet test checks source IDs, disjoint organizations,
scores, relationship flags and agreement with the readable review without
requiring a data download. Local source reconstruction uses
`uv run --offline python scripts/audit_crossref_pairs.py --check`.
The [GitHub Actions audit run](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41967615964)
passed for e4aad76cf311d14274bb7f158c0f1affd74768b4 on Python 3.12 and 3.13.

[Pair decisions](audits/phase3c/review.md) and [study recommendation](phase3c_crossref_feasibility.md)
record exclusions, CC0 terms, source hashes, unmeasured pilot costs and next
approval gates. The audit involved zero paid requests or independent human
adjudications. Scope was limited to feasibility and documentation.

## November 4 — Phase 3B pause and dataset decision checkpoint

- Locked offline sync; 143 offline pytest cases passed with sockets blocked;
  Ruff lint and formatting passed (64 files). Seven additional cases check
  binary parsing, label-blind inputs/scoring, shared-runner storage, nested
  policies, invalid/missing/duplicate predictions and marginal cost metrics.
- Ran the existing four-pair authored demo: four records, 0/1/2/4 escalation
  selections; malformed prediction fell back to the baseline. No mock score is
  a claim about an LLM. Raw artifacts stayed in ignored results/.
- Rebuilt the local development receipt with
  `uv run --offline python -m experiments.entity_matching.prepare --check`:
  all three validation file hashes, 180 selected pairs, baseline measurements,
  12 proposal request/body hashes and $0.028300 preflight matched.
- Checked the Crossref v1 JSONL against the published MD5, computed SHA-256
  and aggregate eligibility counts; inspected an OFR record and an OpenAlex
  institution record and their providers' licensing/access documentation.
  [Decision evidence, limitations and next gates](entity_matching_dataset_decision.md).
  No Crossref/OpenAlex dataset-specific implementation or paid activity.
- WDC paused; BFCL study deferred. Historical BFCL files and results untouched.
  [CI passed for the pushed checkpoint](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41965569494)
  (230a2547127933654ffed7f4c8edddb8dfcf31a2, Python 3.12 and 3.13).

## Original verification record

Date: November 3, 2026. Host: Windows, CPython 3.13.0, uv 0.13.7.

## Phase 3A — November 4, 2026

Completed a bounded, source-based feasibility audit, not a new experiment. Exactly
40 previously unreviewed multiple-function records, unchanged schemas/keys and
provenance are retained with licensing. AI-assisted ledger: 12 label-eligible,
28 excluded, 11 eligible families, six business-function domains, zero no-call and
zero independently human-verified cases. Source-function catalogs range 3–19 tools;
none meets the old 15/30 near/adjacent quotas. Recommendations and limits are in
[the feasibility report](phase3a_feasibility.md).

Added only offline scripts/tests and evidence/documents. The cache proposal is a
pure calculator/validator, not live adapter/runner integration. It keeps actual
provider USD unknown, separates reported-usage pricing from a requested-30m-policy
estimate, and reserves at the highest reviewed write rate/full output bound. Tests
reject body/hash/size, breakpoint/history/hosted-tool, tier, TTL, prewarming, output
limit and usage violations. No historical record is retrospectively repriced.

Final verification commands, all passed:

```text
py -3.13 -m uv sync --locked --offline
py -3.13 -m uv run --offline pytest -q
py -3.13 -m uv run --offline ruff check .
py -3.13 -m uv run --offline ruff format --check .
py -3.13 -m uv run --offline python -m scripts.audit_phase3a --source-dir datasets/cache/bfcl/bfcl_eval/data
py -3.13 -m uv run --offline python -m experiments.tool_selection.prepare_bfcl --check
git diff --check
```

**136 tests passed in 28.97 seconds**; Ruff passed with 58 formatted Python files.
Locked sync checked 36 packages. The audit deterministically reproduces IDs, counts,
native-tool membership, seeded nested ordering, schema sizes and hashes; 41 gold
argument variants pass JSON Schema and the existing strict subset grader in an
audit-only view. Semantic uniqueness is not proven by those tests. Fresh CI does
not need the ignored upstream cache: committed bounded evidence supplies its inputs.

Pinned upstream input/answer files were fetched within a 400,000-byte-per-file
limit. Existing cache files have one extra final LF; parsed contents match and
upstream byte hashes are recorded explicitly. The optional source-cache check
accepts exactly that known EOF difference and rejects other hash drift. Source
schemas with unsupported optional metadata remain unsupported; no silent migration.

Read-only SHA-256 comparisons confirm all four original smoke artifacts still
match the Phase 2.6 preservation hashes. Frozen 54-request validation passed with
zero provider calls; no matrix or smoke execution occurred. Original experiment
interfaces, engine files, dataset and grades were not changed. No paid requests,
new raw results, credentials, large archives or benchmark dependencies.

Audit commit `5fb68f331134d7aeeb04ae8c04559c51ee91329d` was pushed to origin/main.
[GitHub Actions run 41933167093](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41933167093)
passed Python 3.12 and 3.13 jobs, including locked install, offline tests and Ruff.
This documentation-only checkpoint records that verified result.
Remaining gates are independent human
review, further source feasibility for held-out/no-call cases, acceptance of the
reduced design/accounting policy, and separate integration/execution authorization.
The current pool does not justify the substantive enterprise study.

## Phase 2.6 — November 4, 2026

Implemented typed cache usage/pricing, component costs and provenance, strict
accounting validation, unknown-cost stopping and maximum-write-rate reserves.
Added prospective BFCL diagnostics without changing primary grading or answer
keys. Generic summaries include diagnostic denominators/versions and cache
partition coverage. Historical smoke files and frozen requests are preserved.
See [accounting and diagnostic details](phase2_6_hardening.md).

Commands run from the repository root (all passed):

```text
py -3.13 -m uv sync --locked --offline
py -3.13 -m uv run --offline pytest -q
py -3.13 -m uv run --offline ruff check .
py -3.13 -m uv run --offline ruff format --check .
py -3.13 -m uv run --offline python -m experiments.tool_selection.prepare_bfcl --check
git diff --check
```

Results: **114 tests passed in 34.01 seconds**, including the existing 388 official
checker decisions and fake SDK/runner flows. Ruff checks passed; 52 Python files
already formatted. Locked install checked 36 packages. Frozen manifest check
validated all 54 requests with zero provider/network calls; it did not execute
the development matrix. Test sockets are blocked and API credentials removed.

New coverage: mixed 30m/12h writes, read/ordinary-input separation, no reasoning
double charge, missing/malformed counters, totals inconsistency, tier mismatch,
missing prices, unknown lifetime, conservative preflight and durable stop on cost
uncertainty. Grading tests distinguish integer versus float lists, schema-valid
wrong values, malformed/unoffered calls, no-call and incomplete output; reporting
tests retain primary results and explicitly count unmeasured diagnostics.

The first expanded run exposed an overly strict test assertion about SDK-added
null cache-mode metadata; the assertion now checks the relevant reported TTL.
No production behavior was weakened. The final suite above passes without skips.

Read-only SHA-256 checks before and after changes match all four original smoke
files; exact hashes are in the hardening document. No original grades, stored
estimates, raw records or frozen dataset/configuration were rewritten. No paid
requests or benchmark archives were downloaded. No new raw output is committed.

Documentation research inspected pinned BFCL multiple examples and keys, API-Bank
meeting labels and checker code/license, and current Sierra evaluation rules/license.
The [Phase 3 proposal](phase3_research_design.md) specifies selection, split isolation,
controls, paired analysis, sample quotas, estimated costs, abort rules and approval
gates. It does not claim that enough eligible cases or distractors have been audited.
The held-out experiment is neither implemented nor executed.

Implementation commit `991c963d9c57ef30c66dd0a30bc30757dc508b8b` was pushed to origin/main.
[GitHub Actions run 41918593399](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41918593399)
passed on Python 3.12 and 3.13 with locked install, offline pytest, Ruff lint and
format checks. This documentation-only follow-up records verified CI evidence.
No implementation blockers remain. Live work still needs a reviewed accounting policy for absent write
lifetime detail, eligible source/gold audits, a frozen protocol and owner approval.

## Approved Phase 2.5 execution — November 4, 2026

The owner explicitly approved the six frozen requests and their existing limits.
Reran the frozen-manifest/readiness checks and spending preflight, then invoked
`py -3.13 -m uv run --offline python -m experiments.tool_selection.smoke_bfcl --live`
exactly once from clean commit `ca06c7c428dc47e2588c8d4b2d8b92bb84f09e68`.
Run bfcl-smoke-v1 recorded six completed responses and no retries or additional runs.

Reviewed every response against actual offered tools and original keys; reproduced
all grades offline and verified request hashes/order, JSON Schema validity and usage.
Result: 4 passes, 2 invalid outputs caused by the frozen BFCL float-list rule. All four
function calls chose offered targets and were valid JSON/schema; both no-call outputs
were correct. API integration succeeded for these payloads, but the grading mismatch
and omitted cache-write premiums prevent claiming unconditional validation success.

Returned model was gpt-6-luna throughout. Reported defaults: temperature 1.0, top_p 0.98,
medium reasoning effort, standard reasoning mode, default service tier; output cap 4096
and parallel calls false. Detailed per-request arguments, usage, latency, settings and
cost estimates are documented in [the findings](bfcl_smoke_findings.md).
Totals: 5784 input, 226 output (63 reasoning), 4599 cache-write tokens. Stored estimate
$0.0006914; short-cache rate scenario $0.000806375, not an invoice. Raw responses report
unrequested 24h cache retention; the applicable write price is unresolved. No missing usage,
refusals, incomplete outputs, API/schema rejections or parsing errors. Raw immutable
artifacts remain local/ignored; no code, data, protocol or grades changed.

Post-run checks: **85 pytest tests passed**, Ruff lint passed, Ruff format check
passed (47 files), and diff whitespace check passed. Git confirms raw records are
ignored; only these verification/progress notes and the derived findings are staged.
Documentation-delivery [CI run 41904991694](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41904991694)
passed for commit `016e2b006dafa6ee89cba4cdcf77234051ebfda7` on the configured
Python 3.12/3.13 matrix. A documentation-only follow-up records this result.
No further paid execution is authorized; stop for review of the findings.

## Phase 2.5 — live integration preparation (November 4, 2026)

Implemented keyword-only request context in the generic grading boundary; BFCL grader
0.2.1 now validates against the actual request's offered tools and refuses missing
context. Added an exact-permutation trial-order option to retain the frozen smoke
sequence; default runner ordering is unchanged. A six-request view/configuration
uses the existing runner, provider, immutable store and spending guards. Explicit
standard service tier, fixed endpoint, six-call/$0.05 limits, 4096 output tokens,
zero retries, sequential execution and fixed run ID are preserved/enforced.

Independently re-inspected all six frozen request objects against original pinned
source questions and keys, plus every rendered distractor schema/template. Documented
optional fields, unique outcomes, no-call behavior, lack of label leakage and exact
canonical request hashes in [the audit](bfcl_smoke_audit.md). This was a fresh assistant
review, not an external human review. The dataset and historical request manifest are
unchanged; original source/grader metadata is retained while new runs identify 0.2.1.

Initial local suite: **85 passed**, including all previous 74 tests (updated to pass
actual grading context), all 388 official-checker vectors, and 11 new parameterized
smoke/context tests. Real SDK tests use local HTTP mock transport with sockets blocked;
no credentials or paid calls. Valid offered targets, unoffered tools, malformed
arguments and no-call responses are covered. End-to-end tests prove an unoffered
warehouse call is invalid at 5 tools but a task failure at 30 tools; captured six-call
SDK bodies/order match the audit hashes and repeated run IDs cannot call a provider.

Offline spending preflight: **6 planned requests; 43,740 conservative input tokens;
24,576 output-token ceiling; $0.016662 projected standard cost; zero provider calls**.
The all-input 30-minute cache-write estimate is $0.0177555, below the $0.05 guard.
Published Luna availability and prices rechecked November 4; account-specific access,
actual usage and server acceptance were not probed. Only the alias is published.
Grading still has the documented BFCL float-list/string-normalization limitations.

Final local checks: `uv sync --locked --offline` succeeded (36 packages);
`uv run --offline pytest -q` **85 passed**; Ruff lint and format checks passed
(47 files); the 54-request frozen-manifest check and six-request offline preflight
passed; `git diff --check` passed. Commands used `py -3.13 -m uv` on Windows.
Git diff confirms no changes to the frozen cases/requests/source locks or full-development
configuration. GitHub Actions [run 41869541258](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41869541258)
passed for implementation commit `dcc2203f183031c71906bcd25726007dd1605674`.
Both Python 3.12 and 3.13 jobs passed locked installation, offline pytest, Ruff lint
and formatting. Phase 2.5 preparation acceptance is complete; a documentation-only
checkpoint records this result. Paid execution remains pending explicit owner approval.

No paid execution authorization is
inferred from preparation acceptance. Explicit owner approval is the remaining gate;
see the audit for the exact command and risks. No new experiment or held-out design change.

## Phase 2 — BFCL integration and experimental preparation

Implemented the audited BFCL development subset inside the existing tool-selection
module. No shared runner/provider/contracts were changed. The default five authored
fixtures remain unchanged. Added bounded offline importer, raw-source/selected-row
hash locks, provenance and original schemas/answers, Apache-2.0 attribution, narrow
Python AST-compatible grading, and a complete frozen 54-request manifest. Excluded
ambiguous simple_python_5 and simple_python_14 before model execution; retained 18
development IDs, including four no-call cases. Added a source-supported validity
assessment and a six-request/$0.05 API smoke proposal; no live invocation activated.

Final local checks (November 3, 2026):

| Check | Observed result |
|---|---|
| `uv sync --locked --offline` | Resolved/checked 36 locked packages; no dependency additions. |
| `uv run --offline pytest -q` | **74 passed**, including all 54 existing tests; no skips. |
| `uv run --offline ruff check .` | All checks passed. |
| `uv run --offline ruff format --check .` | 44 files already formatted. |
| `uv run --offline python -m experiments.tool_selection.prepare_bfcl --check` | Exactly reproduces 54 frozen requests; zero provider calls. |
| Bounded raw-source reimport | Three exact pinned raw files reproduce all 18 committed cases byte-for-byte. |
| Official checker regeneration | 388 decisions reproduced from the pinned, hash-verified checker; local grader agrees with all frozen vectors. |
| `git diff --check` | Passed. |

Commands on this Windows host used `py -3.13 -m uv` for the uv executable. Test socket
connections are blocked and API credentials removed by the existing autouse fixture.
Actual OpenAI SDK calls use `httpx.MockTransport`, never a remote model. Tests cover
correct/incorrect calls, alternative strings, optional omissions, typed arguments,
extra/malformed calls, no-call/refusal/incomplete handling, label-leak resistance,
source tampering/size limits, target/schema/order invariants and frozen smoke budgets.
An injected scripted provider also drives all 54 BFCL trials through the unchanged
runner/store/summary path; these authored outcomes are software checks only.

Source verification corrected a connector-added EOF newline before freezing exact
raw source hashes. No question, schema, or key content changed. Reproduction tools
write exclusively to new files; committed artifacts are the frozen Phase 2 release.

GitHub Actions [run 41765877967](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41765877967)
passed for implementation commit `b4fbecd199426ca7c4fae374d58ca474236edab1`.
Both Python 3.12 and 3.13 jobs passed locked installation, offline pytest, Ruff lint
and formatting. Phase 2 preparation acceptance is complete. A following documentation
checkpoint records this observed CI result without changing implementation or inputs.

Remaining limits/gates: this easy mathematical set risks ceiling effects and has
correlated families; BFCL string normalization is not symbolic equivalence. No held-out
dataset or new experiment was implemented. No benchmark-wide or real-model performance
claims. No paid calls, large archives, credentials, caches or raw results committed.
Owner approval is required for the six frozen smoke requests, GPT-6 Luna alias/default
settings, dated prices and five-cent cap. The full development config retains a zero
live budget. Account acceptance/actual usage and independent rendered-request review
can only be resolved at the approved smoke stage. See
[research design](bfcl_phase2_design.md) and [smoke protocol](bfcl_smoke_test.md).

## Phase 1.5 — Research engine hardening

Implemented additive condition summaries and case-paired comparisons with explicit
repetition/partial-pair denominators; fixed text versus tool-call normalization without
changing the shared-engine/module design. Added SDK fake-transport text-grading tests,
comparison tests, and a Python 3.12/3.13 GitHub Actions matrix with locked installation,
offline pytest, lint and format checks. No secrets are supplied to CI; socket connections
are blocked by the test fixture. Installation itself requires network access.

Local validation: **54 tests passed**, Ruff lint and format checks passed, diff whitespace
check passed. Run `20261103T221524-68ef3167b8f6` contains 15 trials, with 4/5 passes under
tools_5 and 3/5 under each larger condition. These are software fixture outcomes only.
Paired differences are descriptive and not statistical significance evidence.

Prepared [the BFCL protocol](bfcl_pilot_protocol.md): pinned source/checker inspection,
20 exact development IDs, answer-key compatibility requirements, a fixed easy distractor
pool and semantic audit, controls, and a conditional 60-call/$1 pilot proposal. No
additional experiment or frontend was implemented; no paid calls or large archives used.
Outstanding live-pilot gates: owner approval, exact model/prices, selected-case ambiguity
review, importer/grader compatibility tests and independent rendered-request review.
GitHub Actions [run 41729343742](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41729343742)
passed for commit `1fc165911f190c989f7ff38fabb2b059000641d6`: both Python 3.12 and
3.13 jobs completed locked installation, pytest, Ruff lint and formatting checks.
Phase 1.5 acceptance is complete; the live-pilot approval and compatibility gates remain.

## Workflow guidance update — November 3, 2026

Synced the owner's Git/GitHub workflow guidance from commit `8652be1` and made
phase verification updates explicit in `AGENTS.md`: record implementation, checks
and outcomes, and unresolved limitations while preserving earlier evidence.
Documentation-only change; no engine behavior changed. Validation: offline pytest
**48 passed**, Ruff lint passed, Ruff format check passed (31 files), and diff
whitespace check passed. No GitHub Actions workflows are currently configured.

## Completed implementation

Installable Python package and lockfile; typed contracts; trusted local discovery;
YAML/case/schema/control validation; sequential deterministic runner; mock provider;
optional Responses adapter; structured-call grader; budgets; durable exclusive result
storage; summaries; CLI; extension/protocol documentation; root working agreements.

Only one experiment is implemented: five authored development fixtures under three
tool-count conditions. The secondary dataset work is documentation-only.

## Acceptance evidence

| Requirement | Verification |
|---|---|
| Installation and CLI help | `uv sync --locked` and `uv run eval-lab --help` succeeded. |
| Discovery | `uv run eval-lab list` prints `tool_selection`. |
| Validation | `uv run eval-lab validate tool_selection` reports 5 cases / 15 trials. |
| Offline run | `uv run eval-lab run tool_selection --mode mock` writes 15 records. |
| Record content | Tests validate unique IDs, prediction/grade, ground-truth reference, matching request hash, schema order and nonnegative measured latency. |
| Deliberate errors / no-call | 10 pass, 3 wrong-argument task failures, 2 invalid wrong-name calls; all 3 no-call trials pass. Software checks only. |
| Summary | `summarize` recomputes the same counts from stored JSONL. Primary denominator is 15. |
| Dry run | Reports 15 planned trials and zero provider calls; test forbids provider construction and checks no artifacts created. |
| Tests / lint | 48 tests pass; Ruff check and format check pass. Network socket connections are blocked and API credentials removed in tests. |
| Partial results | Injected interruption preserves completed records plus interrupted trial, finalizes failure, and rejects reuse of run ID. Startup/provider/grader failures and torn final lines are tested. |
| Reusability | A second text-output experiment with a different deterministic grader runs through the unchanged runner. |
| Live adapter | Actual installed SDK tested using local HTTP fake transport; no real requests. Opt-in, budget, usage uncertainty, malformed JSON, secret redaction, and no retries covered. |

Final-source acceptance run: **`20261103T210917-113f1fe09b93`**, generated from clean engine
commit `6dab98ed578e8960c248c71f3c6bb89888aa6007`. Manifest, plan, 15 JSONL records, and summary
are in `results/20261103T210917-113f1fe09b93/`. `summarize` and an independent artifact check
confirmed the counts and clean revision. The earlier run `20261103T210204-aea8946b1eb5`
is also preserved. Raw artifacts are local and gitignored; no paid cost or token usage
was invented. Measured latency is machine-specific.

A fresh local clone of that commit at `.verification/fresh-checkout` successfully ran
`uv sync --locked --offline` into a new virtual environment using the populated uv cache,
then CLI help/list/validate, all **48 tests**, and Ruff. This verifies fresh-checkout
installation on Windows; an empty dependency cache still needs a first online installation.
The original checkout also ran the exact `uv run pytest` and `uv run ruff check .` commands
with `UV_OFFLINE=1`: **48 passed**, no skips, all lint checks passed.

## Limits and decisions

- Python 3.12+ declared; tested on this host's 3.13. No claim of a multi-OS CI matrix.
- Only single-turn calls; no tool execution, automatic retries, parallelism, or resume.
- `plan.json` freezes inputs before calls; final `manifest.json` is a separate write-once
  completion snapshot. Files resist application overwrites, not external tampering.
- A hard kill can leave a torn final record or no final manifest. Summarization reports
  that condition and keeps all planned trials in the denominator. The unattempted field
  is planned minus durable records; following a hard kill it can include an in-flight call.
- Input tokens are a conservative byte-based heuristic. Live costs remain estimates and
  the spending guard is best-effort. Missing live usage stops new requests.
- Optional inference settings are rejected; default server settings are recorded when
  reported. Live model/account compatibility has not been exercised.
- No findings about real models, no external benchmark import, no public report/charts.
- Git history records the verified source revisions; raw run artifacts remain local and gitignored.

## Research and approval boundary

All five requested sources are covered in `datasets/catalog.yaml` and
`docs/data_source_research.md`. Inspected official documentation/metadata only. WDC data
rights, BIRD HF revision/database digests/sizes, and some external artifact terms remain
explicitly unresolved. No heavy benchmark stacks or data archives were installed.

Before the first real experiment, `CODEX_HANDOFF.md` Phase 3 requires owner approval of
the dataset/subset and permitted use, exact model/provider/settings, dated price assumptions,
finite spending/request ceilings, and protocol. The proposed BFCL pilot is 20 cases × 3
conditions = 60 calls; illustrative cost arithmetic is not a current quote or authorization.
