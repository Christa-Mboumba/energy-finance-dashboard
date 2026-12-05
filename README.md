# Energy Finance Dashboard | Christa

**[▶ Ouvrir l’application interactive en ligne](https://christa-mboumba.github.io/energy-finance-dashboard/)**

**Pilotage des dépenses, des consommations et des émissions de GES d'un portefeuille immobilier.**

Projet de portfolio assisté par IA, données synthétiques : 12 bâtiments, 24 mois (2025–2026), 288 lignes au grain site/mois. Aucun fichier employeur.

## Application
Ouvrir index.html dans un navigateur (aucune dépendance). Application publiée sur GitHub Pages. Filtres site, mois, énergie, action ; CAPEX, OPEX, écart budgétaire, émissions, économies, comparaison mensuelle et export CSV.

## Pipeline
`python build.py` (Python 3.10+, bibliothèque standard) : data.csv → SQLite, contrôles et vue reporting → reporting.csv, data.js et sources Power BI. Un instantané reporting.csv issu des données vérifiées est fourni sous data/ pour faciliter l'import initial.

## Résultats de démonstration
- CAPEX : 573 322 €
- OPEX : 1 192 395,09 € ; budget 1 232 202,85 € ; écart -39 807,77 € (arrondi)
- Émissions : 532,439379 tCO2e ; écart à référence 23,130255 tCO2e
- Économie énergétique valorisée : 37 436,745 € (prix de référence constant)

## Méthodes
OPEX = kWh consommés × tarif + charges hors énergie. Écart = réalisé − budget. CO2e = kWh × facteur kgCO2e/kWh / 1000. Les facteurs (gaz 0,227, électricité 0,055) sont illustratifs, non certifiés ; les références ne sont pas normalisées DJU/occupation. Pas de séparation des scopes ni de carbone incorporé. Les CAPEX et OPEX sont distincts, aucun ROI causal n'est déduit de ces données. Voir https://base-empreinte.ademe.fr/ pour rechercher des facteurs réels adaptés.

## Documentation
- [Power BI](POWERBI.md) : import, ODBC et mesures DAX.
- [IA](IA.md) : assistance à la structuration, au code et aux contrôles, sous validation humaine.
- [SQL](analyse.sql) : requêtes d'analyse.

## Vérification
Les 288 lignes CSV et l'instantané web ont été comparés : identifiants uniques, données concordantes et formules OPEX et CO2e vérifiées. Rendu navigateur, exécution locale Python et Power BI Desktop non testés ici. La collecte API facultative n'est pas testée et ne remplace jamais automatiquement les facteurs.

## Performance avancée et plan d'action
Voir [PERFORMANCE.md](PERFORMANCE.md) : intensités annuelles, DJU, complétude, objectifs et suivi des actions. Données supplémentaires fictives.
