"""Synthetic food delivery cohort analysis. Python 3.10+, standard library."""
import random
import sqlite3
import unittest

def orders():
    rng = random.Random(2026)
    for customer in range(1000):
        start = rng.randrange(60)
        slot = rng.choice(["Lunch", "Dinner"])
        yield customer, start, slot, "delivered"
        for delay in rng.sample(range(1, 41), rng.randrange(4)):
            if start + delay <= 59:
                status = "cancelled" if rng.random() < .1 else "delivered"
                yield customer, start + delay, rng.choice(["Lunch", "Dinner"]), status

def report(rows, days=14):
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE orders(customer INT, day INT, slot TEXT,
                    status TEXT, PRIMARY KEY(customer, day))""")
        db.executemany("INSERT INTO orders VALUES(?,?,?,?)", rows)
        return db.execute("""
            WITH ranked AS (
                SELECT *, ROW_NUMBER() OVER (PARTITION BY customer ORDER BY day) AS rn,
                       LEAD(day) OVER (PARTITION BY customer ORDER BY day) AS next_day
                FROM orders WHERE status = 'delivered'
            )
            SELECT slot, COUNT(*), SUM(CASE WHEN next_day <= day + :days THEN 1 ELSE 0 END)
            FROM ranked WHERE rn = 1 AND day + :days <= 59
            GROUP BY slot ORDER BY slot
        """, {"days": days}).fetchall()

class Checks(unittest.TestCase):
    def test_boundary_and_multiple_returns(self):
        rows = [(1, d, "Lunch", "delivered") for d in [15, 0, 14]]
        self.assertEqual(report(rows), [("Lunch", 1, 1)])

    def test_cancelled_and_late(self):
        rows = [(1, 0, "Lunch", "delivered"), (1, 3, "Lunch", "cancelled"),
                (1, 15, "Dinner", "delivered")]
        self.assertEqual(report(rows), [("Lunch", 1, 0)])

    def test_full_window(self):
        rows = [(d, d, "Dinner", "delivered") for d in [45, 46]]
        self.assertEqual(report(rows), [("Dinner", 1, 0)])

if __name__ == "__main__":
    for slot, eligible, repeat in report(orders()):
        print(f"{slot}: {repeat}/{eligible} ({repeat/eligible:.2%})")
