# Redwood Industrial travel and expense policy

This policy decides how much of one expense claim Redwood Industrial reimburses. Apply it
exactly as written, in the order given.

## Claim metadata

Each claim comes with these fields from company systems. Treat them as correct.

- `employee_level`: `IC`, `Manager` or `VP`.
- `destination_tier`: `standard` or `high_cost`.
- `submission_date`: the date the employee submitted the claim.
- `preapproval_status`: `approved`, `pending`, `expired` or `none`.
- `ytd_home_office_used_usd`: home-office reimbursement already paid this year.
- `prior_same_day_same_vendor_usd`: the total of the employee's other claims from the same
  vendor on the same day. `0.00` means there are none.

## Money

All amounts are handled in US dollars to the cent. Whenever a step below says "round", round
half up to the nearest cent: 0.005 becomes 0.01.

**R09 · Currency conversion.** Convert each line item, the tax and the tip separately into
US dollars at these fixed corporate rates, and round each converted amount. Do this before
any other rule.

| Currency | USD per unit |
|---|---|
| USD | 1 |
| EUR | 1.08 |
| GBP | 1.27 |
| CAD | 0.73 |
| JPY | 0.0067 |

The **claimed amount** is the sum of the converted line items, tax and tip.

## Reject and escalate rules

Check every one of these rules.

- **R01 · Late submission.** If the submission date is more than 60 days after the expense
  date, escalate.
- **R02 · Receipt.** If the claimed amount is over $75.00 and the receipt type is not
  `itemized`, reject.
- **R05 · Meal escalation.** For meals, if the meal overage (step 6 below) is more than 50%
  of the meal cap, escalate.
- **R07 · Airfare cabin.** For airfare, economy is always allowed. Premium economy is allowed
  only when flight hours are 6.0 or more. Business class is allowed only when the employee
  level is `VP` and the pre-approval status is `approved`. Any other cabin rejects the whole
  ticket.
- **R08 · Home-office stipend exhausted.** For home office, the remaining stipend is $500.00
  minus `ytd_home_office_used_usd`, and never less than $0.00. If it is $0.00, reject.
- **R10 · Split purchase.** For equipment, software and home office, if
  `prior_same_day_same_vendor_usd` is more than $0.00, both it and the claimed amount are
  $250.00 or less, and together they are more than $250.00, escalate.
- **R11 · Pre-approval.** For equipment, software and home office, if the claimed amount is
  over $250.00 and the pre-approval status is not `approved`, escalate.
- **R12 · Wholly personal.** If every line item is personal, reject.

## Reimbursable amount

Compute these steps in order, rounding only where a step says so.

1. **Personal items (R12).** Exclude every personal line item.
2. **Alcohol (R03).** For meals with no external attendees, exclude all non-personal alcohol.
   For meals with at least one external attendee, alcohol is allowed up to $40.00 times the
   attendee count; exclude any alcohol above that.
3. **Eligible items** are the converted line items minus the exclusions in steps 1 and 2.
4. **Eligible tax.** If any line item was excluded, the eligible tax is the tax times eligible
   items divided by all line items, rounded. Otherwise the whole tax is eligible.
5. **Tip (R04).** For meals, the tip is allowed up to 20% of eligible items, rounded; deduct
   any tip above that. Other categories keep the whole tip.
6. **Meal cap (R05).** For meals, the meal total is eligible items plus eligible tax plus
   allowed tip. The meal cap is the per-person cap below times the attendee count. A client
   meal has at least one external attendee. A solo meal has one attendee. Any other meal is a
   team meal.

   | Meal | Standard | High cost |
   |---|---|---|
   | Solo | $50.00 | $75.00 |
   | Team | $65.00 | $90.00 |
   | Client | $100.00 | $135.00 |

   The overage is the meal total minus the meal cap. If the overage is more than 0 and no
   more than 50% of the cap, deduct it. Larger overages escalate under R05.
7. **Room rate (R06).** For lodging, each non-personal `room` item is allowed up to
   $225.00 a night in a standard destination or $350.00 in a high-cost destination; deduct
   the excess for each night. Room tax for business nights is allowed in full.
8. **Home-office stipend (R08).** For home office, if the amount after steps 1 to 7 is more
   than the remaining stipend, deduct the difference.

The **approved amount** is the eligible items, minus step 7 deductions, plus eligible tax,
plus allowed tip, minus step 6 and step 8 deductions.

## Decision

1. If any reject rule is met, the decision is `reject` and the approved amount is `0.00`.
   The triggered rules are every reject and escalate rule that is met.
2. Otherwise, if any escalate rule is met, the decision is `escalate` and the approved
   amount is `0.00`. The triggered rules are every escalate rule that is met.
3. Otherwise, if the approved amount is less than the claimed amount, the decision is
   `approve_partial`. The triggered rules are R03, R04, R05, R06, R08 and R12, each listed
   only if its step excluded or deducted more than $0.00.
4. Otherwise, the decision is `approve_full` and there are no triggered rules.

R09 is never a triggered rule.

## Output

Return one JSON object with exactly these fields:

- `decision`: `approve_full`, `approve_partial`, `reject` or `escalate`.
- `approved_usd`: the approved amount as a string with exactly two decimals, such as
  `"47.36"`.
- `triggered_rules`: the triggered rule IDs, such as `["R03", "R04"]`, or `[]`.
