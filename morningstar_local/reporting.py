from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from .sources import ROOT, collect_indicators, fetch_url, load_json

FREQUENCIES = {
    "daily": "Quotidien",
    "weekly": "Hebdomadaire",
    "monthly": "Mensuel",
    "quarterly": "Trimestriel",
    "yearly": "Annuel",
}

KEYWORD_PERIODS = {
    "daily": ["Volatilité", "Liquidité", "Spread bid-ask", "Dividendes"],
    "weekly": [
        "Taux directeurs",
        "Rendements obligataires",
        "Volatilité",
        "Flux d’ETF",
        "Récession",
    ],
    "monthly": [
        "Inflation / CPI",
        "Emploi / NFP",
        "PMI",
        "Taux directeurs",
        "Flux d’ETF",
    ],
    "quarterly": [
        "Banques centrales",
        "Récession",
        "Saison des résultats",
        "Rééquilibrage d’indice",
        "Expiration de dérivés",
    ],
    "yearly": [
        "Inflation / CPI",
        "Taux directeurs",
        "Banques centrales",
        "Récession",
        "Saison des résultats",
        "Risque de change",
    ],
}

DISCLAIMER = (
    "Ces informations sont fournies à titre général et ne constituent pas un conseil "
    "financier personnalisé. Vérifie les données importantes auprès des sources "
    "officielles avant toute décision."
)


def _trend(indicators: list[dict]) -> tuple[str, str, list[str]]:
    changes = [
        indicator.get("change")
        for indicator in indicators
        if indicator["id"] in {"SP500", "NASDAQCOM"}
        and indicator.get("status") == "Vérifié"
        and indicator.get("change") is not None
    ]
    if changes and all(change > 0 for change in changes):
        label = "Haussière"
    elif changes and all(change < 0 for change in changes):
        label = "Baissière"
    else:
        label = "Neutre"
    verified_count = sum(
        indicator.get("status") == "Vérifié" for indicator in indicators
    )
    confidence = "moyen" if verified_count >= 4 else "faible"
    reasons = [
        f"{indicator['label']} : {indicator['change_text']} depuis la précédente observation."
        for indicator in indicators
        if indicator["id"] in {"SP500", "NASDAQCOM"}
        and indicator.get("status") == "Vérifié"
    ]
    if not reasons:
        reasons = ["Les indices ne sont pas disponibles pour confirmer une tendance."]
    return label, confidence, reasons


def _markdown_value(value) -> str:
    if value is None or value == "":
        return "Non vérifié"
    return str(value)


def _source_link(source: dict) -> str:
    return f"[{source['name']}]({source['url']})"


def generate_report(
    frequency: str = "weekly",
    fetcher: Callable[[str], str] = fetch_url,
    now: datetime | None = None,
    calendar_path: Path | None = None,
    watchlist_path: Path | None = None,
    keywords_path: Path | None = None,
    indicators: list[dict] | None = None,
) -> dict:
    if frequency not in FREQUENCIES:
        raise ValueError(f"Fréquence invalide : {frequency}")
    generated_at = now or datetime.now(timezone.utc)
    if generated_at.tzinfo is None:
        generated_at = generated_at.replace(tzinfo=timezone.utc)
    if indicators is None:
        indicators = collect_indicators(fetcher=fetcher)
    calendar = load_json(calendar_path or ROOT / "data" / "calendar.json")
    watchlist = load_json(watchlist_path or ROOT / "data" / "watchlist.json")
    keywords = load_json(keywords_path or ROOT / "data" / "keywords.json")
    verified = [
        indicator for indicator in indicators if indicator.get("status") == "Vérifié"
    ]
    trend_label, confidence, reasons = _trend(indicators)
    events = calendar.get("events", [])
    pending_events = sum(
        event.get("status") != "Vérifié" for event in events
    )
    rate_10y = next(
        (indicator for indicator in verified if indicator["id"] == "DGS10"), None
    )
    summary = [
        f"Tendance des indices : {trend_label.lower()} avec un niveau de confiance {confidence}.",
        f"{len(verified)} indicateur(s) vérifié(s) sur {len(indicators)}.",
        (
            f"Rendement à 10 ans : {rate_10y['value']} % le {rate_10y['date']}."
            if rate_10y
            else "Rendement à 10 ans : Non vérifié."
        ),
        f"Calendrier : {pending_events} événement(s) à confirmer.",
        "ETF : liste de surveillance ; frais et liquidité restent non vérifiés.",
    ]
    selected_keywords = [
        keyword
        for keyword in keywords
        if keyword["term"] in KEYWORD_PERIODS[frequency]
    ]
    sources = [
        indicator["source"]
        for indicator in indicators
        if indicator.get("status") == "Vérifié"
    ]
    sources.extend(calendar.get("sources", []))
    sources.extend(
        {"name": item["name"], "url": item["url"]} for item in watchlist
    )
    unique_sources = []
    seen_urls = set()
    for source in sources:
        if source["url"] not in seen_urls:
            seen_urls.add(source["url"])
            unique_sources.append(source)
    return {
        "generated_at": generated_at.isoformat(),
        "frequency": frequency,
        "frequency_label": FREQUENCIES[frequency],
        "summary": summary,
        "trend": {
            "label": trend_label,
            "confidence": confidence,
            "reasons": reasons,
        },
        "calendar": calendar,
        "indicators": indicators,
        "watchlist": watchlist,
        "scenarios": [
            {
                "name": "Scénario favorable",
                "conditions": "Les taux baissent ou restent stables et l’inflation se modère.",
            },
            {
                "name": "Scénario neutre",
                "conditions": "La croissance ralentit sans récession et les banques centrales restent prudentes.",
            },
            {
                "name": "Scénario défavorable",
                "conditions": "L’inflation reste élevée ou la récession se confirme.",
            },
        ],
        "risks": [
            "Inflation persistante.",
            "Hausse des taux.",
            "Récession.",
            "Risque de change.",
            "Manque de liquidité.",
            "Concentration sectorielle.",
            "Frais de gestion.",
        ],
        "keywords": selected_keywords,
        "sources": unique_sources,
        "verification": [
            "Les indicateurs proviennent de FRED et incluent la date de la dernière observation.",
            "Les dates du calendrier non confirmées sont marquées « À confirmer ».",
            "Les frais et la liquidité des ETF ne sont pas inventés ; ils restent « Non vérifié ».",
            "Le rapport est informatif et ne constitue pas un conseil financier personnalisé.",
        ],
    }


def report_to_markdown(report: dict) -> str:
    lines = [
        f"# Rapport Morningstar — {report['frequency_label']}",
        "",
        f"Date de mise à jour : {report['generated_at']}",
        "",
        "## A. Résumé exécutif",
        "",
    ]
    lines.extend(f"- {item}" for item in report["summary"])
    lines.extend(
        [
            "",
            "## B. Tendance des marchés",
            "",
            f"- Tendance : {report['trend']['label']}",
            f"- Confiance : {report['trend']['confidence']}",
        ]
    )
    lines.extend(f"- {reason}" for reason in report["trend"]["reasons"])
    lines.extend(
        [
            "",
            "## C. Calendrier boursier",
            "",
            "| Date | Événement | Impact potentiel | Heure et fuseau | Source | Statut |",
            "|---|---|---|---|---|---|",
        ]
    )
    for event in report["calendar"].get("events", []):
        lines.append(
            "| {date} | {name} | {impact} | {time_zone} | {source} | {status} |".format(
                date=_markdown_value(event.get("date")),
                name=event["name"],
                impact=event.get("impact", "Non vérifié"),
                time_zone=_markdown_value(event.get("time_zone")),
                source=_source_link(
                    {"name": event["source_name"], "url": event["source_url"]}
                ),
                status=event.get("status", "Non vérifié"),
            )
        )
    lines.extend(
        [
            "",
            "## D. Principaux indicateurs",
            "",
            "| Indicateur | Dernière valeur vérifiée | Date | Variation | Interprétation simple | Source |",
            "|---|---|---|---|---|---|",
        ]
    )
    for indicator in report["indicators"]:
        if indicator.get("status") == "Vérifié":
            value = f"{indicator['value']} {indicator.get('value_unit', '')}".strip()
            interpretation = f"{indicator['change_text']} depuis la précédente observation."
            date = indicator["date"]
            source = _source_link(indicator["source"])
        else:
            value = "Non vérifié"
            interpretation = "Source indisponible."
            date = "Non vérifié"
            source = _source_link(indicator["source"])
        lines.append(
            f"| {indicator['label']} | {value} | {date} | {_markdown_value(indicator.get('change_text'))} | {interpretation} | {source} |"
        )
    lines.extend(
        [
            "",
            "## E. ETF et placements à étudier",
            "",
            "| ETF ou catégorie | Pourquoi l’étudier | Frais | Liquidité | Principaux risques | Source |",
            "|---|---|---|---|---|---|",
        ]
    )
    for item in report["watchlist"]:
        lines.append(
            f"| {item['symbol']} — {item['category']} | {item['why']} | {_markdown_value(item.get('fees'))} | {_markdown_value(item.get('liquidity'))} | {item['risks']} | [{item['name']}]({item['url']}) |"
        )
    lines.extend(["", "## F. Scénarios et risques", ""])
    for scenario in report["scenarios"]:
        lines.append(f"- **{scenario['name']}** : {scenario['conditions']}")
    lines.append("")
    lines.extend(f"- {risk}" for risk in report["risks"])
    lines.extend(["", "## G. Mots-clés de la période", ""])
    lines.extend(
        f"- **{keyword['term']}** : {keyword['definition']}"
        for keyword in report["keywords"]
    )
    lines.extend(["", "## Sources", ""])
    lines.extend(f"- {_source_link(source)}" for source in report["sources"])
    lines.extend(["", "## Vérification et limites", ""])
    lines.extend(f"- {item}" for item in report["verification"])
    lines.extend(["", DISCLAIMER, ""])
    return "\n".join(lines)
