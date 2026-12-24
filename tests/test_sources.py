import unittest

from morningstar_local.sources import collect_indicators, latest_indicator, parse_fred_csv


class SourcesTests(unittest.TestCase):
    def test_parse_fred_csv_skips_missing_values(self):
        text = "observation_date,DGS10\n2026-01-01,4.0\n2026-01-02,.\n2026-01-03,4.2\n"
        rows = parse_fred_csv(text)
        self.assertEqual(rows, [("2026-01-01", 4.0), ("2026-01-02", None), ("2026-01-03", 4.2)])

    def test_latest_indicator_computes_percentage_change(self):
        text = "observation_date,SP500\n2026-01-01,100\n2026-01-02,101\n2026-01-03,102\n"
        indicator = latest_indicator("SP500", text)
        self.assertEqual(indicator["value"], 102)
        self.assertEqual(indicator["previous_value"], 101)
        self.assertAlmostEqual(indicator["change"], 0.990099, places=5)
        self.assertEqual(indicator["status"], "Vérifié")

    def test_latest_indicator_uses_percentage_points_for_rates(self):
        text = "observation_date,DGS10\n2026-01-01,4.0\n2026-01-02,4.1\n"
        indicator = latest_indicator("DGS10", text)
        self.assertEqual(indicator["value_unit"], "%")
        self.assertEqual(indicator["change_unit"], "points de pourcentage")
        self.assertAlmostEqual(indicator["change"], 0.1)

    def test_collect_indicators_marks_source_failures(self):
        def fetcher(url):
            series_id = url.rsplit("=", 1)[-1]
            if series_id == "DGS10":
                raise OSError("offline")
            return f"observation_date,{series_id}\n2026-01-01,1\n2026-01-02,2\n"

        indicators = collect_indicators(fetcher=fetcher, series_ids=["SP500", "DGS10"])
        self.assertEqual(indicators[0]["status"], "Vérifié")
        self.assertEqual(indicators[1]["status"], "Non vérifié")


if __name__ == "__main__":
    unittest.main()
