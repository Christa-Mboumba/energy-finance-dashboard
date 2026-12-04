# Journal de conception assistée par IA

## Démarche proposée et reproductible
1. Définir les décisions métiers : écarts budgétaires, rentabilité des travaux, maintenance et émissions.
2. Demander à l'IA un dictionnaire de données, un grain et des règles d'intégrité ; relire et valider avant ingestion.
3. Faire proposer des requêtes SQL et mesures DAX, vérifier les unités, agrégations et divisions par zéro.
4. Demander des cas de test (consommation nulle, facteur absent, doublon, économies négatives), exécuter les contrôles Python et analyser les erreurs.
5. Générer les synthèses à partir de KPI validés ; ne jamais demander au modèle d'inventer une valeur manquante.

Exemple de prompt réutilisable : « À partir du schéma et de la vue reporting, propose des requêtes d'écart budget et d'émissions par site. N'invente aucune colonne ; précise le grain et vérifie que les totaux se réconcilient. »

Contrôle humain requis avant publication professionnelle ; ne transmettre aucune donnée confidentielle à un service IA non autorisé. Aucun appel à un LLM en production dans cette version.
