# Day 04 · HR Attrition Analysis

A reproducible HR analytics case study using 600 fictional employees. The dataset is deterministic and synthetic. It contains no real employee or company information.

## Business question

Which employee groups show higher attrition in this simulated workforce?

| Metric | Result |
|---|---:|
| Employees | 600 |
| Attrition | 181 |
| Overall attrition rate | 30.17% |
| Overtime = Yes | 73.33% |
| Overtime = No | 1.39% |

![Attrition rate by overtime](attrition_by_overtime.svg)

The simulated overtime group has a 71.94 percentage-point higher attrition rate. This is intentionally built into the dataset to demonstrate segmentation. It does not prove that overtime causes attrition in a real workforce.

## Files

- `employees.csv` contains the generated synthetic dataset.
- `analysis.py` validates the data and creates grouped summaries and the SVG chart.
- `test_analysis.py` checks the dataset contract, totals, group rates and output files.
- `summary_by_department.csv` and `summary_by_overtime.csv` are generated results.

## Run

Python 3.10 or newer is enough. No third-party packages are required.

```bash
python analysis.py
python -m unittest -v
```

## Method

Attrition rate equals leavers divided by employees in each group. Analysis is descriptive. Overtime, income, satisfaction and tenure patterns were deliberately encoded into the synthetic labels. A real HR study should control for job role, level, tenure and selection effects, then protect employee privacy.

## Limitations

The data is synthetic, cross-sectional and deliberately simplified. Group differences are useful for demonstrating analysis techniques, but they are not estimates of real HR behaviour and should not be used for employment decisions.

## Practice task

Create an attrition table by department and satisfaction score. Check whether a department-level difference remains after comparing employees with the same overtime status.
