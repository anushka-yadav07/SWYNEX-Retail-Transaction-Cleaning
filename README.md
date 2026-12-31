# SWYNEX Task 1: Clean transaction records

Retail profitability practice project. **All data is synthetic** (supplied by SWYNEX); no real customers.

## Run
Python 3, no extra packages (tested on Python 3.13.18).

    python clean.py data/retail-sales-raw.csv output
    python run_tests.py

## Workflow
raw CSV (never edited) -> remove exact duplicates -> trim and title-case category -> quarantine invalid rows -> clean CSV + logs

## Result
| Step | Rows |
|---|---|
| Input | 525 |
| Exact duplicates removed (first copy kept) | 25 |
| Quarantined | 17 |
| Accepted | 483 |

- 525 = 25 + 17 + 483
- Quarantine: 10 invalid dates, 8 missing unit_price (1 row has both)
- 8 category labels standardised (trailing space, lowercase)
- Gross revenue, quantity x unit_price, accepted non-returned rows: 699180
- 39 accepted rows are returns; they stay in the clean file but are excluded from revenue

## Files
- output/retail-sales-clean.csv: clean data
- output/quarantine.csv: rejected rows with reasons
- output/quality-log.csv: every removal, change and quarantine, by source line
- output/summary.txt: counts
- validation-results.csv and tests/: three test cases with expected, observed and logs

## Assumptions and decisions
- A duplicate means all 8 fields are identical. A repeated order_id with different values would be quarantined (none found in this data).
- Missing prices and invalid dates are not guessed or filled.
- Title-casing category is my choice, in addition to the trimming the learning guide asks for.
- Dates must be YYYY-MM-DD. Quantity must be a positive whole number, prices positive, returned 0 or 1.

## Limitations
- Quarantined rows need the correct values from the data source before they can be used.
- Revenue covers accepted rows only, so it understates the total if quarantined sales were real.
- Region and category spelling is not checked against an approved list.
- No profit analysis: this task is cleaning only.
- The currency is not stated in the data dictionary.
