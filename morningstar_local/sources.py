from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Callable
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

SERIES = {
    "SP500": {
        "label": "S&P 500",
        "source": "https://fred.stlouisfed.org/series/SP500",
    },
    "NASDAQCOM": {
        "label": "Nasdaq Composite",
        "source": "https://fred.stlouisfed.org/series/NASDAQCOM",
    },
    "DGS2": {
        "label": "Rendement obligataire américain 2 ans",
        "source": "https://fred.stlouisfed.org/series/DGS2",
    },
    "DGS10": {
        "label": "Rendement obligataire américain 10 ans",
        "source": "https://fred.stlouisfed.org/series/DGS10",
    },
    "DGS30": {
        "label": "Rendement obligataire américain 30 ans",
        "source": "https://fred.stlouisfed.org/series/DGS30",
    },
    "DFF": {
        "label": "Taux des fonds fédéraux effectif",
        "source": "https://fred.stlouisfed.org/series/DFF",
    },
    "UNRATE": {
        "label": "Taux de chômage américain",
        "source": "https://fred.stlouisfed.org/series/UNRATE",
    },
    "CPIAUCSL": {
        "label": "IPC américain",
        "source": "https://fred.stlouisfed.org/series/CPIAUCSL",
    },
}

RATE_SERIES = {"DGS2", "DGS10", "DGS30", "DFF", "UNRATE"}


def fetch_url(url: str, timeout: float = 10.0) -> str:
    with urlopen(url, timeout=timeout) as response:
        return response.read().decode("utf-8")


def load_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def parse_fred_csv(text: str) -> list[tuple[str, float | None]]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or len(reader.fieldnames) < 2:
        raise ValueError("CSV FRED invalide")
    date_column, value_column = reader.fieldnames[0], reader.fieldnames[1]
    rows = []
    for row in reader:
        raw_value = (row.get(value_column) or "").strip()
        value = None if raw_value in {"", "."} else float(raw_value)
        rows.append((row[date_column], value))
    return rows


def latest_indicator(series_id: str, text: str) -> dict:
    config = SERIES[series_id]
    rows = [(date, value) for date, value in parse_fred_csv(text) if value is not None]
    if not rows:
        raise ValueError("Aucune observation disponible")
    date, value = rows[-1]
    previous_value = rows[-2][1] if len(rows) > 1 else None
    difference = value - previous_value if previous_value is not None else None
    value_unit = "%" if series_id in RATE_SERIES else ""
    if series_id in RATE_SERIES:
        change = difference
        change_unit = "points de pourcentage"
        change_text = (
            f"{change:+.2f} points de pourcentage"
            if change is not None
            else "Non disponible"
        )
    else:
        change = (
            difference / previous_value * 100
            if difference is not None and previous_value not in {None, 0}
            else None
        )
        change_unit = "%"
        change_text = f"{change:+.2f} %" if change is not None else "Non disponible"
    return {
        "id": series_id,
        "label": config["label"],
        "date": date,
        "value": value,
        "value_unit": value_unit,
        "previous_value": previous_value,
        "change": change,
        "change_unit": change_unit,
        "change_text": change_text,
        "status": "Vérifié",
        "source": {"name": "FRED", "url": config["source"]},
    }


def collect_indicators(
    fetcher: Callable[[str], str] = fetch_url,
    series_ids: list[str] | None = None,
) -> list[dict]:
    selected = series_ids or list(SERIES)
    results = []
    for series_id in selected:
        config = SERIES[series_id]
        try:
            text = fetcher(FRED_CSV_URL.format(series_id=series_id))
            results.append(latest_indicator(series_id, text))
        except Exception:
            results.append(
                {
                    "id": series_id,
                    "label": config["label"],
                    "status": "Non vérifié",
                    "source": {"name": "FRED", "url": config["source"]},
                }
            )
    return results
