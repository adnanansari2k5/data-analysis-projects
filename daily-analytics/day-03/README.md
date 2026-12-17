# Day 03 · Amazon-style sales dashboard

**Does the category leader change after refunds?** Yes. Electronics led gross sales by ₹175,110, but Home retained ₹20,736 more after full refunds.

| Category | Gross INR | Retained INR | Refunded share of value |
|---|---:|---:|---:|
| Electronics | 1,205,709 | 967,729 | 19.74% |
| Home | 1,030,599 | 988,465 | 4.09% |
| Books | 249,287 | 241,236 | 3.23% |

## Reproduce
Run in this folder with Python 3.11+.

```sh
python -m pip install matplotlib
python sales.py
```

The script generates orders.csv and dashboard.png locally and prints category totals. Three assertions check unique IDs and row count, full-refund handling on a known example, and reconciliation against refunded orders.

## Interpretation
Refunded share = refunded rupees / gross rupees. This weights expensive returns more heavily than counting orders. Inspect reasons and product mix before changing promotions.

AI-assisted simulation of 1,200 orders with seed 317. No Amazon records. Category prices and return risks are set by design. Partial refunds, shipping, tax and costs are excluded. Retained sales do not measure profit.