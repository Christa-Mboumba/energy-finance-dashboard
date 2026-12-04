# Power BI Desktop — Energy Finance
1. Exécuter python build.py depuis la racine (Python 3.10+). Le script crée energy.sqlite, reporting.csv, query.pq, measures.dax et powerbi/Portfolio.pbip.
2. Configurer un DSN SQLite ODBC 64 bits nommé EnergyPortfolio01 pointant vers energy.sqlite. Ouvrir powerbi/Portfolio.pbip dans Power BI Desktop et actualiser les données.
3. Alternative : importer reporting.csv et recréer les mesures DAX depuis measures.dax. Ajouter filtres site/période/énergie et visuels CAPEX, OPEX réalisé vs budget, émissions et économies.
Sources Power BI générées mais non validées dans Desktop ; aucun PBIX testé. Documentation : https://learn.microsoft.com/fr-fr/power-bi/developer/projects/projects-overview
