# Reprise autonome — V0.4 / V0.5

Point de départ : ZIP intégral RÉSERVE V0.4.0 (fichiers du projet directement à la racine). Lire README, PRODUCT, REQUIREMENTS, V03_ENGINE, V04_POSTGRESQL, ARCHITECTURE, ROADMAP, CHECKPOINTS, SELF_HOSTING, QUALIFICATION. Conserver la charte, les sources et le style aéré. Aucun accès public ni donnée réelle sensible.

## Réserves V0.4 à lever en priorité

1. Vérifier le manifeste SHA-256 et reproduire les 33 tests locaux (dont la non-régression des 150 cas oracle). Ne jamais modifier les besoins pour rendre artificiellement un plan possible.
2. Exécuter sur PostgreSQL 17 réel les cinq méthodes `tests/test_postgres.py` (base vierge, concurrente, historique, rollback, privilèges, import, restauration). Utiliser un cluster jetable sans rôles `reserve_owner`/`reserve_app` préexistants. Activer `RESERVE_TEST_POSTGRES=1`, fournir `RESERVE_TEST_ADMIN_URL`, et les outils pg_dump/pg_restore de la même version ou `RESERVE_TEST_PG_CONTAINER`. Ne pas utiliser une base existante. Les jobs `postgres-integration` et `compose-smoke` de GitHub Actions doivent être verts ; aucun résultat de CI obtenu ici.
3. Tester le chemin de mise à niveau V0.3 Compose, et la restauration dans un deuxième **cluster** avec ses propres secrets ; vérifier exactitude des scénarios, propriétaires, ACL, RPO/RTO, et procédure de retour à V0.3. Valider chiffrement, rétention, coût énergétique et absence d'appel central. Ne pas retirer les réserves sans preuve.
4. Qualifier Chromium/Firefox, clavier, zoom, lecteurs d'écran, et le client Qt6 si disponible. Les changements moteur V0.3 restent à profiler sur jeux plus larges ; ne pas modifier la dépendance au solveur sans arbitrage.

## Incrément V0.5 : comptes et foyers

Après validation C2 (ou sous forme d'un chantier isolé sans ouverture réseau) : définir le contrat d'authentification et d'appartenance, migrations additives pour users/households/memberships, isolation par foyer et FK composites, politique de sessions et protection CSRF, contrôle serveur de toutes les routes y compris export/suppression, reprise explicite des scénarios de démo sans attribution silencieuse, tests de refus et expiration, limites et diagnostics. Conserver la possibilité d'une installation personnelle sans compte central. Protéger les secrets, minimiser les données, tester les mises à niveau. Pas de SaaS public sans C3.

## Livraison

Mise à jour des preuves, changelog, OpenAPI, matrice checkpoints, SHA-256, et ZIP intégral versionné **sans dossier englobant** (`Makefile`, `README.md`, `engine/`, `server/`, `web/` à la racine). Exclure les secrets, bases réelles, dumps, caches et binaires de compilation. Préserver les PDF historiques V0.1. Distinguer preuves exécutées, analyse statique et blocages. Ne pas déclarer une qualification PostgreSQL, Docker, navigateur ou Qt si elle n'a pas été exécutée.
