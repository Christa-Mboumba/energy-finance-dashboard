# Energy Finance | Christa Mboumba Kondo

[**Ouvrir Energy Finance**](https://christa-mboumba.github.io/energy-finance-dashboard/)

Application de gestion budgétaire de l'énergie d'un patrimoine multisite : patrimoine, budgets mensuels, factures, contrats, contrôles et plan d'action. L'espace de travail démarre vide ; les données sont locales au navigateur.

## Démarrage
1. Créer les sites (code unique, nom, surface et responsable).
2. Saisir/importer 12 lignes de budget par site et énergie : kWh, tarif variable €/MWh, charges fixes et autres charges HTVA.
3. Enregistrer les lignes de facture. Ventiler les périodes multi-mois et utiliser les totaux HTVA ; pas de double comptage. Les avoirs et montants négatifs ne sont pas pris en charge.
4. Filtrer le tableau de bord par année, dernier mois clôturé, site et énergie.
5. Exporter le rapport XLSX, CSV ou imprimer/enregistrer le PDF. Sauvegarder le JSON.

Le modèle XLSX vierge comprend les feuilles Sites, Budgets, Factures, Contrats, Actions et Instructions. Import local atomique en ajout (doublons refusés, formules à remplacer par des valeurs). Pas de connexion fournisseur ni de backend. Le stockage navigateur n'est pas une sauvegarde permanente.

## Méthodes
- Budget = Q × P / 1000 + charges fixes et autres charges HTVA ; réalisé = total HTVA de facture.
- Écart comparable = réalisé − budget, uniquement pour les lignes mensuelles appariées. Volume = (Qr − Qb) × Pb / 1000 ; prix = coût variable réel − Qr × Pb / 1000 ; charges = charges réelles − charges budget ; rapprochement = total facturé − total recalculé. Leur somme égale l'écart comparable.
- Complétude = nombre de couples site/énergie/mois budgétés et facturés / nombre de couples budgétés clôturés. Ne garantit pas l'exhaustivité des factures.
- Prévision = réalisé clôturé + budget restant × ratio réalisé/budget des trois dernières périodes mensuelles ; uniquement budgets complets et aucune ligne manquante ou hors budget jusqu'à la clôture. À décembre : réalisé complet. Prévision indicative, non normalisée météo.
- Critique : écart positif supérieur au seuil réglable (10 % par défaut), vigilance : dépassement inférieur ou égal au seuil, à risque : prévision en dépassement malgré écart clôturé non positif, à contrôler : données manquantes/hors budget. La comparaison de puissance nécessite une unité et un périmètre communs ; un écart ne justifie pas à lui seul un changement de contrat.

Sources : [Médiateur national de l'énergie — taxes professionnelles](https://www.energie-info.fr/pro/fiche_pratique/cspe-ticgn-cta-tva-toutes-les-taxes-sur-ma-facture/) et [structure de prix](https://www.energie-info.fr/fiche_pratique/prix-de-lelectricite-et-du-gaz-que-payons-nous/). Aucun taux de taxe ou prix automatique : utiliser les données contractuelles.

## Architecture / intégration BI
- index.html, finance.css : interface responsive
- finance-core.js : validation et calculs purs
- finance-ui.js : vues, stockage local, exports
- finance-xlsx.js : génération Office Open XML
- finance-import.js : lecture locale XLSX
- test-finance.cjs : `node test-finance.cjs` (calculs, alertes, validation, fichier Excel)
- Le CSV mensuel issu de la nouvelle application est importable dans SQL, Excel et Power BI. Les scripts Python, SQLite, DAX et données synthétiques de l'ancien pipeline restent **séparés** et ne sont pas chargés dans l'application. Voir [Power BI](POWERBI.md), [SQL](analyse.sql), [Performance](PERFORMANCE.md), [IA](IA.md). Ancienne entrée archivée : legacy-dashboard.html.

## Confidentialité
Données métier enregistrées exclusivement dans le navigateur, sans synchronisation. Les données synthétiques historiques sont uniquement des fixtures du dépôt, aucun fichier employeur.
