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
