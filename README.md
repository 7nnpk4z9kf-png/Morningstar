# Morningstar

Application locale d’analyse de marchés et d’ETF, sans abonnement et sans dépendance Python externe.

## Fonctionnalités

- Tableau de bord local en français.
- API JSON et Markdown accessible sur `localhost`.
- Indicateurs FRED : S&P 500, Nasdaq Composite, rendements à 2, 10 et 30 ans, taux Fed, chômage et IPC.
- Calendrier avec statut `Vérifié`, `À confirmer` ou `Non vérifié`.
- Liste de surveillance SPY, VEA et BND sans frais ou liquidité inventés.
- Rapports quotidiens, hebdomadaires, mensuels, trimestriels et annuels.

## Prérequis

Python 3.10 ou plus récent. Aucun compte, aucune clé API et aucun abonnement.

## Lancer l’application

```bash
python3 -m morningstar_local --port 8000
```

Le serveur écoute uniquement sur `127.0.0.1`.

- Dashboard : http://127.0.0.1:8000/
- État de l’API : http://127.0.0.1:8000/api/health

## API locale gratuite

| Route | Description |
|---|---|
| `GET /api/health` | État du service |
| `GET /api/report?frequency=weekly` | Rapport JSON avec Markdown |
| `GET /api/report.md?frequency=weekly` | Rapport Markdown |
| `GET /api/indicators` | Indicateurs FRED |
| `GET /api/calendar` | Calendrier et sources officielles |
| `GET /api/watchlist` | Liste de surveillance ETF |
| `GET /api/keywords` | Glossaire des mots-clés |

Fréquences acceptées : `daily`, `weekly`, `monthly`, `quarterly`, `yearly`.

Exemples :

```bash
curl http://127.0.0.1:8000/api/report?frequency=weekly
curl http://127.0.0.1:8000/api/report.md?frequency=monthly
```

## Tests

```bash
python3 -m unittest discover -s tests -t . -v
```

## Sources et vérification

- Les indicateurs sont lus dans des CSV FRED publics, sans clé.
- Les liens du calendrier renvoient vers le FOMC, la BCE, le BLS et la NYSE.
- Pour ajouter une date vérifiée, renseigne `date`, `time_zone` et `status: "Vérifié"` dans `data/calendar.json` après contrôle de la source officielle.
- Les champs `fees` et `liquidity` de `data/watchlist.json` restent `null` tant qu’ils ne sont pas vérifiés ; l’API affiche alors `Non vérifié`.

## Page web statique

La version GitHub Pages se trouve dans `docs/`.

```bash
python3 scripts/build_site.py
```

## Structure

```text
morningstar_local/   Application, API et génération des rapports
data/                Calendrier, ETF et glossaire
static/              Tableau de bord HTML local
docs/                Page web statique et rapports JSON
scripts/             Génération des rapports statiques
tests/               Tests unitaires et tests de l’API
```

## Limites

Le rapport est informatif et ne constitue pas un conseil financier personnalisé. L’application ne s’expose pas publiquement et ne crée aucun tunnel.
