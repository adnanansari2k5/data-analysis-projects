# Day 02 · Zomato customer behaviour
**Do first-time lunch customers return more often than dinner customers?**

Portfolio simulation with 1,000 fictional customers. All data comes from the seeded generator in [retention.py](retention.py). No Zomato records were used.

| First delivery | Eligible customers | Returned within 14 days | Repeat rate |
|---|---:|---:|---:|
| Lunch | 375 | 158 | 42.13% |
| Dinner | 395 | 164 | 41.52% |
| Overall | 770 | 322 | 41.82% |

Dinner has six more returning customers, yet lunch leads by 0.61 percentage points because its starting group is smaller. The generator assigns meal slots independently of return timing. This small gap illustrates sampling variation and offers no basis for shifting coupon spend.

## Reproduce

From this folder with Python 3.11 and its built-in SQLite module, run

```sh
python -m unittest retention -v
python retention.py
```

## How the query works

1. Generate orders over days 0–59 with seed 2026, allowing one order per customer per day. Each customer starts with a delivery and has up to three follow-up attempts.
2. Filter cancellations before using SQL window functions. ROW_NUMBER identifies the first delivery and LEAD finds the next delivery in any meal slot.
3. Keep first deliveries through day 45. The other 230 customers lack 14 complete follow-up days. Count each eligible customer once, even with multiple returns.

The model omits same-day reorders, prices and promotions. For a real decision, test coupon impact against a randomized holdout and track margin per eligible customer.

**Practice** • Compare the 7-day and 14-day rates using the same day-45 cutoff. Changing only the window parameter also changes eligibility.
