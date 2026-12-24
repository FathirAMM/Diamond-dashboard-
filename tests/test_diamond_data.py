import unittest

import pandas as pd

import diamond_data as dd


def frame():
    return pd.DataFrame({
        "carat": [0.2, 0.3, 0.5, 1.0, 0.4],
        "cut": ["Ideal", "Premium", "Very Good", "Ideal", "Fair"],
        "color": ["E", "E", "J", "D", "E"],
        "clarity": ["SI2", "SI1", "VS2", "IF", "SI2"],
        "depth": [61, 60, 62, 63, 64], "table": [55, 58, 57, 56, 59],
        "price": [300, 400, 900, 5000, 350],
        "x": [4, 4.2, 5, 6.4, 4.5], "y": [4, 4.2, 5, 6.4, 4.5], "z": [2.4, 2.5, 3.1, 4, 2.8],
    })


class FilterTest(unittest.TestCase):
    def test_all_means_no_filter(self):
        self.assertEqual(len(dd.apply_filters(frame())), 5)

    def test_combined_filters(self):
        out = dd.apply_filters(frame(), color="E", clarity="SI2")
        self.assertEqual(sorted(out["price"]), [300, 350])

    def test_exclude_keeps_that_attribute_open(self):
        out = dd.apply_filters(frame(), color="E", cut="Ideal", exclude="cut")
        self.assertEqual(sorted(out["cut"]), ["Fair", "Ideal", "Premium"])


class CountTest(unittest.TestCase):
    def test_counts_in_order_with_zeros(self):
        c = dd.counts(frame(), "cut")
        self.assertEqual(list(c["cut"]), dd.ORDERS["cut"])
        self.assertEqual(dict(zip(c["cut"], c["frequency"])),
                         {"Fair": 1, "Good": 0, "Very Good": 1, "Premium": 1, "Ideal": 2})


class SummaryTest(unittest.TestCase):
    def test_summary(self):
        s = dd.price_summary(frame())
        self.assertEqual((s["count"], s["min"], s["max"], s["median"]), (5, 300, 5000, 400))

    def test_empty(self):
        self.assertEqual(dd.price_summary(frame().iloc[0:0])["min"], None)

    def test_correlation_ignores_text(self):
        corr = dd.correlation(frame())
        self.assertEqual(list(corr.columns), dd.NUMERIC)


class RealDataTest(unittest.TestCase):
    def test_cleaning_rules(self):
        df = dd.load()
        self.assertGreater(len(df), 50000)
        self.assertTrue((df[["x", "y", "z"]] > 0).all().all())
        self.assertTrue(set(df["cut"]) <= set(dd.ORDERS["cut"]))   # e.g. 'Very Good', not 'Vary good'
        self.assertNotIn("Unnamed: 0", df.columns)


if __name__ == "__main__":
    unittest.main()
