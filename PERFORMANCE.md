# Performance avancée — Energy Finance

Données complémentaires fictives au grain site/mois ; surface constante par site, DJU de référence et réalisés, part chauffage estimée, relevés attendus/reçus. Les DJU ne proviennent pas d’une station météo et les relevés ne sont pas des données réellement collectées.

- Intensité annuelle kWh/m² = somme des consommations d'une année complète / somme des surfaces distinctes des sites ; même principe pour kgCO₂e/m² et €/m² (coût énergie seul). Dans le navigateur, la surface annuelle est Σ surface mensuelle / 12. Sélectionner une année entière ; ne pas sommer les surfaces mensuelles comme des surfaces distinctes.
- Correction chauffage illustrative : kWh corrigés = kWh hors chauffage + kWh chauffage × DJU référence / DJU réels ; si DJU réels = 0, aucune correction. Seule la part chauffage hypothétique est corrigée.
- Complétude = Σ relevés reçus / Σ attendus. Ce KPI concerne une collecte fictive distincte de la présence des lignes mensuelles.
- Plan d'action : avancement moyen non pondéré, actions terminées, retards par date de suivi, dépenses/budget, économies et CO₂e visés/constatés. Les valeurs constatées sont fictives, ne s'additionnent pas au reporting historique. Les modifications navigateur restent locales ; exporter CSV pour conserver les modifications. La base SQL conserve le cas initial.

Lancer python build.py : enrichit energy.sqlite avec performance_extra et action_plan, crée la vue performance_reporting et exports data/performance_reporting.csv et data/action_plan.csv. Dans Power BI, importer ces deux tables (ne pas joindre le plan au grain site/mois sans relation de dimensions). Le PBIP initial n'est pas modifié ; mesures DAX à créer et formater selon le périmètre annuel.
