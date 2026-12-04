# Indicateurs et objectifs

Les objectifs proposés dans le module sont fictifs, modifiables et non réglementaires. Les agrégations utilisent les sommes des numérateurs et dénominateurs, jamais la moyenne des ratios individuels. Si le dénominateur est nul, l’indicateur est non calculable.

| Indicateur | Formule | Sens |
|---|---|---|
| Réduction énergétique | 100 × (Σ kWh référence − Σ kWh réel) / Σ kWh référence | Plus haut |
| Réduction carbone | 100 × Σ CO₂e évité / Σ CO₂e référence | Plus haut |
| Écart budget | 100 × (Σ OPEX − Σ budget) / Σ budget | Plus bas |
| Retour simple | Σ CAPEX / Σ économies annuelles | Plus bas |
| CAPEX par tonne annuelle évitée | Σ CAPEX / Σ tCO₂e évitées annuellement | Plus bas |

Les deux derniers ratios concernent uniquement les données au grain annuel du projet d'investissement. Aucun ratio ne prouve une économie vérifiée ; référence simulée sans correction climatique, tarifs et facteurs constants, pas de carbone des travaux. Les indicateurs et cibles du module web n'ont pas été ajoutés aux visuels PBIP existants ; les mesures DAX ci-dessous permettent de les recréer.

```dax
Reduction energie pct = DIVIDE(SUM(Reporting[kwh_reference])-SUM(Reporting[kwh_reel]),SUM(Reporting[kwh_reference]))
Reduction carbone pct = DIVIDE(SUM(Reporting[co2_evite_t]),SUM(Reporting[co2_t])+SUM(Reporting[co2_evite_t]))
Ecart budget pct = DIVIDE(SUM(Reporting[opex_eur])-SUM(Reporting[budget_opex_eur]),SUM(Reporting[budget_opex_eur]))

```
Formater les trois premières mesures en pourcentage dans Desktop.
