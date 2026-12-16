"""Bookstore SQL audit | Adnan Alam
Independent implementation based on Riya Verma's Online Bookstore Data Analysis
(PostgreSQL), data_analysis-main archive revision d432d51d046882e17b1009febf17a83ac1e783c2.
Original data and code are not redistributed. Keep customer details local.

Python 3.10+ demo: python bookstore.py
Full audit: python bookstore.py data_analysis-main.zip
MySQL 8: pip install mysql-connector-python
python bookstore.py data_analysis-main.zip --mysql DATABASE --user USER
Use an existing local database with temporary table privileges. Tables last
only for this connection. Prices are in unspecified source currency units.
"""
import argparse
import csv
import io
import sqlite3
from collections import Counter
from datetime import datetime
from decimal import Decimal
from getpass import getpass
from zipfile import ZipFile

DEMO = {
    'Book.csv': 'book_id,title,author,genre,publish_year,price,stock\n1,Cloud,A,Fantasy,2022,25,10\n2,Sea,B,Fiction,2019,40,2\n3,Rain,C,Classic,1955,12,8',
    'Customer.csv': 'customer_id,city,country\n1,Delhi,India\n2,Toronto,Canada',
    'Order.csv': 'order_id,customer_id,book_id,order_date,quantity,total_amount\n1,1,1,30-11-2023,2,50\n2,2,2,01-12-2023,2,80\n3,1,1,15-12-2023,3,75'
}

SCHEMA = {
    'books': 'book_id INT PRIMARY KEY, title TEXT, author TEXT, genre VARCHAR(120), publish_year INT, price DECIMAL(14,2), stock INT',
    'customers': 'customer_id INT PRIMARY KEY, city VARCHAR(255), country VARCHAR(255)',
    'orders': 'order_id INT PRIMARY KEY, customer_id INT, book_id INT, order_date DATE, quantity INT, total_amount DECIMAL(14,2)'
}

REPORTS = {
    'Sales': 'SELECT COUNT(*) AS orders, SUM(quantity) AS units, ROUND(SUM(total_amount),2) AS revenue, COUNT(DISTINCT customer_id) AS buyers FROM orders',
    'Fiction excluding Non-Fiction': "SELECT title, genre FROM books WHERE genre LIKE '%Fiction%' AND genre <> 'Non-Fiction' ORDER BY book_id LIMIT 5",
    'Published since 1950': 'SELECT COUNT(*) FROM books WHERE publish_year >= 1950',
    'Canadian customers': "SELECT COUNT(*) FROM customers WHERE country='Canada'",
    'November 2023': "SELECT COUNT(*) FROM orders WHERE order_date >= '2023-11-01' AND order_date < '2023-12-01'",
    'Catalog stock': 'SELECT SUM(stock) FROM books',
    'Highest price': 'SELECT title, price FROM books ORDER BY price DESC, book_id LIMIT 1',
    'Buyers with a multi-copy order': 'SELECT COUNT(DISTINCT customer_id) FROM orders WHERE quantity > 1',
    'Orders above 20000': 'SELECT COUNT(*) FROM orders WHERE total_amount > 20000',
    'Genres': 'SELECT DISTINCT genre FROM books ORDER BY genre',
    'Lowest stock': 'SELECT book_id, title, stock FROM books ORDER BY stock, book_id LIMIT 5',
    'Genre sales': '''SELECT b.genre, SUM(o.quantity) AS units, ROUND(SUM(o.total_amount),2) AS revenue
        FROM orders o JOIN books b ON b.book_id=o.book_id GROUP BY b.genre ORDER BY units DESC, b.genre''',
    'Average fantasy price': "SELECT ROUND(AVG(price),2) FROM books WHERE genre='Fantasy'",
    'Frequent buyers': '''SELECT customer_id, COUNT(*) AS purchases FROM orders
        GROUP BY customer_id HAVING COUNT(*) >= 4 ORDER BY purchases DESC, customer_id LIMIT 10''',
    'Most ordered book': '''SELECT b.book_id, b.title, COUNT(*) AS purchases FROM books b
        JOIN orders o ON b.book_id=o.book_id GROUP BY b.book_id,b.title ORDER BY purchases DESC,b.book_id LIMIT 1''',
    'Fantasy top prices': "SELECT title,price FROM books WHERE genre='Fantasy' ORDER BY price DESC,book_id LIMIT 3",
    'Leading authors': '''SELECT b.author, SUM(o.quantity) AS units FROM orders o JOIN books b
        ON b.book_id=o.book_id GROUP BY b.author ORDER BY units DESC,b.author LIMIT 10''',
    'Cities by buyers spending over 40': '''SELECT c.country,c.city,COUNT(*) AS buyers FROM customers c
        JOIN (SELECT customer_id FROM orders GROUP BY customer_id HAVING SUM(total_amount)>40) s
        ON c.customer_id=s.customer_id GROUP BY c.country,c.city ORDER BY buyers DESC,c.country,c.city LIMIT 10''',
    'Top buyer': '''SELECT customer_id, COUNT(*) AS purchases, ROUND(SUM(total_amount),2) AS spend
        FROM orders GROUP BY customer_id ORDER BY spend DESC,customer_id LIMIT 1''',
    'Projected lowest balances assuming opening stock': '''SELECT b.book_id,b.stock,
        COALESCE(s.units,0) AS sold,b.stock-COALESCE(s.units,0) AS balance FROM books b
        LEFT JOIN (SELECT book_id,SUM(quantity) AS units FROM orders GROUP BY book_id) s
        ON b.book_id=s.book_id ORDER BY balance,b.book_id LIMIT 5'''
}


def records(archive, filename):
    if archive:
        path, = [p for p in archive.namelist() if p.split('/')[-1] == filename]
        stream = io.TextIOWrapper(archive.open(path), encoding='utf-8-sig', newline='')
    else:
        stream = io.StringIO(DEMO[filename])
    with stream:
        yield from csv.DictReader(stream)


def run(db, archive, mysql):
    cur = db.cursor()
    totals = Counter()
    for table, definition in SCHEMA.items():
        cur.execute(f'CREATE TEMPORARY TABLE {table} ({definition})')
        fields = [part.split()[0] for part in definition.split(', ')]
        params = ','.join(['%s' if mysql else '?'] * len(fields))
        insert = f'INSERT INTO {table} VALUES ({params})'
        batch = []
        for n, row in enumerate(records(archive, table[:-1].capitalize()+'.csv'), 1):
            if table == 'orders':
                row['order_date'] = datetime.strptime(row['order_date'], '%d-%m-%Y').date().isoformat()
                totals[int(row['customer_id'])] += Decimal(row['total_amount'])
            batch.append(tuple(row[k] for k in fields))
            if len(batch) == 1000:
                cur.executemany(insert, batch)
                batch.clear()
        if batch:
            cur.executemany(insert, batch)
        cur.execute(f'SELECT COUNT(*) FROM {table}')
        print(table, cur.fetchone()[0])
    cur.execute("""SELECT COUNT(*) FROM orders o LEFT JOIN books b ON b.book_id=o.book_id
        LEFT JOIN customers c ON c.customer_id=o.customer_id WHERE b.book_id IS NULL OR c.customer_id IS NULL""")
    if cur.fetchone()[0]:
        raise ValueError('Unmatched customer or book IDs')
    print('Largest single order')
    cur.execute('SELECT customer_id, MAX(total_amount) AS amount FROM orders GROUP BY customer_id ORDER BY amount DESC,customer_id LIMIT 1')
    print(cur.fetchall())
    for label, sql in REPORTS.items():
        cur.execute(sql)
        rows = cur.fetchall()
        if label == 'Top buyer':
            best = min(totals, key=lambda k: (-totals[k], k))
            if (rows[0][0], Decimal(str(rows[0][2]))) != (best, totals[best]):
                raise ValueError('Buyer totals disagree')
        if label == 'Sales' and Decimal(str(rows[0][2])) != sum(totals.values()):
            raise ValueError('Revenue mismatch')
        print(label, rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('zipfile', nargs='?')
    parser.add_argument('--mysql')
    parser.add_argument('--user', default='root')
    args = parser.parse_args()
    if args.mysql:
        import mysql.connector
        db = mysql.connector.connect(host='127.0.0.1', database=args.mysql, user=args.user, password=getpass())
    else:
        db = sqlite3.connect(':memory:')
    try:
        if args.zipfile:
            with ZipFile(args.zipfile) as archive:
                run(db, archive, bool(args.mysql))
        else:
            run(db, None, bool(args.mysql))
    finally:
        db.close()
