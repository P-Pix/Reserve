# Reprise autonome — V0.4

Point de départ : ZIP intégral RÉSERVE V0.3.0. Préserver les données de démonstration, la charte et le code lisible. Lire README, PRODUCT, REQUIREMENTS, V03_ENGINE, ARCHITECTURE, ROADMAP, CHECKPOINTS et QUALIFICATION. Aucun service public, aucune donnée réelle sensible.

## Prochain incrément : auto-hébergement

1. Reproduire les 24 tests, compiler le moteur C++20, valider le contrat R1/R2 et les 150 sous-cas oracle. Ne pas modifier les besoins pour rendre artificiellement un plan possible.
2. Mettre en place les migrations PostgreSQL versionnées et transactionnelles à partir du schéma existant, SQLite restant réservé au démonstrateur. Tester base vierge, mise à niveau, rollback documenté et conservation des scénarios V0.1–V0.3. Utiliser une base dédiée par instance ; pas de serveur de données central imposé.
3. Séparer rôle de migration et rôle d'exécution avec privilèges minimaux, secrets locaux, configuration validée, sonde de disponibilité. Ne pas exposer PostgreSQL sur l'hôte. Garder la boucle locale pour l'API non authentifiée.
4. Ajouter une suite d'intégration PostgreSQL (CRUD, concurrence, transactions, migrations), automatiser les tests en CI avec service PostgreSQL. Exécuter un build Compose vierge si Docker disponible.
5. Préparer et exécuter sauvegarde et restauration vers une instance de test indépendante ; vérifier l'intégrité, les procédures de rollback, les coûts supportés par l'opérateur. Aucun dump de données privées dans le ZIP.
6. Si navigateur disponible, exécuter `tests/browser_smoke.py`, y compris prix datés, stock final, export, comparaison et largeurs. Vérifier clavier, zoom, focus et lecteurs d'écran. Si bloqué, consigner le motif sans simuler un succès.
7. Évaluer des jeux plus grands et comparer au MILP ; profilage p95 et mémoire sur matériel représentatif. Ne pas transformer le solveur de recherche en dépendance obligatoire sans arbitrage.
8. Actualiser les preuves, le manifeste, la feuille de route et la documentation ; livrer un ZIP intégral versionné.

## Après auto-hébergement

V0.5 : comptes, sessions, isolation des foyers et sécurité. V0.6 : clients PWA et Qt6 qualifiés. V0.7 : pilote privé ; V0.8 : bêta SaaS. Pas de service exposé avant validation C3. Les numéros de version ont été décalés afin de terminer le moteur dans V0.3 ; les objectifs restent identiques. Les documents PDF V0.1 sont conservés à titre historique.
