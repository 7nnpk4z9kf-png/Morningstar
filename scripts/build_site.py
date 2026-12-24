from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from morningstar_local.reporting import FREQUENCIES, generate_report, report_to_markdown
from morningstar_local.sources import collect_indicators

REPORTS_DIR = ROOT / "docs" / "reports"


def main():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    index = []
    indicators = collect_indicators()
    for frequency, label in FREQUENCIES.items():
        report = generate_report(frequency=frequency, indicators=indicators)
        report["markdown"] = report_to_markdown(report)
        report_path = REPORTS_DIR / f"{frequency}.json"
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        index.append(
            {
                "frequency": frequency,
                "label": label,
                "generated_at": report["generated_at"],
                "file": f"reports/{frequency}.json",
            }
        )
    (REPORTS_DIR / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"{len(index)} rapports générés dans {REPORTS_DIR}")


if __name__ == "__main__":
    main()
