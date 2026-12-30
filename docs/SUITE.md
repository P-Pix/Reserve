# Reprise autonome — prochain incrément

Point de départ : V0.1.0 ZIP intégral. Lire README, PRODUCT, REQUIREMENTS, ARCHITECTURE, ROADMAP, CHECKPOINTS et QUALIFICATION. Ne pas publier de service.

## V0.2 priorité 1 : robustesse du moteur et comparaison
1. Reproduire `make test` (13 tests) et tests navigateur si disponible.
2. Ajouter un oracle pour 3-4 produits petits, cas limites et tests property-based ; conserver invariants stricts, centimes.
3. Réduire stockage des trajectoires (backpointers), profiler temps/mémoire ; mesurer un jeu de 3, 6 et 14 périodes, tracer limites. Comparer solveur CP-SAT/MILP sans compromis sur la faisabilité.
4. Ajouter contrainte stock terminal ou comparer explicitement stocks de fin ; expliquer le premier besoin non satisfait sans proposer de réduire les besoins.
5. Dates/labels de périodes et offres datées, migration du contrat v1 avec compatibilité ou v2 documentée.
6. UI comparaison de deux plans avec même besoin et horizon, coût et stocks, état vide/chargement/erreur, export JSON.
7. Compiler et tester, sauvegarder preuve. Actualiser REQUIREMENTS, CHECKPOINTS, QUALIFICATION, ROADMAP, CHANGELOG et SUITE.

## V0.3 seulement ensuite
Démarrer PostgreSQL réel, migration versionnée et restauration testées. Durcir déploiement et CI. Aucun serveur public avant C3.

## Livraison
ZIP intégral versionné, pas de build/cache/DB/secrets inclus. Les éléments non exécutés doivent rester explicitement à vérifier. Ne jamais modifier les besoins pour rendre artificiellement un plan possible.
