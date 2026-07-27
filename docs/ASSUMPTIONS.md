# Assumptions & Reverse-Engineering Notes

This document records every place where the original workbook's behaviour
was ambiguous, inconsistent, or required a judgement call to translate into
working software.

## 1. Concession revenue is an *estimate*, not real data

The source data has no concession/F&B point-of-sale figures. The workbook
estimates concession revenue as **28% of ticket revenue** (see
`Executive_Summary!F11`: "F&B POS – 28% of ticket rev"). This is preserved
as a configurable ratio (`CONCESSION_REVENUE_RATIO`, default `0.28`) rather
than hard-coded, so it can be tuned per venue without a code change.

## 2. Executive Summary "Variance" column is mislabeled

`Executive_Summary!E8` is labelled "Var $" for the **revenue** row but its
formula (`=IFERROR(C7-D7,0)`) actually subtracts **ticket count** cells
(`C7`/`D7` = Total Tickets Sold, not revenue), which produces a
meaningless number for a dollar-variance column. This service computes the
variance the label actually promises:

```
revenue_variance = total_box_office_revenue - total_budgeted_revenue
```

## 3. Scenario Model target gross-profit formula bug

The `Scenario_Model` sheet computes:

```
C22 (Gross Profit – Current) = C17 + C20 - C21 - C12
                              = BoxOfficeCurrent + (BoxOfficeCurrent * concessionRatio)
                                - (BoxOfficeCurrent * filmHireRatio) - FixedCosts

C23 (Gross Profit – Target)  = C18 + C16*C11 - C18*C13 - C12
                              = BoxOfficeTarget + (TicketCountTarget * concessionRatio)
                                - (BoxOfficeTarget * filmHireRatio) - FixedCosts
```

`C23` multiplies a **ticket count** (`C16`) by the concession ratio instead
of the **target box-office revenue** (`C18`), unlike `C22`'s
revenue-based approach for the current scenario. Because ticket counts
(hundreds of thousands) and dollar revenue are on wildly different scales,
this bug makes the workbook's "Target" gross profit ($2,542,681)
*lower* than its "Current" gross profit ($3,834,672) — even though the
target scenario assumes **higher** occupancy and should generate **more**
profit, not less.

**This project fixes the bug** by using the same revenue-based formula for
both scenarios:

```python
concession_target = box_office_target * concession_revenue_ratio
gross_profit_target = box_office_target + concession_target - film_hire_target - fixed_costs
```

With the fix, target gross profit ($4,656,250) is correctly higher than
current gross profit ($3,834,672), consistent with the scenario's own
assumption that occupancy improves. The original (buggy) numbers are kept
here for traceability; see `backend/tests/test_scenario_service.py` for a
regression test that pins the corrected values.

## 4. Screen capacity treated as fixed per screen, but stored per-row

Every screening in `Screening_Log` for a given screen name always has the
same `Seat Capacity`, so screens have a genuinely fixed capacity in this
dataset. The database models this with a `Screen.seat_capacity` column,
but the `Screening` table also stores its own `seat_capacity` (as the
spreadsheet does per-row) to allow for capacity changes over time (e.g. a
screen being reconfigured) without rewriting history.

## 5. "TOTAL/AVG" summary row excluded from source data

The last row of `Screening_Log` (`A122`) is a pre-computed totals/average
row, not a real screening. It is excluded from the seed data and from all
aggregation logic — totals and averages are always computed live from the
individual screening rows instead.

## 6. Genre and Screen normalisation

The spreadsheet repeats genre and screen names as free text on every row.
This project normalises them into `Genre` and `Screen` lookup tables
(see `docs/ER_DIAGRAM.md`), which is standard relational design practice
and prevents typos/inconsistent naming from silently splitting a genre or
screen into two different "buckets" in reports.

## 7. Best Performing Genre — tie-breaking

`Executive_Summary!C12` uses `INDEX/MATCH` against `MAX(Gross Revenue)`,
which returns the **genre of the single highest-grossing screening**, not
necessarily the genre with the highest **total** revenue across all its
screenings. This project preserves that exact behaviour (highest single
screening) for parity with the original sheet, since that is what the
formula literally computes. If a genre-total ranking is desired instead,
it can be derived client-side from the `/analytics/genre-monthly` endpoint
by summing `gross_revenue` per genre.

## 8. Membership count is a screening count, not a unique-member count

`Executive_Summary!C13` (`COUNTIF(Customer Type, "Member")`) counts
**screenings whose customer type is "Member"**, not unique members. There
is no member ID in the source data, so a unique-member count is not
derivable. This project's `membership_screenings_count` field is named to
make that scope explicit.
