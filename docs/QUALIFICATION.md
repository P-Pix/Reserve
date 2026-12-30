# Qualification V0.4.0 — stockage et auto-hébergement (partielle)

Référence : ZIP V0.3 intégral ; manifeste SHA-256 contrôlé avant extraction. 24 méthodes de test V0.3 exécutées avec succès avant modification (`TEST_BASELINE_V03_V04_LOG.txt`). Travail sur une copie isolée. Aucun serveur public, aucune donnée réelle. Moteur C++ et fichiers Web principaux identiques octet pour octet à V0.3 ; seul le cache du service worker est versionné.

| Contrôle | Statut | Preuve / réserve |
|---|---|---|
| Compilation C++20 Makefile et CMake | VALIDÉ | TEST_V04_LOG.txt, BUILD_V04_LOG.txt |
| Suite locale V0.4 | VALIDÉ | 38 méthodes recensées, 33 réussies, 5 ignorées (PG opt-in) ; aucun échec local |
| Moteur et régression V0.3 | VALIDÉ | 150 instances oracle incluses dans les tests existants ; moteur inchangé |
| SQLite, transactions, readiness et erreur 503 | VALIDÉ | test_storage.py et tests API ; panne simulée par suppression de table dans une DB jetable, reprise vérifiée |
| Configuration et secrets | VALIDÉ localement | Validation de paramètres, secrets distincts, droits 0600, refus d'écrasement, politique de mot de passe |
| Validation de métadonnées import SQLite | VALIDÉ localement | test_validate_sqlite_import_metadata ; transfert réel vers PG non exécuté |
| PG-01 à PG-06 | BLOQUÉ | 5 méthodes d'intégration livrées ; PostgreSQL 17 et psycopg absents ; apt-get update sans accès réseau |
| DC-01 | BLOQUÉ | Docker absent ; Compose et workflow YAML analysés syntaxiquement, pas exécutés |
| Scripts sauvegarde/restauration | ANALYSÉ STATIQUEMENT | Syntaxe shell OK ; pas de dump/restauration réelle ni chiffrement qualifié |
| OpenAPI | GÉNÉRÉ | docs/openapi-v1.json depuis FastAPI, nouvelle route additive /ready |
| JS / Python / YAML | VALIDÉ syntaxiquement | BUILD_V04_LOG.txt ; validation YAML n'est pas validation Docker/GitHub |
| Clients, navigateur, accessibilité et Qt6 | À VÉRIFIER | Pas de nouvelle exécution navigateur/Qt dans cette version |
| Authentification, isolation foyers, TLS, déploiement public | NON RÉALISÉ | C3 reste bloquant ; C2 incomplet |

**Avis :** incrément V0.4 livré pour qualification locale et en CI. Ne pas déclarer PostgreSQL/Compose opérationnels sans exécution des tests sur un cluster PostgreSQL 17 jetable. Ne pas migrer une instance contenant de vraies données à partir de cette seule qualification. Ne pas exposer l'API sur Internet. Voir V04_POSTGRESQL.md et SUITE.md.

---

Les résultats ci-dessous sont historiques, non reportés comme validations nouvelles.

# Qualification V0.3.0

Environnement : Linux-6.18.64-x86_64-with-glibc2.41, Python 3.13.5, FastAPI 0.128.2, Pydantic 2.13.5, SciPy 1.17.0. Tests sur une copie isolée du ZIP V0.2. Les documents et preuves antérieurs restent historiques.

| Contrôle | Statut | Preuve |
|---|---|---|
| Référence V0.2 | VALIDÉ | 14 tests avant modification, TEST_BASELINE_V02_LOG.txt |
| Compilation C++20 Makefile + warnings-as-errors | VALIDÉ | TEST_V03_LOG.txt |
| Moteur, API, SQLite | VALIDÉ | 24 méthodes, dont 150 sous-cas oracle ; TEST_V03_LOG.txt |
| Stock terminal, prix par période, indisponibilité | VALIDÉ moteur/API | Tests positifs, négatifs et 60 nouvelles instances exhaustives |
| Compatibilité | VALIDÉ sur cas testés | Entrées R1 historiques, JSON ancien et étendu sauvegardés ; API v1 additive |
| Exemple promotion | VALIDÉ moteur | 450 cents, solde 50 cents, stock final 2 |
| UBSan | VALIDÉ sur tests exécutés | TEST_V03_UBSAN_LOG.txt ; tests CLI directs R1 et invalide utilisent encore binaire normal, les autres calculs passent par le binaire instrumenté |
| CMake moteur | VALIDÉ | CMAKE_V03_LOG.txt |
| Benchmark + MILP indépendant | VALIDÉ sur 5 scénarios | BENCHMARK_V03_LOG.txt ; 5 mesures médianes par scénario natif, modèle MILP vérifié ; pas de conclusion universelle |
| Mémoire | PARTIELLEMENT VALIDÉ | un échantillon de RSS sur 14 périodes par version, aucune réduction revendiquée |
| JavaScript | ANALYSÉ STATIQUEMENT | node --check app.js et sw.js réussis ; aucun succès de rendu prétendu |
| Chromium bureau/mobile simulé | BLOQUÉ | BROWSER_V03_LOG.txt : politique environnementale ERR_BLOCKED_BY_ADMINISTRATOR ; test étendu fourni |
| Qt6 | BLOQUÉ | QT_V03_LOG.txt : Qt6Config.cmake absent |
| PostgreSQL/Compose | NON EXÉCUTÉ | Docker, serveur PostgreSQL et psycopg non disponibles ; fichiers antérieurs conservés |
| PWA, accessibilité, SaaS multi-foyer | À VÉRIFIER | aucun test sur appareils réels, aucun audit sécurité production |

**Avis :** incrément moteur validé pour expérimentation locale et données fictives. C1 reste partiellement qualifié ; C2–C6 non validés. Pas de publication SaaS, pas de déploiement public. Le prochain incrément porte sur PostgreSQL et la reprise d'instance.

## Historique des qualifications antérieures

# V0.2.0 qualification

14 automated tests passed (90 oracle instances total). Browser smoke attempted: ERR_BLOCKED_BY_ADMINISTRATOR. Visual rendering, comparison and export interactions remain unqualified. PostgreSQL, Qt and public SaaS remain unqualified. No measured memory improvement claimed. Previous evidence below is historical V0.1 only.

# Qualification de la V0.1

Environnement de test : Linux, g++ Debian 14.2.0, Python 3.12.16, FastAPI 0.141.1 / Pydantic 2.13.4. Date de livraison : 30/12/2026.

| Contrôle | Statut | Preuve |
|---|---|---|
| Compilation g++ C++20 -Wall -Wextra -Wpedantic -Werror | VALIDÉ | make all terminé |
| Moteur / API / stockage SQLite | VALIDÉ | make test : 13 méthodes, 50 sous-cas random oracle |
| Scénario pilote 4 périodes / 3 produits | VALIDÉ | total optimal 1950 centimes ; 750 centimes restants |
| Protocole natif invalide | VALIDÉ | test_bad_native_input |
| Statut limite vs infaisabilité | VALIDÉ | tests dédiés |
| Syntaxe app.js / sw.js | VALIDÉ | node --check |
| Smoke test navigateur | BLOQUÉ | Chromium /usr/bin/chromium est un lanceur dont l'exécutable /usr/lib/chromium/chromium est absent ; script fourni, aucun succès visuel revendiqué |
| Docker / PostgreSQL | À VÉRIFIER | Docker/psycopg non disponibles ici ; configuration analysée uniquement |
| CMake / Qt6 | À VÉRIFIER | CMake absent ; source fournie |
| PWA installation mobile / accessibilité | À VÉRIFIER | assets et média CSS présents ; appareils non disponibles |
| CI GitHub | À VÉRIFIER | workflow fourni, dépôt non publié |
| Sécurité production / tenant | NON RÉALISÉ | démo locale sans auth |
| Dépendances figées / SBOM | NON RÉALISÉ | contraintes de versions seulement |
| Test charge / disponibilité | NON RÉALISÉ | limites de moteur seulement |

Voir TEST_LOG.txt pour la sortie complète. Un avertissement de dépréciation de TestClient/httpx apparaît sous les versions installées, sans échec ; revoir les dépendances avant release. Pas de garantie de compatibilité des dépendances futures. Ne pas publier cette version en SaaS.

Contrôle supplémentaire : compilation du moteur avec UndefinedBehaviorSanitizer (UBSan, arrêt en cas d'erreur), exécution des mêmes 13 méthodes avec RESERVE_ENGINE pointant vers le binaire instrumenté (le test CLI invalide appelle le binaire normal). 13 réussites, aucun diagnostic UBSan rapporté. Voir TEST_UBSAN_LOG.txt. Ce contrôle ne remplace ni ASan ni un audit de sécurité.
