# Which customer spent the most?

A SQL case study by Adnan Alam, independently implemented with AI assistance. Based on **Riya Verma’s Online Bookstore Data Analysis using SQL** (PostgreSQL, data_analysis-main archive, revision d432d51d046882e17b1009febf17a83ac1e783c2). Original files remain with their author.

| Metric | Full archive result |
|---|---:|
| Orders | 100,000 |
| Unique buyers | 63,171 |
| Copies ordered | 549,974 |
| Recorded order value | 857,405,766.39 |
| Largest single order | 29,989.50 |
| Highest cumulative spend | 93,473.42 across 6 orders |

The two leaders were different customers. Grouping by both customer and amount splits one buyer into multiple groups. Aggregate once per customer before ranking.

```sql
SELECT customer_id, COUNT(*) AS purchases, ROUND(SUM(total_amount), 2) AS spend
FROM orders
GROUP BY customer_id
ORDER BY spend DESC, customer_id
LIMIT 1;
```

## Reproduce

Run `python bookstore.py` with Python 3.10+ for a fictional demo. Buyer 1 spends 50 + 75 and beats buyer 2's single order of 80. No external dependencies required.

Run `python bookstore.py data_analysis-main.zip` with a local copy of the source archive. The loader reads Book.csv, Customer.csv and Order.csv, parses DD-MM-YYYY dates, skips contact fields, checks references and compares revenue and top spend against independent Python Decimal totals. Keep the ZIP and detailed output private.

SQLite demo and full dataset tested with 20 reports. Optional MySQL 8 mode is untested. Install `mysql-connector-python` and run `python bookstore.py data_analysis-main.zip --mysql DATABASE --user USER` against an existing local database with temporary table privileges. Results appear in the terminal, tables expire on disconnect.

Currency is unspecified. Inventory projections assume starting stock and no replenishment. Negative values require investigation before interpreting them as shortages.
