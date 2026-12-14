import unittest
from analysis import generate, summarize


class TestSales(unittest.TestCase):
    def test_excludes_cancelled_from_average(self):
        df = generate().head(2).assign(slot="Morning", basket_inr=[100, 700],
                                       cancelled=[False, True])
        self.assertEqual(summarize(df).iloc[0].tolist(), [2, 1, 100, 100, 50])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            summarize(generate().assign(order_id=1))

    def test_totals(self):
        df = generate()
        result = summarize(df)
        self.assertEqual(result.orders.sum(), len(df))
        self.assertEqual(result.sales_inr.sum(), df.loc[~df.cancelled, "basket_inr"].sum())
