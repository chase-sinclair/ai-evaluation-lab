# Redwood Industrial expense facts

Every expense claim is one purchase on one receipt. These definitions say how to read a
claim. They are the same for every reviewer and every system.

## Category

Exactly one of:

- `meal`: food and drink at a restaurant, café or bar.
- `lodging`: a hotel folio.
- `airfare`: an airline ticket.
- `ground_transport`: taxi, rideshare, train or car service.
- `equipment`: hardware bought for use at a company office.
- `software`: software licences and subscriptions.
- `home_office`: furniture or equipment the employee bought for working from home.
- `other`: anything else.

## Currency and amounts

`currency` is the currency printed on the receipt: `USD`, `EUR`, `GBP`, `CAD` or `JPY`.
Record every amount exactly as printed, in that currency, with no conversion.

## Expense date

The date on the receipt, written `YYYY-MM-DD`. For lodging it is the check-out date. For
airfare it is the date the ticket was issued.

## Receipt type

- `itemized`: the receipt lists what was bought, line by line, with prices. Airline
  e-ticket receipts and hotel folios that list each charge are itemized.
- `summary_only`: the document shows only totals, such as a card terminal slip or a taxi
  receipt with one fare amount.
- `missing`: there is no receipt and the amounts come from the employee's note.

## Line items

One line item per purchased line, excluding tax and tip. Each has a description, a kind,
an amount and a personal flag.

Kinds:

- `food`: food and non-alcoholic drinks.
- `alcohol`: beer, wine, spirits, cocktails, sake, cider and any other alcoholic drink,
  whatever the menu calls it.
- `room`: one night's room charge. Record one `room` item per night.
- `room_tax`: tax or levy charged on a night's room. Record one per charge as printed.
- `fare`: an airline, taxi, rideshare, train or car-service fare, including any fees or
  surcharges printed as part of the fare.
- `goods`: hardware, furniture, software and other products.
- `other`: anything else, such as parking, laundry, minibar, in-room movies, spa services
  or merchandise.

`personal` is `true` for anything that is not for company business:

- in-room movies, minibar, spa and gym services, souvenirs and gifts for family;
- goods the employee says are for family, friends or their own personal use rather than
  for work, and food taken home;
- every charge for a lodging night the employee stays for personal reasons, including that
  night's room tax.

Everything else is `false`. A meal, lodging night or trip during business travel is not
personal because the employee ate, stayed or travelled alone. Alcohol consumed at a business
meal is not personal.

If the receipt does not itemize purchases, record one line item for everything except
tax and tip, with the kind that best describes the purchase (`food` for a meal).

## Tax and tip

`tax` is sales tax, VAT, HST or consumption tax that the receipt adds as a separate
charge. Tax already included in printed prices stays in those prices, and `tax` is
`0.00`. Taxes on hotel rooms are `room_tax` line items, not `tax`.

`tip` is any gratuity, tip or service charge. Use `0.00` when there is none.

## Meal facts

For meals only, otherwise `null`:

- `attendee_count`: everyone who ate, including the employee.
- `external_attendee_count`: attendees who do not work for Redwood Industrial, such as
  clients, suppliers or candidates.

## Airfare facts

For airfare only, otherwise `null`:

- `cabin_class`: `economy`, `premium_economy` or `business`. First class counts as
  `business`.
- `flight_hours`: the scheduled duration of the longest flight on the ticket, in decimal
  hours. For example, 6 h 15 min is `6.25`.
