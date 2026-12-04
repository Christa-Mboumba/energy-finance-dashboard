-- Vue agrégée, utilisable par Power BI ou SQLite.
SELECT site, SUM(capex_eur) AS capex, SUM(opex_eur) AS opex, SUM(opex_eur-budget_opex_eur) AS ecart_budget, SUM(co2_t) AS emissions_t, SUM(co2_evite_t) AS evitees_t FROM reporting GROUP BY site ORDER BY opex DESC;

-- Suivi mensuel du portefeuille
SELECT periode,SUM(opex_eur) AS opex,SUM(budget_opex_eur) AS budget,SUM(co2_t) AS emissions_t FROM reporting GROUP BY periode ORDER BY periode;
