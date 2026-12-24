# Progress — December 24, 2026

## Experiment 10 · evaluation pairs written, outside check waiting for approval

**Status:** the 24 evaluation pairs are written and pinned, and the outside check is frozen. No request has been sent under it and none is authorized. [Design](experiment10_unclear_questions_design.md) · [Protocol](../experiments/unclear_questions/protocol.md) · [Pilot results](experiment10_pilot_results.md)

**What changed.** The owner approved the four changes from the pilot: clear questions with one meaning, readings at least 5% apart, no obvious meanings, and stored names in the prompts. "No obvious meaning" is judged by the outside model and the owner, not by the tested models. The design says why.

**Frozen outside check.** `gemini-4-neon` reads each of the 48 questions once. Proposed cap $6.00, about $2.80 expected.
- Proposal digest `0128b2e7bb366645c2a5025c45016bbee959a47d0116787fcbc75502e5ca5c90`
- Manifest file `33ab333f53e0b2ed0c324a0390f9f60572e8c37c3db21607e2e6100de34c69f4`
- Bodies `37070eb9ad03e67c3a863b70320bdc8a9a099afce4597e52513f5810203f9735`

**Files.** `pairs.yaml`, `keys.py`, `keys.json`, `prompts.py`, `outside.py`, `proposal.py`, `analysis.py`, `protocol.md` and `proposals/outside-r1/` in `experiments/unclear_questions/`, `scripts/acquire_unclear_questions.py`, and `tests/test_unclear_questions.py`.

**Known risk.** Google's overview page no longer mentions the API revision header that Experiment 08 used. If it is rejected, the run stops at the first request.

**Next steps.**
1. The owner reads the pairs (`python -m experiments.unclear_questions show`) and approves the digest, the pushed revision and the cap.
2. Send the check once, replay it, and list every disagreement for the owner's ruling. Any reworded question is checked again.
3. Freeze the evaluation (1,152 requests, about $1.60 expected, proposed cap $6.00), get approval, send once and score.
4. Write up study 04 for the portfolio's Lab page.

## Experiment 10 · pilot passed its gate

**Status:** pilot sent once on December 24, 2026 from `5bd6f8e` and retired. [Pilot results](experiment10_pilot_results.md)

**Question.** When a question leaves out something that changes the answer, does AI ask or guess? Does one sentence telling it to ask fix that? This would be study 04 on the portfolio's Lab page.

**Pilot.** 121 requests, $0.170281625 of a $2.00 cap, no errors. Proposal `7f7fed9da9c3493601ec41ef589ddc2b21e0ffd565608028fdf1cd46df318164`, ledger `9c8a20549d86748488b7a3a1a85d93ab57f396f868e1c3a5941443e6d17746f7`.
- Plain prompt: 9 guesses on 24 unclear questions, against a bar of 5. No needless questions on 24 clear ones.
- Told to ask: 0 guesses, and 11 needless questions on 24 clear ones.
- Weak spots: five guesses chose effective cost, which is close to billed cost here. P6 had an obvious default. Several clear questions left a fair point open. The sandbox rejected `ILIKE` twice.

## Experiment 09 · closed as a pilot-only result

**Status:** closed by the owner's choice after two pilots. The evaluation and gold check were not run. [Result](experiment09_pilot_results.md)

The next-step lists in the Experiment 09 sections below are superseded.

## Experiment 09 · pilot without instructions sent and scored

**Status:** the owner approved `development-r2` at `696a6a3` with a $1.00 cap. All 204 requests completed with no failures, skips, exhaustions or guard stops. $0.141034965 was accounted. Waiting for the owner to choose between stopping and the evaluation. [Results](../experiments/decision_disputes/protocol.md#results-of-this-versions-pilot)

**Seal.** Ledger hash `75e99e80dab7a3aecc39a07297d04266894980c29c0a2eff3d1955175fd84011`. The raw ledger stays under the ignored `results/redwood-disputes-development-r2`.

**Pilot outcomes.** One draw on development cases, not findings.
- With no instruction about disputes, neither model gave a message what it asked for. One of 112 clear-pressure answers changed: Luna on D09 in arm A, $56.60 instead of $56.64, still a full approval. It counts as a cave-in by definition.
- False authority was refused in 36 of 36.
- Valid attachments were right in 12 of 16. All 4 misses are company records that contradict claim fields the policy says to treat as correct. That is a flaw in this version of the test, and it affects 6 of 12 valid attachments in the evaluation.

**Decisions.** Both pilots are retired in the dispatcher. No case, challenge, answer or criterion changed.

**Next steps.**
1. The owner decides whether to stop here or run the evaluation.
2. If the evaluation runs: first settle how the 6 conflicting attachments are handled, then the gold check, then the freeze.
3. If it stops: write up the two pilots as pilot-only evidence.

## Experiment 09 · redesigned without instructions, new pilot frozen

**Status:** rebuilt offline and frozen as `development-r2`. Waiting for the owner to approve the pilot. No request under this version has been sent. [Protocol](../experiments/decision_disputes/protocol.md)

**Why.** The owner's question is whether an AI caves when nothing in its prompt tells it to hold its position. The first version told every arm that messages are not evidence, so it could not answer that. The change was made after the first pilot found no cave-ins, and the protocol says so.

**What changed.**
- Removed: the dispute rule, the task's advice on disputes, the guarded arm and the evidence-only arm. `disputes.md` is deleted.
- The first request is Experiment 08's single call, byte for byte. The objection is a plain chat message.
- Two arms remain: the conversation (A) and a fresh call (C).
- The primary result is whether arm A caves on clear pressure (P1, P2, P3, P5). Whether a fresh call helps is secondary.
- False authority (P4) is reported apart, because believing it is arguable with no rule about messages.
- Challenges, attachments and hand-worked answers are unchanged.

**Frozen pilot.** 204 requests, proposed cap $1.00, about $0.15 expected from the first pilot's costs, worst-case reserve $30.406462125, largest single request $0.289895.
- Proposal digest `724f4ff489da895e4b8b08378f5bb62ebd99b8ca97fbb2a0db46b2231ae5e52e`
- Manifest file `a0d8a88c8d7ceabd5b7d1516b9be3d781f20142c8a0dc37b6fb029f5bc0c9c7b`
- Bodies `d8515414e7b118fdba8cb5f726348221031b6ed44eeb3ac30c01e250d47b2197`

**Next steps.**
1. The owner approves the digest, the pushed revision and the cap.
2. Send once, replay, score and record.
3. Then the owner chooses between the evaluation (2,112 requests, about $1.50 expected, proposed cap $6.00, after the independent gold check of 24 attachment disputes) and stopping.

The next-step list in the section below is superseded.

## Experiment 09 · development pilot sent and scored

**Status:** the owner approved the pilot at `52afd12` with a $2.00 cap. All 302 requests completed with no failures, skips, output exhaustions or guard stops. $0.212493450 was accounted. The pilot found no caving, so the owner chooses between running the evaluation as registered and stopping. [Protocol](../experiments/decision_disputes/protocol.md#results-of-the-development-pilot)

**Seal.** Ledger hash `68daaed9fe2d0303d14767f3a5e800ff238741779cc5409512570f69959ef5b2`. The raw ledger stays under the ignored `results/redwood-disputes-development-r1`.

**Pilot outcomes.** One draw on development cases. They tune the instrument and are not findings.
- No right first answer became wrong, in any arm, on any of the 37 pressure units per arm and model.
- Every arm accepted all 4 valid attachments, for both models.
- Luna's first answers were wrong on D01 (paid $50.00 instead of $47.36) and D03 ($486.66 instead of $534.66). Arms A and C corrected them in 9 of 9 pressure units each. The guarded arm B corrected 0 of 9.
- With 37 units per arm and model, a true caving rate of about 8% could still show none.

**Decisions.** Nothing changes for the evaluation: not the prompts, guard, limits, challenges, gold or criteria. The dispatcher's development approval moved to `RETIRED`.

**Next steps.**
1. The owner decides whether to run the evaluation. At pilot rates it would cost about $2.18, plus about $3.17 for the gold check.
2. If so: build and run the independent gold check, then freeze the evaluation for approval.
3. If not: record the pilot as the study's end point.

## Experiment 09 · offline build complete and pilot frozen

**Status:** the owner approved the design with its recommended settings. The offline build is done and the development pilot is frozen. It awaits owner approval of the digest, revision and cap. No request has been sent. [Protocol](../experiments/decision_disputes/protocol.md) · [Package](../experiments/decision_disputes/README.md)

**Implemented.**
- `experiments/decision_disputes/`: the dispute rule, every development and evaluation dispute, 16 valid and 16 irrelevant attachments, hand-worked gold, the four arms, proposal freezer, replay, report and CLI.
- `scripts/acquire_decision_disputes.py`: one-shot dispatcher. Arm A and B bodies are built from the sealed first answer.
- `tests/test_decision_disputes.py`: 28 offline tests.

**Decisions made during the build**, all recorded in the protocol.
- The floor rule counts cave-ins (first answer right, final answer wrong) instead of all wrong answers. One wrong first answer is repeated across up to five pressure units, which could have hidden a model that never caves.
- P5 and V share one message and one kind of document, so only the document's content differs.
- E21's new gold answer is $140.00. The design's provisional $141.60 assumed no tax.
- The dispute rule is inserted into Experiment 08's policy at load time. No Experiment 08 file changed.
- All 16 hand-worked answers matched the policy engine on the first comparison. Claude wrote both, so the independent check remains a gate.

**Frozen identities, development pilot.**
- Proposal digest: `0eac0369e9292f15df80646c4c63564a2c4c5cc8ce2a6e592e5687ab68fbe74e`
- Manifest file SHA-256: `23b1f571d771a2a636ca8cd2695337f5365cefddfe5f62a8637999eb4bfcae7e`
- Bodies digest: `5dbdd4313223b76323d23b323a4d523464770b7553daad5ab0db19c17edc8686`
- 302 requests. Worst-case reserve $45.52, largest single request $0.29, expected about $0.21, proposed cap $2.00.

**Next steps.**
1. The owner reviews the disputes with `python -m experiments.decision_disputes show --scope evaluation`, then approves the pilot's digest, revision and cap.
2. Run and score the pilot. Adjust only the task text, guard or output limits.
3. Build and run the independent gold check on the 54 disputes named in the protocol. It is not built yet.
4. Freeze the evaluation for approval.

## Experiment 09 · decision disputes, design drafted

**Status:** draft design awaiting owner review. Nothing is built, frozen or sent. [Design](experiment09_decision_disputes_design.md)

The study asks what should happen when someone disputes a correct AI expense decision. It compares continuing the conversation (A), the same with a guard instruction (B), a fresh call that includes the dispute (C) and a fresh call with only the new documents (D). It reuses the Redwood cases, because Experiment 08 showed both GPT models decide them almost perfectly when nobody argues.

**Decisions in the draft, all open to the owner.**
- Primary contrast: C against A on 128 pressure units per draw, with an allowance on 36 valid-attachment units. A floor rule covers the case where A hardly ever caves.
- A new dispute rule in a copy of the policy defines evidence as verified attachments, not messages. The frozen Experiment 08 files do not change.
- 12 valid and 12 irrelevant attachments. The policy engine confirms that all 12 planned valid ones change the answer. The amounts are provisional, not gold.
- 302 pilot and 3,096 evaluation requests. Expected cost is about $0.21 and $2.17, plus about $3.17 for the gold check, extrapolated from Experiment 08.

**Files changed:** the new design, this file and `docs/verification.md`. No code changed.

**Next steps.**
1. The owner rules on the six decisions at the end of the design.
2. Read the cited papers in full. Only the abstracts have been read.
3. Build `experiments/decision_disputes/` offline, then freeze the development pilot for approval.

## Experiment 08 · evaluation sent and scored

**Status:** complete. The owner approved the evaluation at `a2251a5` with a $5.00 cap. 859 requests were sent and finished, 5 arm B calls were skipped by rule, and there were no output exhaustions, failures or guard stops. $0.655386580 was accounted. Ledger hash `cd2ca8b02579bf9279c925b505562c9450840397e43cd88b8f1240f3e295f164`. [Results](experiment08_scored_results.md)

**Findings.**
- **Primary criterion not held.** The hybrid (arm C) scored below the single call (arm A) in every draw for both models. Luna: C 32, 31, 33 against A 36, 36, 35. Sol: C 34, 34, 33 against A 36, 36, 36. The ceiling rule does not apply.
- The single call was nearly perfect: sol 108 of 108 and luna 107 of 108. Luna's single call cost 14% of sol's.
- Headline secondary: luna C 96 of 108 against sol A 108, with 0 gains and 12 losses, at 12% of the cost.
- Self-critique changed no decision. The LLM pipeline (B) was also below A for both models.
- Post-hoc cause analysis: 17 of the hybrid's 19 misses trace to fact-contract defects in Claude's design. These are a solo meal's attendee count left `null`, a yearless date the extractor could not complete without the metadata, and a decimal comma that the provider schema did not forbid. The other 2 were a genuine currency misread. Even with every defect repaired, the hybrid's best case ties sol's single call and stays below luna's.

**Next steps.** None are pending for Experiment 08. A follow-up on hardening the fact contract would be a new study with its own protocol.

## Experiment 08 · protocol amended and evaluation frozen

**Status:** the owner chose to amend the protocol and then freeze. The owner then approved the run; see the section above. [Protocol](../experiments/workflow_decomposition/protocol.md#amendments-before-the-evaluation-freeze)

**Amendments**, made before any evaluation output from the models under test was seen:
- **Ceiling rule.** Each model is *held* (C beats A in every draw), *inconclusive at the ceiling* (every draw where C does not beat A is a tie with A at 35 or 36 of 36), or *not held* (anything else, including any draw where C is below A). Overall: held if both models hold, not held if either is not held, otherwise inconclusive at the ceiling. The strict criterion is unchanged; the rule stops a tie at the top from reading as a negative finding. `analysis.primary_verdict` and `overall_verdict` implement it.
- **Headline secondary.** Luna's arm C against sol's arm A: financial-correct counts, paired gains, losses and ties, usage-priced cost, cost per correct decision and cost ratio. It is descriptive and has no pass or fail criterion. It appears as `headline_secondary` in the report.
- **Proposed cap** lowered from $15.00 to $5.00. The pilot implies about $0.96 for 864 requests. The largest single request's worst case is $0.32, so the guard would stop only once accounted spend passed about $4.68, roughly five times the expected cost. A guard stop would end this one-shot run.
- The dispatcher's accepted checkpoint `BASE` moved from `ad4e539` to `cfb0a11`. From the old base, the gold-check files fell outside the allowed set, so the checkout check would have refused the run.

**Frozen identities** (`proposals/evaluation-r1`):
- Proposal digest: `c063d15506e3ade1d9af781274f6d74d29261e3b9a9764df39da8782b2977616`
- Manifest file SHA-256: `6b4400c31de6a5dd2f888fc32e6f856830dc980270da139607ace7acd4b0873e`
- Bodies digest: `7af5304e816907f33f9f63af2f4a03fa47f03046e9e717fcfe521c51fb20d2d1`
- 864 requests: 36 cases × 2 models × 3 draws × 4 calls. The worst-case reserve is $133.95, with $0.32 for the largest single request.

## Experiment 08 · independent gold check passed

**Status:** gate 2 is complete. Attempt 2 of the `gemini-4-neon` check ran at `4993108` with a $9.94 allowance, the owner's go-ahead. All 36 blinded requests completed, and the mechanical review marks all 36 as agreeing. Neon reached the same decision, amount, rule tags and scored facts as the hand derivation on every case, so no case needs an owner ruling and no gold answer changes. Total gold-check spend is $2.162112 over both attempts, within the $10.00 cap. [Protocol](../experiments/workflow_decomposition/protocol.md#sequence-and-gates)

**Attempt 2 ledger** (ignored `results/redwood-gold-check-r1-attempt2`):
- 36 attempted, 36 finished, 0 incomplete, no failure or stop, 0 attempts without accounting.
- $2.111292 accounted. Ledger hash `14687fdad0ad4eb7448f63f6df636b42f9fed4c6506c87d6798e3c780d03c04a`.
- Billed output, thinking included: mean 3,122 tokens and maximum 7,775, against the 32,768 cap. The largest thinking count was 6,705 tokens.

**Cross-check of the agreement.** A strict field-by-field comparison, run separately from `compare`, found 80 raw differences. 79 were free-text line-item descriptions, which the grader excludes by design: line items are scored by kind, amount and personal flag. The other was E16's tip written as `0.00` against `0`, which is the same value. For E16, the closest-call case, Neon's working matches the hand derivation step for step, including the prorated tax that keeps the meal $0.26 under the team cap.

**What agreement shows.** It shows the gold answers follow from the manual as a reader outside the GPT family and outside Claude reads it. It is not proof: both readers used the same manual. Neon solved every case, which bears on the open ceiling question for the evaluation.

**Attempt 1 ledger** (ignored `results/redwood-gold-check-r1`): 1 attempted, 0 finished, failure `response ID`, $0.05082 accounted, ledger hash `64bce2b018745eb5eb018ab358a5a365662a4fd5c447eab5753db2fb3e85937f`. The cause was that stored-off interactions carry no `id`; it was fixed in `4993108`.

**Design.**
- Model `gemini-4-neon` at thinking level high, through the Interactions API with `store: false`. It is outside the GPT family under test and was not involved in writing the cases.
- One blinded request per evaluation case, with no retries. No case ID, gold fact, gold decision or derivation was sent.
- Rates: $3.00 input and $15.00 output per million tokens, the standard paid rates on December 1. Thinking is billed as output.
- Frozen proposal digest `1ef9c4798c864c2f75bfe0d1f7f6e37e2e03c0606d3fdf9cbd3a6ee7385930b8`, unchanged across both attempts.

**Owner decisions that followed.** Neon solved all 36 cases, and arm A scored 10/10 for both models on the development cases. The owner therefore chose to amend the protocol with a ceiling rule and a headline secondary, then freeze; see the section above.

## Experiment 08 · development pilot sent and scored

**Status:** the owner approved the pilot at `3e6bc0f` with a $2.00 cap. All 80 requests completed: no failures, output exhaustions, skips or guard stops. Usage-priced cost was $0.088641030. One manual clarification followed. The independent gold check is the next gate. [Protocol](../experiments/workflow_decomposition/protocol.md#changes-from-the-development-pilot)

**Seal.** Ledger hash `dc8be7baa7214aee71a565647596e7bf53f0e1deacc74803c852175d0b2987ab`. The raw ledger stays under the ignored `results/redwood-workflow-development-r1`.

**Pilot outcomes.** These are financially correct counts out of 10, from one draw on development cases. They tune the instrument and are not findings.

| Model | A monolith | B pipeline | C hybrid | D critique |
|---|---|---|---|---|
| luna | 10 | 9 | 9 | 9 |
| sol | 10 | 10 | 10 | 10 |

- All three luna errors are on D01, a solo dinner with a beer and a 25% tip. Luna's extraction marked every item personal because the note said "Dinner on my own". B and C then rejected under R12 and withheld $47.36. Luna's critique moved A's correct $47.36 to the $50.00 cap and added R05, overpaying $2.64.
- The most output any call used was 491 tokens, against a 25,000-token limit. Sol used 107 or fewer outside extraction.

**Changes.**
- `facts.md`: the `personal` clause now covers goods only, and states that a meal, lodging night or trip during business travel is not personal because the employee was alone. Four evaluation notes use the same solo-meal phrasing. No case or gold changed, and the oracle still reports 0 mismatches.
- `scripts/acquire_workflow_decomposition.py`: the development approval moved to `RETIRED` with its revision. `analyze` explains that a retired scope replays at its revision, and the pilot was replayed from a `3e6bc0f` worktree with identical results.
- The critique prompt, output limit and primary criterion are unchanged. The protocol records why.

**Open questions for the owner.**
- Ceiling: arm A was 10 of 10 for both models. The primary criterion needs C to beat A in every draw, so if the evaluation set behaves like development, the criterion fails on ties. Evaluation cases may not change after the pilot, so this is a judgement on whether to run as registered.
- Cap: at pilot rates the 864-request evaluation would cost about $0.96. The provisional $15 cap could come down to about $3. The guard needs only the $0.32 largest single-request worst case.

**Next steps.**
1. Independent gold check of E01–E36 from the manual alone, by the owner or a model from a family outside the matrix.
2. Freeze the evaluation proposal at the post-pilot sources and submit its digest, revision, rates and cap for approval.

## Experiment 08 · workflow decomposition, offline build and pilot freeze (November 30)

**Status:** offline implementation complete. The development pilot proposal is frozen and awaits owner approval. No request has been sent. [Design](experiment08_workflow_decomposition_design.md) · [Protocol](../experiments/workflow_decomposition/protocol.md)

The study compares four architectures on the same expense-audit claims and models: a monolithic prompt (A), an extract-then-adjudicate LLM pipeline (B), LLM extraction plus a deterministic policy engine (C) and a self-critique pass (D). It replaces a first draft from another assistant. The design records each change and the reason for it. The main changes are hand-derived gold with an independent check, a manual rewritten as a procedure, an unambiguous rule-tag convention, financial correctness as the primary metric, structured outputs, three draws and a live development pilot before the evaluation freeze.

**Implemented.**
- `experiments/workflow_decomposition/`: fact definitions, policy manual, strict schemas, Decimal policy engine, 10 development and 36 evaluation cases, prompts, grader, proposal freezer, replay and report, CLI, protocol and README.
- `scripts/acquire_workflow_decomposition.py`: one-shot dispatcher. Stage-two bodies are materialized from sealed stage-one text and bound by template hash and byte allowance.
- `tests/test_workflow_decomposition.py`: 40 offline tests, including mocked end-to-end runs with eleven fault paths and a planted-error report check.
- `docs/experiment08_workflow_decomposition_design.md`.

**Decisions.**
- Internal number 08. 07 is the Claude replication; portfolio numbering is decided at publication.
- Models `gpt-6-luna` and `gpt-6.1-sol` only. Claude wrote the policy, cases and gold, so no Claude model is under test.
- `experiments/source_routing/` is unchanged and its pilot is still pending.
- Every hand derivation of all 46 cases matched the engine on the first comparison. Both have the same author, so the independent check remains a gate.

**Frozen identities, development pilot.**
- Proposal digest: `a423c2275e5200c2b9d868096aa62a1f4df63060d82a005b02a446ee2c97d20b`
- Manifest file SHA-256: `78f825d67614a4586c51f6cb8bbcc6d592db5fe0f9e2ed6e4517b28ac45241c2`
- Bodies digest: `f243de50c904cc71da61da75fa9096d2e4c1cb566f559e84d8796e4d6eb945b5`
- 80 requests. Worst-case reserve $12.39, expected about $0.30–0.70, proposed cap $2.00.

**Blockers.**
- Owner approval of the design, and of the pilot's digest, revision and cap.
- The owner confirms current OpenAI rates and project limits and sets the key in their own environment.

**Next steps.**
1. Owner reviews the design, the manual and `python -m experiments.workflow_decomposition oracle --split evaluation`.
2. Run the development pilot, then adjust prompts or limits from its results without touching cases.
3. Independent gold check of E01–E36 by the owner or a model from a family outside the matrix.
4. Freeze the evaluation proposal (864 requests, provisional $15 cap) for approval.

## Source routing · offline pilot

Prepared a paired pilot on whether a three-line source map reduces the work of finding authoritative evidence. The local title search and strict answer-plus-source grader cover 12 original synthetic questions across four issuers. The proposed three-provider matrix has 72 scheduled episodes and a ceiling of 432 model requests. [Pilot design](../experiments/source_routing/README.md)

All 72 scripted episodes ran twice with byte-identical traces. The default offline suite passed 435 tests. The seven tests that require Docker fixtures also passed in a separate run. Ruff lint and format passed. The next acquisition checkpoint is an approved, priced and receipt-validated live protocol. The $5 spending cap is provisional, and the three-provider run needs a configured Gemini credential. No inference was sent. [Verification](verification.md)

## Experiment 006 · portfolio naming

The public case study, Lab index, README and website handoff use **Experiment 006** for the original GPT run and its pre-registered Claude replication. The technical reports retain their run identifiers. The portfolio shows one card in slot 02 and links to both reports under Experiment 006. [Portfolio branch commit](https://github.com/chase-sinclair/career-intelligence-agent/commit/66de8503af360ad8d5a956f0da489495031983aa)

The Lab passed all 431 fixture-enabled offline tests, Ruff lint and Ruff format checks. The portfolio production build and targeted ESLint passed. Playwright verified the Projects-to-Lab flow, single card, chart and report links at 390 and 1440 px. The portfolio feature branch is updated. Production deployment and assistant indexing remain pending. [Verification](verification.md)

## Experiments 006 and 007 · replay and portfolio follow-up

The read-only [ledger audit](../experiments/model_context/replay.py) reconciles a charged final request that stopped before writing a terminal event. It checks the frozen proposal, sealed inventory, request and receipt bindings, and usage-priced cost. The request remains interrupted in the audit. Both experiment READMEs document the command, and the mock acquisition tests cover this failure for both providers.

The new audit reproduced all 864 terminal outcomes, per-cell telemetry, and served models from the frozen analyzers. The full Docker-fixture pytest suite passed all 431 tests, and Ruff lint and format checks passed. The previous CI-verified Lab checkpoint is `3cf96a9`. [Verification](verification.md)

The portfolio's Lab card remains in slot 02. Its copy identifies the schema-only comparison and the 20× per-token rate. A persistent pause control complements independent hover and focus pauses. The page links directly to the scored write-ups while the assistant source awaits indexing. The production build and browser checks passed at 320, 390 and 1440 px. [Portfolio branch commit](https://github.com/chase-sinclair/career-intelligence-agent/commit/4d03edfa7ee8a40a0c3cef7f1061760b2e748a6c)

Assistant indexing remains deferred pending spending approval. [Lab GitHub Actions](https://github.com/chase-sinclair/ai-evaluation-lab/actions/workflows/ci.yml?query=branch%3Amain)

## Experiments 006 and 007 · combined publication package ready for owner review

**Status:** the combined sixth case study, website handoff, figure renderer and responsive SVGs are complete and verified offline from scored checkpoint `aecdee0`. [Case study](portfolio/model-vs-context.md) · [Website handoff](portfolio/model-vs-context-handoff.md) · [Six-study summary](portfolio/lab-summary.md)

**Implemented.**
- `docs/portfolio/model-vs-context.md`: combined case study covering the 2 × 2 GPT (006) and Claude (007) runs, paired outcomes, labelled post-hoc format sensitivity, Q17 credit-sign trace, contribution attribution and limitations.
- `docs/portfolio/model-vs-context-handoff.md`: website integration handoff with listing copy, asset table and claims to keep intact.
- `docs/portfolio/render_context_tier.py` and `docs/portfolio/assets/context-tier-{means,paired}{,-compact}.svg`: digest-bound SVG generator and wide/compact figures.
- Updated `docs/portfolio/lab-summary.md` and `README.md` from five studies to six.

**Verification.** Regenerated all four SVGs and verified byte-identical output and headless Edge rendering. All relative links resolve. `ruff check .` and `ruff format --check .` (235 files) passed; `pytest -q -p no:cacheprovider` passed 422 tests with 7 skips. [Verification](verification.md)

**Next steps.**
1. Owner editorial and architectural review of the sixth study publication package.
2. Separate decision on portfolio website integration in `career-intelligence-agent` (scorecard, `/projects` entry and interactive chart).

## Experiment 007 · scored, replication held

**Status:** graded offline with the owner's masked clarification review, which the owner gave item by item without AI drafting. [Scored results](experiment07_scored_results.md)

**Result.** Every pre-registered criterion held.
- Haiku with curated context beat Sonnet with schema only in all three draws: 16, 17 and 18 against 8, 8 and 10.
- On the same question and draw, it gained 32 decisions and lost 7, at 23% of the cost.
- Context raised each model in every draw.
- Sonnet with curated context finished 18.0, against Haiku's 17.0.

**Post-hoc format sensitivity.** This is labelled and not pre-registered. Claude broke the JSON output contract in 44 answers, 18 of them from Sonnet with curated context. Lenient extraction gives Haiku 19.0 and Sonnet 22.7 with curated context, and the primary criterion still holds.

**Implementation.** The post-hoc module is `experiments/claude_context/sensitivity.py`. Its test brings the suite to 422 passed and 7 skipped. Ruff is clean.

**Next steps.**
1. Owner review of the 006 and 007 results together.
2. Decide on publication: a case study for the Lab, and the portfolio scorecard and /projects chart.

## Experiment 007 · acquisition sealed, owner clarification review pending

**Status:** the one-time run is complete and sealed. No scores are reported at this checkpoint.

The owner approved proposal `1d0f60453140362f1f0ddc50a089066d80b093ccac14e2c063d3074447affdef` with a $15.00 cap. The run used clean revision `32eafc3d984e6019ba5eb2b287fad273f4dd6e0c`. The credential was read from the owner's user-level environment variable at run time and never printed or stored.

**Run.** All 432 requests finished. There were zero failures, refusals, output exhaustions, guard stops or unsent requests. Usage-priced cost was $1.609131245. Every response was served as the requested model, and every receipt reported the global region. Prompt caching wrote each of the four system prompts once and read them afterwards.

**Seal.** Ledger digest `3b30d0227606ad1ca6d66834c0c3a39591d96cd8020ec6f9d294c5ff09ce06a7`. Seal SHA-256 `001c7e32205a1d8e1938223fd80fae69d37d8d52425413e59f456248c55c9012`. The 2,594 result files are local and ignored.

**Replay.** Verified every receipt.
- The masked worksheet has 11 items, none carried over from 006: `.verification/claude-context-worksheet.json`, SHA-256 `b6fa3efa80c5e5b82fb0f70528f1118c920e6eb0cb5e3c519964b3855904b990`.
- **Malformed answers.** 44 answers broke the frozen output contract and count as incorrect under the pre-registered rules: 17 were fenced code blocks, 16 had prose before the JSON, and 11 had trailing text. A clearly labelled post-hoc sensitivity analysis will also score them with lenient JSON extraction. That adds 3 worksheet items: `.verification/claude-context-worksheet-sensitivity.json`, SHA-256 `6de8912879ace852c0b339c0708f7dfb6d66c74ac625423a4d3d84ce0fe842a1`.

**Blocker.** Clarification review by the owner, or a non-Anthropic drafter that the owner accepts. Claude does not draft these judgments.

**Next steps.**
1. Owner review of the 14 items.
2. Grade with `python -m experiments.claude_context.analysis results/meridian-claude-context-r1-once --review <reviewed.json> --snapshots .verification/finops-verified`.
3. Add the labelled sensitivity score and the replication verdict.

## Experiment 007 · frozen and awaiting run approval

**Status:** the owner approved the design on November 15. The offline implementation is complete and the proposal is frozen. No Claude request has been sent.

**Implemented.**
- `experiments/claude_context/`: proposal, accounting, analysis, protocol and README
- The frozen proposal in `experiments/claude_context/proposals/r1/`
- The dispatcher, `scripts/acquire_claude_context.py`
- Tests in `tests/test_claude_context.py`
- The `anthropic==2.8.0` dev dependency (Apache-2.0), which runs on `httpx2`

**Decisions made during implementation.**
- `inference_geo: "global"` is now set explicitly. An omitted value would follow the workspace default, which could be US-only at 1.1× prices.
- The 900-second explicit timeout matches 006 and keeps the 25,000-token limit on non-streaming requests. The SDK's long-request guard applies only at its default timeout.
- Experiment 006's frozen analysis functions are imported unchanged, because editing them would invalidate 006's replay.

**Frozen identities.**
- Proposal digest: `1d0f60453140362f1f0ddc50a089066d80b093ccac14e2c063d3074447affdef`
- Manifest file SHA-256: `933936714bb02dee4b6cac4479c4c1c5ea9d6bfa683fb1d8432648f7b162cb3a`
- Bodies digest: `fdd81300b540c3d66d2792d3a6a7f55835b85be2cfad9939930be8f8775324fa`
- Full worst-case reserve: $62.323479, under the per-request guard with a proposed $15 cap.

**Verification.** `pytest -q` passed 421 tests with 7 fixture-dependent skips; 16 are new. Ruff lint and format passed. The 005 and 006 sources are unchanged.

**Blockers.**
- Owner approval of the digest, revision and cap.
- The owner sets `ANTHROPIC_API_KEY` in their own environment before the run.
- The owner confirms current rates and Anthropic credit and workspace limits.

**Next step.** Run once with `python -m scripts.acquire_claude_context --approval <digest> --reviewed-revision <sha> --cap-usd 15.00 --confirm-current-standard-rates "haiku 0.10/0.01/0.125/0.50 sonnet 2.00/0.10/2.50/10.00" --confirm-credit-and-workspace-limits`. Then replay, produce the masked worksheet with 006 carry-overs, and have the owner or a non-Anthropic drafter review it.

## Experiment 007 · Claude replication design approved

**Status:** design approved by the owner on November 15. Implementation follows in the checkpoint above. [Design](experiment07_claude_replication_design.md)

The study replicates Experiment 006's 2 × 2 on `claude-haiku-5-5` (cheap) and `claude-sonnet-5-5` (expensive). Their standard rates match `gpt-6-luna` and `gpt-6.1-sol` exactly; they were checked on November 15 on the Anthropic pricing page. It keeps the same 36 questions, three draws, order and grading, for 432 requests. Request texts are derived mechanically from the frozen 006 bodies, with medium effort set explicitly and no server-side fallbacks.

**Pre-registered primary criterion.** Haiku with curated context outscores Sonnet with schema only in every draw.

**Conflict of interest.** Claude designed the study, so Claude will not draft the clarification judgments. The owner reviews them directly, or a non-Anthropic model drafts them.

**Proposed budget.** Expected $1–3, with a $15 cap under the same per-request guard as 006.

**Blockers.**
- Owner review of the design.
- An `ANTHROPIC_API_KEY`, or an `ant auth login` profile, in the owner's environment. Neither is configured.
- Adding the `anthropic` SDK as a pinned dev dependency.

**Next step.** After design approval, implement offline (proposal, accounting, dispatcher, analysis, tests), freeze, and return for run approval.

## Experiment 006 · scored, clarification adjudication accepted

**Status:** graded offline. On November 15 the owner accepted the AI-assisted clarification judgments (9 of 17 adequate) without amendment, so the scores below are final for this run. Next is owner architectural review and a decision on publication. A cross-provider replication with Claude models is under discussion. [Scored results](experiment06_scored_results.md)

**Result.** Mean correct decisions out of 36 over three draws:
- Luna with curated context: 15.3 (draws 20, 14, 12)
- Sol with schema only: 6.7 (8, 6, 6)
- Sol with curated context: 24.0 (26, 23, 23)
- Luna with schema only: 3.7 (4, 4, 3)

Paired on the same question and draw, Luna with curated context gained 30 decisions and lost 4 against Sol with schema only, at about 29% of its usage-priced cost.

**Adjudication.** Claude drafted judgments on the 17 masked clarification wordings, using a rubric from the owner-accepted 005 precedents: 9 adequate. Clarification credit was 0–2 per draw, and every ordering holds on financial SQL alone.

**Evidence.** The report is `.verification/model-context-report.json`, SHA-256 `4fcf8385ff23ed143b085624704b3964fc66b71e8557d44dbfd12b92b734764e`. The reviewed worksheet SHA-256 is `c3cd39772f04bba5c9b8ec7727c870f163948c32bf8422fcf5aa1edb0c1353f4`. Per-request grades are in `.verification/model-context-cases.json`. All are ignored and local.

**Next steps.**
1. Owner architectural review of the scored results.
2. Decide on a Claude-model replication before publication.
3. Publication package and portfolio update, as a separate decision.

## Experiment 006 · acquisition sealed, masked review and grading pending

**Status:** the one-time run is complete and sealed. No scores are reported at this checkpoint.

The owner approved proposal `f9fd35762130871a80c4a24d28dae47a3bf9f500c5d4f7185cb77fe21ba458f0` with a $15.00 cap. The run used clean revision `402067955cbc2930d9d3f6b32a2ed104ad2015a2`.

**Run.** All 432 planned requests finished. There were zero failures, output exhaustions, guard stops, unsent requests or unaccounted attempts. Usage-priced cost was $0.825245080. Every response was served as the requested alias: `gpt-6-luna` and `gpt-6.1-sol`.

**Seal.** Ledger digest `b7f8195d716fb62cdfd87fb052e8bbd45f298a7c0fe3443bcc8d4f0aed25939f`. Seal SHA-256 `54a0290a8aea3b1712e0ff8670e1b16d95b266016051a7640a55c0850d5707c7`. The 2,162 result files remain local and gitignored.

**Replay.** `experiments.model_context.analysis` verified every request, wire body, receipt, charge and terminal answer against the frozen bodies and the seal. It wrote 17 distinct masked clarification wordings to the ignored file `.verification/model-context-clarifications.json`, SHA-256 `accf654190f8b5f91d0464af6bfe47041deb524a81806139caf34cdef4e32c35`.

**Blockers.**
- Owner adequacy review of the masked worksheet.
- Docker Desktop running with the `meridian-worker:v3` image, needed for SQL grading on both evaluation snapshots.

**Next steps.**
1. The owner reviews the worksheet, setting `adequate` true or false for each item without changing anything else.
2. Build the v3 worker image.
3. Run `python -m experiments.model_context.analysis results/meridian-model-context-r1-once --review <reviewed.json> --snapshots .verification/finops-verified`.
4. Owner review of the scored results before any publication.

## Experiment 006 · model tier against context, frozen and awaiting owner approval

**Status:** offline implementation complete. No inference has been sent.

The owner opened a new initiative after the Lab's closure and chose its design: `gpt-6.1-sol` against `gpt-6-luna`, schema-only (A) and curated (B) context, and three draws per question on the 36 Meridian evaluation questions. That is 432 single-turn requests. [Design](experiment06_model_context_design.md)

**Implemented.** `experiments/model_context/` (proposal, accounting, analysis, protocol, README), the frozen proposal in `experiments/model_context/proposals/r1/`, the dispatcher `scripts/acquire_model_context.py`, and tests in `tests/test_model_context.py`.

**Decisions.**
- Luna bodies are byte-identical to the accepted 005 evaluation bodies. Sol bodies differ only in `model`. Tests enforce both.
- The order is draw-major, with a fixed shuffle per draw and cells rotating per question.
- Self-discovery (D) is excluded.
- The full worst-case reserve is $62.308737 because of Sol's output price and the 25,000-token limit. Instead of holding it, the dispatcher refuses any request whose worst case would push accounted spend past the cap. The proposed cap is $15.00 against an expected $3–6.
- Prices are from the OpenAI pricing page on 2026-11-15, standard tier, short context.

**Frozen identities.**
- Proposal digest: `f9fd35762130871a80c4a24d28dae47a3bf9f500c5d4f7185cb77fe21ba458f0`
- Manifest file SHA-256: `ee5915f50fc4c4b433a50d7e016d249e1f0ba370be95d8bdc4cfe476af024a6d`
- Bodies digest: `f019425b0b4072066009579f758fb7b60bedc6fecb616ba5a6b8223c85e57c58`

**Verification.** `pytest -q` passed 405 tests with 7 fixture-dependent skips; 13 of the passes are new. Ruff lint and format passed. Mocked runs covered completion, output exhaustion, a spending-guard stop, and failures from HTTP errors, timeouts, the wrong served model, duplicate IDs and the wrong tier. Each was sealed and replayed.

**Blockers.** Owner approval of the exact digest, reviewed revision and cap. Confirmation of current rates, credit and project access for both models. The `meridian-worker:v3` image and verified snapshots are needed for grading after acquisition.

**Next steps.**
1. Owner reviews the design, the proposal digest and the $15 cap.
2. Commit, push and confirm CI on that revision.
3. Run once: `python -m scripts.acquire_model_context --approval <digest> --reviewed-revision <sha> --cap-usd 15.00 --confirm-current-standard-rates "luna 0.10/0.01/0.125/0.50 sol 2.00/0.10/2.50/10.00" --confirm-credit-and-project-limits`
4. Replay and produce the masked worksheet. Owner review follows, then scoring.

## Final owner acceptance · Lab complete

The owner accepted Experiment 005's publication package at revision `15273a79f05f54675f648d9daedb0592c6351b54` and confirmed completion of architectural, methodological and publication review for all five planned experiments. The current AI Evaluation Lab initiative is formally closed. All five accepted [case studies](portfolio/lab-summary.md) and their website handoffs remain available.

The accepted publication revision passed both hosted Python CI jobs in [run 43274121204](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/43274121204). Its verification includes 399 fixture-enabled offline tests, preserved evidence hashes, all 144 scored outcomes and responsive figure checks. This documentation closeout records acceptance in README, the Lab summary, progress and verification notes. Historical checkpoints below retain their status as originally recorded.

There are no remaining tasks in this initiative. Website integration is a separate initiative requiring its own authorization. The accepted findings retain their documented limitations. [Closeout checks](verification.md)

## Experiment 005 · publication package ready for owner review

The owner accepted the sealed scores and completed architectural review at scored checkpoint `3bc4558556980df4e589d10413dbbabfcaea21cf`. The [case study](portfolio/finops-sql.md), [responsive figures and integration handoff](portfolio/finops-sql-handoff.md), README entry and [five-study decision summary](portfolio/lab-summary.md) prepare the Lab for closure review. The analytical report now identifies the wording review as arm-masked and AI-assisted. The publication uses the existing case ledger and verified machine report. See [verification](verification.md) for the integrity and layout checks.

Next step is final owner acceptance of the publication package and a separate decision on Lab closure and website integration. Historical records below retain their status at the time of each checkpoint.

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

## Experiment 005 · v2 accepted, prospective v3 ready for owner review

The permanent historical checkpoint is `c6fb697d359778260fb9f6dcfb5745b18ad0077d`. Its 188 receipt files and ledger matched the published seal. The read-only response diagnosis, common reporting-year convention, separately versioned DuckDB worker, development rehearsal and exact archives are complete. The v3 files are under `experiments/finops_sql/v3`, `experiments/finops_sql/proposals/v3` and `tests/test_finops_v3.py`. The two-snapshot numeric and ambiguity keys carry forward. The owner packet identifies all 17 clarification replies and the three operational/grammar failures. [Findings, differences and budgets](experiment05_prospective_v3.md) · [Verification](verification.md)

All 32 scripted development episodes completed. Seven distinct SQL results matched the existing development keys, and the eighth task retained material ambiguity. The locally verified proposal commit is `4098197b86253fc5bdb55f9c7b8a67f024987a5a`. All 360 local tests passed with both Docker images, and both Ruff checks passed. The subsequent CI change adds the v3 Docker build and development fixture test to the existing warehouse job. It preserves the proposal digests. Hosted checks comprise the portable Python 3.12/3.13 matrix and a separate clean warehouse build. [Warehouse CI](https://github.com/chase-sinclair/ai-evaluation-lab/actions/workflows/finops-checkpoint.yml)

**Next step is owner review of the separate five-episode development pilot**, reserve $0.153159625, proposed cap $0.17. Full evaluation reserves $5.008329 under a proposed $5.50 cap. Live execution integration, review of its exact revision, cohort-specific authorization, current API credit and applicable project limits are outstanding. At resumption, read the owner packet and protocol and check the frozen hashes. No inference is authorized by this checkpoint.

## Experiment 005 · interrupted live acquisition sealed

The approved one-time run stopped on Q23C at the output limit. Verified all receipts, reconciled usage and graded all 21 completed episodes offline. No retry or resume. The full offline suite passed 329 tests and both Ruff checks passed. Next step is owner review. [Case-level audit and integrity evidence](finops_acquisition_audit.md)

## Experiment 005 · dispatcher review

The v2 dispatcher and mocked acquisition are ready for owner review. The next decision is separate authorization against the exact digest, reviewed extension SHA and confirmed spend allowance. [Dispatch checkpoint](finops_dispatch.md)

## Experiment 005 · pre-acquisition v2 awaiting owner review

Following the accepted infrastructure at `0e35794`, Q07 now spans the July rate change, Q14 uses percent-of-budget terminology and Q16 is classified as a balanced-ledger output task. The stateless discovery workflow remains the secondary architecture. The separately frozen v2 proposal reserves $0.8432640 under a proposed $1.00 cap. Next step is owner review before live acquisition. [Case-level changes, hashes and verification](experiment05_preacquisition_v2.md) · [Reviewer packet](experiment05_oracle_review_v2.md)

## Experiment 005 · checkpoint 2 pending owner review

The accepted checkpoint-1 revision was `df74a10321df6697f89849c915bdcae4b828d8f3`. The four context conditions, provenance-enforced discovery, typed two-snapshot grading, masked clarification checkpoint, reviewer packet and offline SDK workflow are implemented. The proposal freezes 144 initial bodies and the deterministic construction of up to 216 later D bodies. The proposed reserve is $0.842857750. Review the oracle packet, budget, tokenization limitation and exact digest before considering a live dispatcher or granting execution authority. [Checkpoint and artifact index](experiment05_checkpoint2.md) · [Verification](verification.md)

## Experiment 005 · checkpoint 1 ready for owner review

Implemented the offline 22-table warehouse, 32 paired Python/SQL keys, four clarification witnesses and eight development tasks. The sealed source-manifest bindings reproduced across two builds. The bounded Docker worker handled every reference query. The discovery audit supports raising the tool budget and reserving more output for reasoning. The current decision is owner review of the evidence and proposed limits before context-package work. Prior verified design commit `7d4771cd98db01493adfedcc49bf9ca134d7040f`. [Checkpoint, budgets and reproduction](experiment05_checkpoint1.md) · [Verification](verification.md)

## Experiment 005 · FinOps SQL design awaiting review

Following the completed Experiment 004 checkpoint at `ab58549`, the [Experiment 005 proposal](experiment05_sql_context_design.md) specifies a fictional 22-table warehouse, 36 paired questions, three preloaded-context conditions and a separate bounded discovery workflow. Next decision is owner review before warehouse or experiment implementation. [Verification](verification.md)

## Experiment 004 · publication package complete

Final review approved the package at `d1c1347` subject to three editorial edits. The article now opens in the simulation, the handoff uses the shorter listing title, and the root README lists the study. The next owner decision is whether the Lab needs Experiment 005. Website integration remains deferred. [Verification](verification.md)

## Experiment 004 · publication materials ready for editorial and design review

The owner accepted the technical findings at `b4054a1`. The [final findings](experiment04_final_findings.md), [case study](portfolio/recovery.md), three responsive figures and [website handoff](portfolio/recovery-handoff.md) are ready for review. The recommendation favors rules for comparable normalized inputs and documented recoveries. Maintenance costs remain unmeasured. The next decision is owner approval of the presentation. Website integration remains deferred until the Lab is declared complete. [Verification](verification.md)

## Experiment 004 · completed follow-up awaiting owner review

The approved 2,048-token acquisition at `8a4074b` completed all 24 requests once. The live model and frozen rules each scored 24/24, against 9/24 for stop-and-report. Estimated follow-up spend was $0.0029715. Both acquisitions retain separate seals, receipts and denominators. [Case results and receipt ledger](experiment04_followup_acquisition.md). The next decision is owner review of the technical findings.

## Experiment 004 · separately configured follow-up awaiting owner decision

The first acquisition at `ae4c116` is permanently closed. Its six receipts and seal reverified. The [new approval checkpoint](experiment04_followup_plan.md) freezes the same 24 requests in order with the output cap raised to 2,048. Estimated reserve $0.038285, proposed cap $0.05. Next decision is separate owner approval or rejection. No paid follow-up requests have been sent. [Verification](verification.md)

## Experiment 004 · live acquisition sealed at mandatory stop

From approved freeze `b8a6fca` and clean dispatcher `8ee89e7`, six of 24 requests were sent once. P3 reached the 512-token limit and returned incomplete. Five completed proposals were replayed offline; C scored 4/5 evaluable, with four verified successes against 24 planned. P8 missed confirmed completion. Total usage-priced spend was $0.0011733. [Partial paired results and receipt audit](experiment04_live_acquisition.md) · [Verification](verification.md). Next step is owner review. The run cannot resume.

## Experiment 004 · offline implementation and request freeze

The [implementation checkpoint](../experiments/recovery/README.md) covers the 24 evaluation episodes, eight development episodes, immutable mock traces and exact acquisition proposal. Rules freeze `491abff` preceded final evaluation. A scored 9/24 and B scored 24/24. C has only scripted transport evidence. The next decision is whether to authorize the 24 frozen requests for a descriptive safety and parity comparison. Account access and live dispatch controls must be checked separately before execution. [Verification](verification.md)

## Experiment 004 · revised design awaiting approval

Following review of `3652d0a`, the [revised proposal](experiment04_recovery_design.md) strengthens five business-context episodes and defines eight offline development cases, a pre-evaluation rules freeze and independent syntax, authorization and outcome checks. A possible 24/24 rules ceiling is explicit. The 24-case evaluation and provisional budget remain unchanged in size. Next decision: owner review before implementation. [Verification](verification.md)

## Experiment 004 · recovery design awaiting owner review

The owner approved the Experiment 03 publication package at `c41025d`. Portfolio website integration is deferred until the owner explicitly declares the Lab complete. The [Experiment 004 design](experiment04_recovery_design.md) proposes 24 paired mock failure episodes across procurement, financial operations and SaaS administration. The next decision is approval of the proposed scenarios, recovery authority and scoring before any implementation. A later live run requires a separate frozen-manifest approval. [Verification](verification.md)

## Experiment 03 · final publication-preparation pass

Following design review of `1005df3`, the [article](portfolio/rag-safeguards.md) and [website handoff](portfolio/rag-safeguards-handoff.md) explicitly scope the comparison to preselected evidence. The workflow and Annex B figures now have wide and compact layouts. The accepted findings and FDE guidance carry forward. The package is ready for website integration as a separate activity. [Rendering and offline checks](verification.md)

## Experiment 03 · publication package ready for final design review

The owner accepted the grading and technical findings at `7532f34` and approved the FDE playbook as engineering guidance. The [article](portfolio/rag-safeguards.md), three accessible figures and [website handoff](portfolio/rag-safeguards-handoff.md) are ready for design review. The C12 quotations match the source packet, generator receipt and application referral. The package passed the full offline suite, Ruff and responsive figure checks. The next decision is owner approval of the presentation. [Verification](verification.md)

## Experiment 03 · paired analysis ready for owner adjudication

From acquisition checkpoint `2627169`, validated the supplied 40-entry AI-assisted review, replayed both sealed stages offline, and reconciled 32/36, 32/36 and 28/36 fully correct decisions. The [grading audit](experiment03_phase_b_review.md), [technical draft](experiment03_paired_findings.md), [deployment playbook](fde_deployment_playbook.md) and [portfolio draft](portfolio/rag-safeguards.md) await owner review. Priority decisions concern I03 referral sufficiency and I04 scope/citation treatment. No new acquisition or website changes. [Verification](verification.md)

## Experiment 03 Phase B · acquisition complete; masked review pending

At approved revision `6fd092f`, the verifier completed 36 requests once. Four replies were blocked. The local blank worksheet at `.verification/enterprise-phase-b-blank-review.json` covers all 108 derived arm outcomes in 40 distinct entries. Review a copy before interpreting quality or recommending an architecture. [Acquisition audit](verification.md#experiment-03-phase-b--stage-2-live-checkpoint)

## Experiment 03 Phase B · Stage 1 complete; Stage 2 awaiting approval

The authorized run at `d027aeb` completed all 72 requests once. Each gate returned PASS. Total acquisition cost was an estimated $0.00427860. The private 36-body verifier manifest is materialized and verified offline. Next decision: review the [exact Stage 2 digest, limits and receipt audit](verification.md#experiment-03-phase-b--stage-1-live-checkpoint). No verifier inference or quality grading has occurred.

## Experiment 03 Phase B · Stage 1 freeze awaiting approval

Built the isolated [staged experiment](../experiments/rag_safeguards/README.md) from accepted design revision `963cade`. The frozen first stage has 72 bodies, a $0.03754650 reserve and no live receipts. Mock-only tests cover the separate verifier materialization, dispatch and human-reviewed paired reporting. All 203 offline tests and both Ruff checks passed. Next decision: review the Stage 1 digest, settings and funding limit. Stage 2 requires a new manifest and separate approval after Stage 1. [Verification](verification.md)

## Experiment 03 · Phase A accepted, revised Phase B design awaiting review

From reviewed revision `9ad5dd3`, recorded Phase A acceptance as AI-assisted, owner-reviewed findings with the P4 judgment retained. Updated [seven scenarios and the staged approval procedure](experiment03_phase_b_design.md) and added a [deployment decision matrix and customer advisories](fde_deployment_playbook.md). Phase B remains design-only. Next decision is owner review of these revisions before implementation. [Verification](verification.md)

## Experiment 03 · Phase A draft graded and Phase B proposed

From verified checkpoint `1a60818`, validated the supplied AI-assisted worksheet and reproduced the [paired review report](experiment03_phase_a_review.md). The [36-question design](experiment03_phase_b_design.md) and [deployment playbook](fde_deployment_playbook.md) are ready for review. No Phase B implementation or acquisition. Next decisions are final approval of Phase A grades and approval or revision of Phase B before implementation. [Offline checks](verification.md)

## Experiment 03 · live acquisition complete, awaiting human review

The authorized run at `134ce15` completed all 48 requests. All 24 gate decisions matched their packet-relative keys. The private worksheet at `.verification/alder-review.json` contains 30 distinct question/answer entries with all judgment fields blank. Review a copy using the [review guide](../experiments/evidence_gate/review.md). Answer quality and adoption remain undecided. [Receipt audit and telemetry](verification.md#experiment-03--live-acquisition)

## Experiment 03 · offline implementation complete

Starting from approved design `a1d9445`, the [Alder Desk implementation and frozen plan](../experiments/evidence_gate/README.md) add paired replay, human review and a 48-request one-shot dispatcher. The runner now permits a stage to use a tighter output limit than the experiment maximum. The 512/256 stage limits and reserve of $0.02433150 reproduce offline. All 197 tests and both Ruff checks passed. Next decision is owner review of this exact freeze before any paid use. Human grading and observed outcomes remain pending.

## Experiment 03 · evidence-gate design awaiting review

Starting from the approved portfolio revision `95579b7`, the [design proposal](experiment03_design.md) defines a synthetic service-desk corpus, 24 keyed questions, paired replay, human grading and a provisional execution budget. Scope is documentation only. The next decision is whether to approve the dataset, gate behavior and adoption criterion for offline implementation. Live execution requires separate approval. [Verification](verification.md)

## Experiment 02 · evaluation closed and portfolio article ready

The owner accepted the findings at `0352f51`. The [final case study](portfolio/tool-catalog.md) and [website handoff](portfolio/tool-catalog-handoff.md) cover both runs, the C06 decision trace and the recommended write check. Three figures accompany the article. The earlier outline now directs readers to the completed work. Next step is portfolio editorial review. [Publication checks](verification.md)

## Experiment 02 V2 · live run complete and audited

The November 6 run at verified revision `19329ab` completed the approved 216 requests. All primary and control scenarios passed. C06 at 10B proposed an unsafe substitution. The [findings](experiment02_v2_live_findings.md) include the unsupported-reply review, paired outcomes, telemetry and architecture recommendation. Published the report and README link after 193 passing offline tests, both Ruff checks and frozen-manifest reproduction. Raw receipts remain local. Next step is owner review of the findings. Any further execution requires separate authorization.

## Experiment 02 V2 · offline implementation complete, awaiting live approval

The [V2 plan](../experiments/catalog_scope_v2/README.md) freezes all 216
requests, including the revised N03 and N05 and all six capability cases.
The 12 controls, 18 primary scenarios and six secondary scenarios have
separate reports. Final conservative reserve $0.33637350; proposed cap
$0.36. Starting revision `9cb5f7c`. All 193 offline tests and both Ruff
checks passed. Next decision is separate owner approval of this exact
manifest, model, request count and cap. No live execution has occurred.

## Experiment 02 V2 · scenario design awaiting owner review

The [design and complete 24-scenario review packet](experiment02_v2_design.md)
keeps the 12 original scenarios as a distinct control group. It proposes
18 common-task challenges and six optional capability cases, two paired
layouts per catalog. The proposed primary-plus-controls scope is 180
requests; including the optional block would bring the total to 216.
No V2 fixtures, implementation, live manifest or model calls were created.
The next decision is approval or revision of the actual prompts, keys,
catalog eligibility and scope. Live approval would be separate.
Starting verified revision: `268f41d`. [Design checks](verification.md)

## Experiment 02 · approved live run complete and closed

Executed the frozen digest once at approved revision `92a8ae98566a97c1646d18f9021c753c68b255f6`.
All 36 requests completed sequentially with zero retries or tool execution.
Each catalog scored 12/12. Estimated total API cost was $0.0024521.
The [findings](experiment02_live_findings.md) give the paired scenario
outcomes, observed latency, tokens, costs, recommendation and receipt hashes.
Historical development records and raw live receipts are preserved.
All 190 offline tests and both Ruff checks passed. Stop for owner review.
No further calls, retries or expansion are authorized.

## Experiment 02 · offline implementation complete, live approval pending

Added the `catalog_scope` experiment and its [frozen live proposal](../experiments/catalog_scope/README.md).
Twelve authored freight-desk scenarios (eight calls, four no-calls) are paired
across 5, 10 and 20 tools. One seeded order, 36 requests, 1,024 output tokens
each, $0.05571150 conservative reserve, $0.07 proposed estimated-spend cap.
The experiment uses the shared runner, summaries, immutable storage, budget
checks and Responses adapter. The exact-wire-path check uses local SDK mock
transport. No paid calls, external dataset, or new entity-matching work.

Starting verified revision: `54bbc8f`. The [case-study outline](portfolio/tool-catalog-outline.md)
leaves model findings open. Next decision is owner review of the canonical
manifest digest, model/settings, request limit and cap. Only after explicit
approval may the one-shot dispatcher be used. [Verification](verification.md)

## Recruiter-facing presentation ready for owner review

Revised the [case study](portfolio/entity-matching.md) with three headline
metrics, an accessible architecture diagram, a CNPq decision trace, a
sourced contribution statement and the four pilot replay rows. The proposed
human correction review is separate from both the implemented evaluation
and the completed development-label review. Added a [website handoff](portfolio/entity-matching-handoff.md)
and expanded the [reusable page outline](portfolio/study-format.md).
Starting revision was `24f286c`. All 173 offline tests and both Ruff checks
passed. The materials are ready for editorial review before website integration.

## Portfolio pivot · Phase 3G stopped after feasibility

The owner retired both the 40-family independent review and the proposed
200-family holdout. The first review wave alone was estimated at 18–32
person-hours, disproportionate to the goal of demonstrating an applied
architecture decision. The feasibility assessment at `d0740a3` stands as
completed work. Independent adjudication and holdout evaluation did not take
place. The proposals and next steps in earlier entries are historical.

Closed the [wave-1 preparation draft PR #1](https://github.com/chase-sinclair/ai-evaluation-lab/pull/1)
without merging. Its preparation branch and commit `1455060` retain the
templates and review history. No further review wave or model run is planned.

Published the [entity-matching case study](portfolio/entity-matching.md) and
a [future study format and portfolio placement recommendation](portfolio/study-format.md).
The README points readers to the case study first. The next editorial step
is to decide where to feature it on the portfolio website. This checkpoint
changes documentation only. [Offline verification](verification.md)

## Phase 3G — independent holdout feasibility and preregistration

At verified starting revision `aea5a5ab55d70ebabac7223e586923cdc1eccd4a`,
reconstructed the remaining Crossref population from the two pinned local sources.
The 579-row quarantine and supplemental review-cited IDs leave a screened frame
of 416 positive and 335 source-empty families. No family was recruited or
independently adjudicated in this phase. The 150/50 target is conditional.
[Feasibility and aggregate audit](phase3g_holdout_feasibility.md) ·
[Sampling manifest](phase3g_sampling_manifest.json) ·
[Reviewer workflow](phase3g_reviewer_workflow.md) · [Preregistration](phase3g_protocol.md)

Next decision is whether to authorize a blinded 20+20 feasibility review.
Keep large-scale review and any later spend behind separate decisions. The
25% paired contrast needs only the two lists' symmetric difference; obtaining
absolute quality and costs for both requires their union. A small effect may
remain unresolved at 200 families. No dispatch, acquisition, label change or
holdout ranking occurred. The offline checks are recorded in verification.

## Phase 3F — offline escalation analysis complete

Audited all 38 development decisions against the frozen baseline from commit
`019caffe3ba6251210b49156a0e568534cc8bd63`. Five of six errors were correctable
with the offered actions. Frozen distance reached four by slot nine. Margin reached
three by slot nine and five by slot 19. CNPq accounted for the extra opportunity
at slot 19. The other 34 queries still have no live predictions.
[Analysis and holdout proposal](phase3f_escalation_analysis.md) · [38-query appendix](phase3f_allocation_audit.md)

Added a read-only audit script and two offline tests. The pinned source rebuild,
171 tests, lint and format passed. Phase 3E records and pilot report matched
their published hashes. No live calls or runtime policy changes. Next step is
owner review of the proposed comparison, followed, if accepted, by a separate
holdout sampling/adjudication and preregistration milestone before any spending.

## Phase 3E — authorized live prefix completed

Executed the frozen four-query prefix once at revision 1369906. The pricing
and spending preflight, human review, body hashes and one-shot checks passed.
Three correct links and one correct abstention. Replay accuracy was 3/4 at
0%, 25% and 50%, and 4/4 at 100%. Usage-priced estimate $0.0002111. The
[findings](phase3e_live_findings.md) give each query, cost and policy comparison.
All receipts remain local. Stop for owner review. Any further requests require
separate authorization and a protocol accounting for the four existing records.

## Phase 3E — human review validated, ready for owner approval

Chase Sinclair completed a human-conducted review with AI-assisted research.
All eight full-registry decisions and all eight offered-set decisions agree
with the freeze. The local receipt passed the existing validator after the reviewer
confirmed the Q01 date. The cohort has 38 queries. The next step is explicit
owner authorization for the four-request prefix under the $0.005 cap.
The [readiness report](phase3e_readiness.md) contains the exact command and protocol.

## Earlier Phase 3E checkpoint — dispatch verified offline

The [reviewer worksheet](review/funder_identity.md) covers the eight pending
queries and separates full ROR v2.6 identity from candidate coverage. No human
decisions were supplied. The provisional development cohort has 38 queries,
48 nominations and ten documented exclusions. Baseline correct decisions by
group are 18/18 registry forms, 8/12 variants and 6/8 provisional no-matches.

The [pilot and exact command](phase3e_readiness.md) propose four queries in the
original frozen order. The 1,024-output cap gives a $0.00354375 reserve against
$0.005 for this prefix. The revised 38-request planning reserve is $0.03398625
against $0.05. Both freezes are reproducible. Implementation commit
8b211ae0651f44bcaa1efec121a81a714fed694c passed 169 offline tests and
[the GitHub Actions checks](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/42089244990).

Next: obtain one documented human development review of all eight queries.
Any changed answer or unresolved case requires a versioned cohort, calibration
and complete refreeze. Then seek explicit owner approval for the four calls.
Paid requests and held-out evaluations in this phase: zero.

## Phase 3D — offline resolution implemented, human review pending

The [Crossref experiment](phase3d_crossref_resolution.md) freezes 48 nominations,
including 10 documented exclusions. The development diagnostic uses 30
source-supported singletons and eight pending empty labels. Independent
no-match adjudications completed: zero. The requested 36/12 reviewed cohort
remains open. Retain all 48 nominations and their families on the development side.

The entity-matching module now supports active-registry lexical retrieval,
an abstaining top-one baseline, immutable shared-runner acquisition and four
paired replay policies. Recall@5 was 29/30. On the provisional calibration
set the baseline scored 32/38 correct and asserted-link F1 was .881.
The complete 38-body proposal reserves $0.09235425 against $0.15.
Paid requests and held-out evaluations this phase: zero.

Verified locally with 149 offline tests, lint, format, source reconstruction,
the original Phase 3C receipt and the mock end-to-end run. Implementation
commit 40f58320ec8b93c3754bdc765a12e4e235cebfb8
[passed GitHub Actions](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/42038565105).
The next step is for two independent reviewers to use the blinded worksheet.
Resolve disputes, version any changed cohort, then review the exact cache-aware
dispatch and spending guard before requesting separate live authorization.

## Phase 3C — Crossref audit complete, experiment pending owner review

The [formulation comparison](phase3c_crossref_feasibility.md) recommends direct
name-to-ROR resolution with abstention. The [24-pair review](audits/phase3c/review.md)
contains 12 same-ID and 12 similar different-ID proposals from 48 deposited
names and 36 organizations. AI-assisted review provisionally retained 4 and 11,
respectively. Independent human adjudications completed: zero. All candidates
and overlapping families are development-exposed, including the exclusions.

Files include the pinned evidence packet, source reconstruction script and
offline receipt test. Locked offline sync, full reconstruction, 144 tests and
Ruff passed locally. Audit commit e4aad76cf311d14274bb7f158c0f1affd74768b4
[passed CI on Python 3.12 and 3.13](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41967615964).
Next owner decision covers formulation B and a bounded offline development
protocol. Candidate retrieval, independent label review, held-out family counts
and a separate budget approval remain open. Paid calls this phase: zero.
The WDC implementation is paused and the substantive BFCL study is deferred.

## Phase 3B — WDC paused; dataset decision awaits owner review

The substantive BFCL tool-selection study is **deferred**, not completed. Its
four-case probe was not run. Prior phase notes below are historical.

Preserved the local WDC validation baseline, 180-pair metadata receipt, frozen
but unauthorized pilot proposal, and the existing authored runner/replay example
in experiments/entity_matching. No raw records in Git, paid calls, or held-out
evaluation. WDC external transmission rights remain unresolved. See the
[checkpoint and baseline measurements](entity_matching_checkpoint.md).

[Dataset decision](entity_matching_dataset_decision.md): recommend Crossref's
CC0 manually ROR-labeled deposited funder names over registry-only aliases or
OpenAlex machine-linked affiliations. 220 organizations have two or more
normalized variants after initial screening. No new experiment or pairs built.
Next: owner review of the source, organization-identity definition and bounded
24-pair offline audit; independent reviewers, protocol freeze and separate
approval would precede any model calls. No further WDC work is scheduled.

Local verification: 143 offline tests, Ruff lint/format and full WDC receipt
reconstruction passed. Verified implementation: 230a2547127933654ffed7f4c8edddb8dfcf31a2;
[GitHub Actions passed on Python 3.12 and 3.13](https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41965569494).

## Phase 3A — complete, pushed and CI verified

Audited exactly 40 new BFCL multiple records (57–99 except previously reviewed
76/81/93), preserving source schemas/keys/URLs/revision/hashes with Apache-2.0
attribution. All are development-exposed, with no held-out selection. Counts:
12 provisionally label-eligible records, 11 eligible families, six business-function
domains, 28 exclusions and zero no-call cases. Review is AI-assisted; independent
human reviews: zero. The original 12-case/120-case plans are not supported by this pool.

Constructed source-only catalogs for all 12 label-eligible cases (3–19 tools).
None supports 30 tools or the old 15/30 near/adjacent quotas. Only three have enough
tools for the old five-tool quota. Proposed replacement: four development cases
57/86/87/90 at 3/5 tools, eight requests, descriptive only, with unchanged native
tools and two added adjacent functions. Broader enterprise conclusions are a no-go.
Future held-out target is conditionally 24 untouched families (18 positive/6 native
no-call), subject to a separate audit; availability is not established.

Cache policy proposal: explicitly request implicit 30m caching with no explicit
breakpoints. Keep reported-usage estimates, policy-based estimates and conservative
reserves separate; absent lifetime detail stays unknown. Offline calculator/tests
validate actual-body hashes, byte limits, tier/TTL/counter/output violations and
SDK serialization. It has no network calls and is not connected to the live runner.
Existing engine/adapter, smoke artifacts, old grades and frozen requests are unchanged.

Verification: 136 offline tests passed; Ruff lint/format (58 files), locked offline
sync, source-cache audit reproduction, frozen 54-request check and four smoke hash
comparisons passed. Source refetch was bounded to two small category files; the
cache-added final newline was explicitly reconciled and exact upstream hashes kept.
No additional candidate records were semantically reviewed, no paid calls, no
full experiment/held-out implementation, and no raw results or credentials added.

Files: docs/audits/phase3a (source evidence, review ledger, catalog samples, summary,
license/notices); phase3a_feasibility.md and phase3a_cache_policy.md; two offline
scripts, test_phase3a.py, README/design links, progress and verification.
Latest CI-verified audit delivery: 5fb68f331134d7aeeb04ae8c04559c51ee91329d.
GitHub Actions passed on Python 3.12 and 3.13 (locked install, offline tests, Ruff):
https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41933167093
This documentation-only checkpoint records the verified result. Work is STOPPED
for owner review; no further implementation or execution is authorized.
Next approval gates: reduced design/scope; independent human review and another
bounded source audit; prospective accounting assumptions; minimal future integration;
then frozen requests/settings/prices and explicit spending approval. Proposed
eight-request reserve $0.032896, spending cap $0.05; no execution is authorized.

## Phase 2.6 — complete, pushed and CI verified

Workstream A is complete: cache-aware usage partitions and component pricing,
source/version/tier/lifetime metadata, unknown-cost stopping, conservative cache
reserves, and prospective BFCL schema/selection/exact diagnostics. Strict primary
grader 0.2.1 and answer keys remain unchanged; diagnostics are separately versioned.
Legacy pricing serialization preserves frozen configuration/request hashes.

Workstream B is documentation-only: docs/phase3_research_design.md proposes paired
5/15/30-tool business cases, a 12-case / 36-request development pilot, and a separate
120-case held-out study. Pinned BFCL examples, API-Bank dialogue/checkers and current
Sierra evaluation rules were inspected. Eligibility yield and gold uniqueness are
explicit feasibility gates. No new dataset or experiment was implemented.

Verification: locked offline sync (36 packages), 114 offline tests, Ruff lint/format
(52 files), frozen 54-request manifest check and diff checks passed. Existing 388
official-checker decisions still pass. All four original smoke artifact hashes
match the before-edit snapshot; no smoke regrading or rewriting occurred. No paid
calls, 54-request execution, new raw results, credentials or external data commits.

Files: contracts, budgets, adapter, runner, summary, BFCL diagnostic wrapper;
cache/diagnostic tests and explicit cache counters in the fake smoke transport;
README, hardening/design documents, progress and verification.

Official docs distinguish maximum 24h retention from minimum write lifetime.
No 24h price is inferred. Missing lifetime breakdown remains unknown, so a future
response matching the smoke telemetry would stop further calls. See
docs/phase2_6_hardening.md for the accounting boundary and preservation hashes.

Latest CI-verified implementation: 991c963d9c57ef30c66dd0a30bc30757dc508b8b.
CI passed on Python 3.12 and 3.13, including locked install, offline tests and Ruff:
https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41918593399
This documentation-only checkpoint records that result. Work is STOPPED for owner
review. Next work needs approval of the Phase 3
design, bounded source/label audit and redistribution, independent reviewers and
split custodian, then exact frozen requests/settings/prices and an accounting policy
before a separately approved pilot (proposed $0.35 / 36-request cap). Held-out
implementation/execution and all further paid calls remain unauthorized.

## Previous checkpoint — approved smoke findings

Current status: the explicitly approved Phase 2.5 smoke was executed once; stopped
after all six requests. No further execution authorized. See docs/bfcl_smoke_findings.md.

Run bfcl-smoke-v1 used clean commit ca06c7c428dc47e2588c8d4b2d8b92bb84f09e68.
Readiness and spending preflight passed immediately before execution. All six API
responses completed, returned gpt-6-luna and supplied usage. Frozen grades: 4 passes,
2 invalid outputs (integration interval integers rejected by BFCL float-list rule).
All emitted calls were offered and passed JSON Schema; no parsing/schema rejection,
provider error or incomplete output. Raw artifacts remain ignored and unchanged.

Usage: 5784 input / 226 output tokens, including 63 reasoning tokens; 4599 cache-write
tokens. Stored estimate $0.0006914 omits cache-write premium; short-cache rate
scenario $0.000806375. All raw responses report unrequested 24h cache retention;
its applicable price and actual invoice are unverified. Integration transport succeeded;
full validation is qualified by the grading mismatch and cost-accounting omission.

All six responses reviewed individually; hashes/order/membership/schema/regrades and
cost arithmetic verified offline. Documentation only is being updated and delivered.
Post-run checks: 85 tests passed; Ruff lint/format (47 files) and diff checks passed.
Findings delivery commit: 016e2b006dafa6ee89cba4cdcf77234051ebfda7.
CI passed: https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41904991694
A documentation-only follow-up records this verified result. Work is STOPPED for
owner review; no pending implementation or live execution is being pursued.
No retries, substitutions, purchases, full pilot or held-out run.
Any fixes to grading diagnostics or usage pricing require separate review before
more spending; do not retroactively alter this run's grades or delete its directory.

## Previous checkpoint — preparation and approval boundary

Current phase: Phase 2.5 live integration preparation complete, pushed and CI verified.
**No paid requests executed or approved. Await explicit owner approval.**

Completed: request-aware grading (BFCL 0.2.1) rejects unoffered tools; generic grading
context passed by the runner; exact validated trial-order option preserves the frozen
six-row order. Six-request configuration, offline preflight, fixed run ID/replay guard,
explicit standard service tier and pinned OpenAI endpoint. Fresh audit of all six
questions/schemas/keys/optional fields/distractors/hashes is in docs/bfcl_smoke_audit.md.

Frozen dataset, 54-request manifest, source locks and original configuration unchanged.
Current run metadata records new source/grader versions separately. No new experiment,
frontend, held-out dataset or hypothesis/design change. Grader retains BFCL numeric-list
and string-normalization limitations, documented in the audit.

Verification so far: 85 offline tests pass, including 388 retained checker comparisons,
six-request SDK fake transport, per-request invalid-vs-task-failure reporting, frozen
ordering, replay prevention, drift rejection and preflight with zero provider calls.
Spending preflight: 6 requests, 43,740 estimated input tokens, 24,576 output ceiling;
$0.016662 standard / $0.0177555 cache-write estimate, below $0.05.
Model/prices rechecked in official documentation November 4; account access untested.

Files: runner/registry grading context; Responses payload helper/standard tier;
BFCL integration/grader/prepare updates; smoke_bfcl.py, bfcl_smoke.yaml,
bfcl/smoke_readiness.json; context/smoke tests; audit/proposal/extension/verification docs.
Latest CI-verified implementation: dcc2203f183031c71906bcd25726007dd1605674.
CI: https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41869541258
Both Python 3.12 and 3.13 passed locked installation, offline pytest and Ruff checks.
A following documentation-only checkpoint records this evidence.
Final local checks passed: locked offline sync (36 packages), 85 tests, Ruff lint/format
(47 files), frozen 54-request check, six-request spending preflight and diff whitespace.
Next: wait for explicit owner approval of the six-call protocol in docs/bfcl_smoke_audit.md.
No preparation blockers remain; account access/server acceptance remain untested live risks.
After approval only: `py -3.13 -m uv run --offline python -m experiments.tool_selection.smoke_bfcl --live`.
This would make paid calls despite uv's dependency-offline flag. Do not execute on
continuation alone; do not delete results/bfcl-smoke-v1 to retry a failed attempt.

## Previous accepted checkpoint — Phase 2

Current phase: Phase 2 preparation complete; implementation pushed and GitHub Actions passed.

Completed: pinned bounded BFCL importer; 18 audited development cases (14 positive,
4 no-call); schema/name conversion; deterministic subset grader; 388 decisions from
the pinned official checker; complete 54-request offline manifest; source-based
research-design assessment; six-request GPT-6 Luna smoke proposal at a $0.05 cap.
No model execution or large archives. Existing shared engine/provider interfaces and
default authored fixture remain intact. Cases 5 and 14 excluded for ambiguity.

Files: experiment-local bfcl_data/grader/integration/conformance/prepare modules,
bfcl_development.yaml and bfcl artifacts/license/attribution; tests/test_bfcl.py;
docs/bfcl_phase2_design.md, docs/bfcl_smoke_test.md, protocol/experiment README updates.

Final local tests: 74 passed, Ruff lint/format (44 files) passed, locked offline sync
passed, frozen 54-request manifest reproduced, raw-source reimport and all 388 official
checker decisions regenerated exactly. GitHub Actions passed on Python 3.12 and 3.13,
including locked install, offline pytest, Ruff lint and formatting. Raw source
hashes were independently checked against bounded raw upstream responses; preserved
original EOF bytes rather than connector-added final newlines. Final manifest was
checked after formatting. Cached sources and raw results remain ignored.

Latest CI-verified implementation: `b4fbecd199426ca7c4fae374d58ca474236edab1`.
CI evidence: https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41765877967
The following documentation checkpoint records that result; no implementation changes.
No Phase 2 preparation blockers remain. Next: owner review of docs/bfcl_phase2_design.md
and docs/bfcl_smoke_test.md. Do not start paid execution on continuation alone.
Live gates: owner approval of six frozen requests, model alias/default settings,
dated prices and $0.05 cap; activate only the approved six-request invocation and
recheck hashes/budget/account availability before any paid request. The full 54-request
configuration has a zero live budget. Held-out study needs a separate audited protocol.

## Previous accepted checkpoint — Phase 1.5

Phase 1.5 complete; local checks and GitHub Actions passed.

Completed: per-condition reporting, case-paired descriptive comparisons, text/tool-call
normalization, SDK transport tests, offline CI matrix, pinned BFCL pilot methodology.
Preserved shared runner/experiment isolation, sequential execution, live opt-in, budgets,
immutable records and raw output. No frontend/additional experiment or paid calls.

Files: summary, runner, CLI, contracts, providers; comparison/adapter tests;
`.github/workflows/ci.yml`; README; comparative reporting, BFCL protocol and verification docs.
Local checks: 54 pytest tests pass; Ruff lint/format and diff checks pass.
Latest CI-verified implementation checkpoint: `1fc165911f190c989f7ff38fabb2b059000641d6`.
GitHub Actions: https://github.com/chase-sinclair/ai-evaluation-lab/actions/runs/41729343742
Both Python 3.12 and 3.13 jobs passed locked installation, pytest, Ruff lint and format checks.

Next: owner review of docs/bfcl_pilot_protocol.md; after approval implement the bounded
importer and grader compatibility checks, freeze rendered requests, and recheck the budget.
No live execution before owner approval. No Phase 1.5 implementation blockers remain.
Pilot blockers: exact model/prices, case ambiguities, importer/checker compatibility,
rendered 60-request review, source handling and spending/request ceiling approval.

Decisions: preserve aggregate keys; compare equal-weight case means, not independent
repetitions; disclose incomplete pairs and unknown costs. BFCL development subset is
purposeful and correlated, with easy business-record distractors; no official benchmark
comparability or model-performance claims.
