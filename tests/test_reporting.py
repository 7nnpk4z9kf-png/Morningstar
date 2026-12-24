import unittest
from datetime import datetime, timezone

from morningstar_local.reporting import DISCLAIMER, generate_report, report_to_markdown


def fake_fetcher(url):
    series_id = url.rsplit("=", 1)[-1]
    return (
        f"observation_date,{series_id}\n"
        "2026-12-01,100\n"
        "2026-12-02,101\n"
        "2026-12-03,102\n"
    )


class ReportingTests(unittest.TestCase):
    def test_generate_report_with_verified_sources(self):
        report = generate_report(
            frequency="weekly",
            fetcher=fake_fetcher,
            now=datetime(2026, 12, 24, tzinfo=timezone.utc),
        )
        self.assertEqual(report["frequency"], "weekly")
        self.assertEqual(len(report["indicators"]), 8)
        self.assertTrue(all(item["status"] == "Vérifié" for item in report["indicators"]))
        markdown = report_to_markdown(report)
        self.assertIn("## Vérification et limites", markdown)
        self.assertIn(DISCLAIMER, markdown)

    def test_generate_report_marks_unavailable_sources(self):
        def offline_fetcher(url):
            raise OSError("offline")

        report = generate_report(fetcher=offline_fetcher)
        self.assertTrue(all(item["status"] == "Non vérifié" for item in report["indicators"]))
        self.assertEqual(report["trend"]["confidence"], "faible")
        self.assertIn("Non vérifié", report_to_markdown(report))

    def test_invalid_frequency_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_report(frequency="horaire", fetcher=fake_fetcher)


if __name__ == "__main__":
    unittest.main()
