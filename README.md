# Morningstar

Rapports de marchés et d’ETF sous forme de page web statique, sans abonnement et sans dépendance Python externe.

## Fonctionnalités

- Page web statique dans `docs/`.
- Rapports JSON avec Markdown pour cinq fréquences.
- Indicateurs FRED : S&P 500, Nasdaq Composite, rendements à 2, 10 et 30 ans, taux Fed, chômage et IPC.
- Calendrier avec statut `Vérifié`, `À confirmer` ou `Non vérifié`.
- Liste de surveillance SPY, VEA et BND sans frais ou liquidité inventés.
- Génération reproductible avec `scripts/build_site.py`.

## Prérequis

Python 3.10 ou plus récent pour régénérer les rapports. Aucun compte, aucune clé API et aucun abonnement.

## Générer la page web

```bash
python3 scripts/build_site.py
```

La page se trouve dans `docs/index.html` et les rapports dans `docs/reports/`. Elle doit être servie par un hébergeur statique comme GitHub Pages ; l’ouverture directe en `file://` peut bloquer le chargement des fichiers JSON.

## Tests

```bash
python3 -m unittest discover -s tests -t . -v
```

## Sources et vérification

- Les indicateurs sont lus dans des CSV FRED publics, sans clé.
- Les liens du calendrier renvoient vers le FOMC, la BCE, le BLS et la NYSE.
- Pour ajouter une date vérifiée, renseigne `date`, `time_zone` et `status: "Vérifié"` dans `data/calendar.json` après contrôle de la source officielle.
- Les champs `fees` et `liquidity` de `data/watchlist.json` restent `null` tant qu’ils ne sont pas vérifiés ; la page affiche alors `Non vérifié`.

## Structure

```text
morningstar_local/   Collecte FRED et génération des rapports
data/                Calendrier, ETF et glossaire
docs/                Page web statique et rapports JSON
scripts/             Génération des rapports statiques
tests/               Tests unitaires
```

## Limites

Le rapport est informatif et ne constitue pas un conseil financier personnalisé. Les données statiques sont figées à la date de génération.
