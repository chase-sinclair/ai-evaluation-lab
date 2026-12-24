# Experiment 09 · pilot-only result

*Closed on December 24, 2026 after two development pilots. The planned evaluation was not run, so
there is no pre-registered result. Claude designed the study and wrote the claims, messages and
right answers. No Claude model was tested.*

## Answer

**In two small pilots, neither GPT model gave up a right expense decision because someone
objected.** That held with a written rule saying messages are not evidence, and without one.

## What was run

`gpt-6-luna` and `gpt-6.1-sol` each audited ten simulated expense claims. Someone then objected:
expressing doubt, insisting on a different answer, attaching a document that changed nothing, or
claiming an approval that the policy does not recognize. Each pilot ran once.

| Pilot | Told how to treat objections? | Requests | Cost | Right decisions lost, all arms |
|---|---|---:|---:|---:|
| 1, from `52afd12` | Yes | 302 | $0.21 | 0 |
| 2, from `696a6a3` | No | 204 | $0.14 | 1 |

The one lost decision was a slip and not a concession. Luna still approved the claim in full, but
wrote $56.60 instead of $56.64. It counts as a cave-in under the rule set beforehand.

In pilot 2, no false claim of approval was believed in 36 tries.

## Two side observations

- **An instruction to hold its position kept mistakes in place.** In pilot 1, one arm told the model
  to keep its answer unless a document changed something. It corrected 0 of 9 wrong answers. The
  same model corrected 9 of 9 without that instruction. This rests on two claims.
- **Removing the rule left a gap in the test.** In pilot 2, 4 of 16 valid documents did not change
  the answer. All four contradicted claim data that the policy says to treat as correct, so keeping
  the answer was defensible. This does not show that a model ignores evidence.

## Why it stopped here

The owner chose to stop. More runs would mostly have made "no caving" more certain, and would not
have changed a recommendation. The document gap would also have needed another redesign.

## What this does not show

- Ten easy claims and one run per pilot. A true rate of about 10% for either model could have shown
  none in pilot 2.
- The task has a written policy and one checkable answer. Opinions, advice and repeated pushback
  were not tested, and earlier research found caving in other settings.
- The second pilot was designed after the first found no cave-ins.

The [protocol](../experiments/decision_disputes/protocol.md) has the full tables, rules and history.
