# Day 01 · Blinkit Sales Analysis
A quick-commerce simulation for a fictional Delhi store. All 1,200 orders are synthetic. No company data was used.

**Which shift should an operations manager review first?**

![Sales and cancellation rates by shift](slots.svg)

Evening accounts for 540 orders and ₹232,476 in delivered basket value. It also has 59 of the 101 cancellations. Afternoon has the highest average delivered basket at ₹516.40.

Review evening cancellations first. At the morning cancellation rate, 540 orders would yield about 30 cancellations, roughly 29 fewer than observed. This benchmark assumes comparable order mixes. To investigate actual causes, collect stock availability, dispatch delays and cancellation reasons.

## Method and limits

Each row represents one order. All orders that were not cancelled count as delivered. Sales sum delivered basket values before costs. Average basket divides sales by delivered count. Cancellation rate divides cancellations by all orders in that slot.

The generator sets evening demand and cancellation probability higher by design. The differences illustrate how to prioritise an investigation and cannot establish actual Blinkit performance or causes.

## Reproduce

Use Python 3.11 in this directory with a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python analysis.py
python -m unittest -v
```

The script recreates [orders](orders.csv), [shift totals](summary.csv) and the chart with seed 42. Tests cover duplicate IDs, totals and the average basket denominator.

**Practice** · Group orders by weekday and check whether evening still has the highest cancellation rate each day.
