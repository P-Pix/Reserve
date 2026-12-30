# V0.4.0 — stockage et auto-hébergement (incrément partiel)

## Périmètre

Moteur C++20, contrat des scénarios, Web, Qt et documentation historique conservés. SQLite demeure le stockage par défaut de démonstration. La cible PostgreSQL 17 doit disposer d'une base dédiée **et de deux rôles dédiés au cluster** ; une autre instance utilise son propre cluster. Aucun compte en ligne ou serveur central nécessaire. Pas encore d'authentification applicative ; uniquement des données fictives et une boucle locale.

## Séparation des responsabilités

| Principal | DDL | Scénarios | Registre des migrations | Administration |
|---|---|---|---|---|
| `reserve` (Compose, administrateur historique) | oui | oui | oui | bootstrap, sauvegarde/restauration |
| `reserve_owner` | schéma `reserve` | propriétaire | propriétaire | migrations uniquement ; pas de SUPERUSER, CREATEDB, CREATEROLE, REPLICATION, BYPASSRLS |
| `reserve_app` | non | SELECT/INSERT/DELETE seulement | SELECT seulement | API et import SQLite ; ni CREATE schéma/table/temp ni rôle propriétaire |

Le service API ne reçoit plus le secret administrateur. Les comptes de migration et de bootstrap ne sont pas utilisés par l'API. Les valeurs sont transmises en paramètres de connexion distincts (pas d'interpolation de mot de passe dans une URL Compose). Les rôles SQL ne remplacent pas les comptes utilisateurs V0.5. Le script bootstrap n'est utilisable que sur une base et un cluster dédiés : il modifie les droits PUBLIC du database/public schema et les secrets des rôles au niveau cluster. Ne pas l'utiliser sur une base ou des rôles partagés.

## Migrations

| Version SQL | Contenu | Compatibilité |
|---|---|---|
| 001 | Création de `reserve.reserve_scenario_v1` ou déplacement de `public.reserve_scenario_v1` | id, name, payload, created_at conservés exactement ; vérification colonnes, PK et JSON objet |
| 002 | Index `(created_at DESC, id)` | aucune modification du payload |

`server.bootstrap` effectue la préparation administrative dans sa propre transaction. Il transfère la propriété de la table historique au rôle propriétaire avant migration, si présente. `server.migrate` prend un verrou consultatif transactionnel, vérifie le préfixe exact du registre et applique les scripts SQL dans une transaction. Tout échec SQL annule le lot de migrations, **pas** le bootstrap précédent. SHA-256 des fichiers SQL, historique strict et versions contiguës. Aucun script appliqué ne doit être édité ; créer une nouvelle version. Une table cible non versionnée, un historique inconnu ou un ancien format inattendu sont des erreurs, jamais une raison d'effacer des données. Délai de connexion 5 s, verrou 5 s, instruction runtime 10 s, migration 60 s par instruction. Arrêter V0.3 avant bootstrap/migration ; ne pas lancer deux mises à niveau administratives simultanées.

Le serveur n'exécute pas de DDL PostgreSQL. Il refuse de démarrer avec un rôle incorrect, un registre différent ou une table incompatible. `/api/v1/health` reste la sonde de vie (contrat ancien, version 0.4.0) ; `/api/v1/ready` est la sonde de disponibilité du stockage. Une erreur de DB retourne HTTP 503 sans DSN ou détails SQL au client. Les anciennes routes et le JSON des scénarios ne changent pas. SQLite initialise toujours sa propre table locale. Aucun chiffrement applicatif des données au repos.

## Import SQLite (option explicite)

`python3 -m server.import_sqlite /chemin/vers/copie.sqlite3` avec une connexion PostgreSQL `reserve_app` déjà migrée. Arrêter le serveur SQLite et prendre une copie cohérente au préalable ; la source est ouverte en lecture seule. Les UUID, noms, dates et JSON sont validés ; une seule transaction PostgreSQL. Les lignes strictement identiques sont ignorées ; un UUID en conflit ou un payload invalide annule l'import. Ne jamais modifier automatiquement une ligne existante. En cas de panne pendant COMMIT, contrôler l'état de la cible et relancer : l'opération compare les lignes existantes. Cet import est fourni, pas encore validé contre un serveur réel.

## Contrats de qualification

- PG-01 : démarrage vierge, refus runtime avant migrations, deux migrateurs concurrents puis réexécution sans nouvelle version.
- PG-02 : CRUD et plan par API, stockage concurrent, rollback d'un doublon, DDL/TEMP/UPDATE/TRUNCATE/SET ROLE refusés.
- PG-03 : migration de la table historique, comparaison stricte du contenu et des métadonnées.
- PG-04 : JSON historique invalide => rollback, registre altéré => refus runtime et migration.
- PG-05 : import SQLite identique, conflits et rollback ; source inchangée.
- PG-06 : dump logique dans une autre base de test, propriétaires et droits utilisables ; comparaison complète des lignes et du registre ; modification cible sans modification source.
- DC-01 : image construite, app non-root, DB non publiée, calcul/CRUD et persistance après restart, archive de sauvegarde lisible.

Les tests PG sont regroupés en cinq méthodes dans `tests/test_postgres.py`. Le test de restauration utilise une autre **base** dans le même cluster jetable ; l'exercice opérateur en `SELF_HOSTING.md` vise un autre cluster. GitHub Actions doit exécuter les jobs `postgres-integration` et `compose-smoke` ; les résultats ne sont pas encore disponibles. Ne pas considérer les tests locaux SQLite comme des preuves PostgreSQL.
