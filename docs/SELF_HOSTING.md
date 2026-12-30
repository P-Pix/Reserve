# Auto-hébergement et SaaS

**V0.4 : prototype local non authentifié, sans isolation multi-foyer. Aucune exposition réseau publique ; utiliser uniquement des scénarios fictifs.** PostgreSQL/Compose sont implémentés mais la qualification réelle reste bloquée dans l'environnement de livraison. Voir `V04_POSTGRESQL.md` et `QUALIFICATION.md`.

## Responsabilité

| Domaine | Instance personnelle | SaaS géré (cible) |
|---|---|---|
| Serveur, matériel, Internet, énergie | Opérateur personnel | Opérateur SaaS |
| Base, comptes, sauvegardes, mises à jour | Opérateur personnel | Opérateur SaaS |
| TLS, accès distant, DNS | Opérateur personnel | Opérateur SaaS |
| Données et export | Sous contrôle de l'instance | Sous contrôle du titulaire + obligations de l'opérateur |
| Moteur et code | Même code libre accessible | Même code libre accessible |
| Assistance | Communauté ; pas de SLA | Offre selon conditions à définir |

Pas de redevance logicielle obligatoire pour l'installation libre. Coûts d'énergie, de disque, d'hébergement, de maintenance et de connexion à la charge de l'opérateur. Aucun service central de licence, base ou IA nécessaire pour le calcul. Les images et dépendances sont téléchargées à l'installation ; audit réseau complet et épinglage digest restent à faire.

## SQLite (démonstration locale)

Installer C++20, Python et dépendances ; `make run` sur localhost. Les scénarios sont dans `data/reserve.sqlite3`. Arrêter le serveur avant copie de ce fichier ; réserver une destination protégée. Ne jamais commiter DB ni .env. SQLite n'est pas l'architecture SaaS cible.

## Première installation PostgreSQL (Linux avec Docker Compose v2)

Utiliser un dossier projet vide/extrait, PostgreSQL 17 et les images du projet. Les secrets ne sont pas intégrés à l'archive.

```bash
python3 scripts/init_env.py  # cree .env en 0600, refuse un fichier existant
docker compose up -d --build
docker compose ps -a
docker compose logs bootstrap migrate app
curl -f http://127.0.0.1:8000/api/v1/ready
```

Le service `bootstrap` et `migrate` doivent terminer avec code 0. L'API n'est lancée qu'après la réussite des deux. Ouvrir http://127.0.0.1:8000 ; tester l'exemple, enregistrer, redémarrer l'app puis rouvrir le scénario. La DB n'a pas de port publié ; l'API est liée à 127.0.0.1 sur l'hôte. Ne pas élargir le binding. Le mot de passe admin est celui du premier démarrage de PostgreSQL, et n'est pas changé automatiquement lorsque .env change. Les mots de passe des rôles sont définis lors du bootstrap ; arrêter l'app pendant une rotation et recréer les services avec leurs nouveaux secrets. Protéger .env, les accès Docker et les sauvegardes ; Docker inspect peut exposer les variables aux administrateurs de l'hôte. Ne jamais publier les logs administratifs ou activer une journalisation SQL verbeuse pendant le bootstrap.

## Mise à niveau depuis V0.1–V0.3 PostgreSQL

Préconditions : base dédiée, nom du projet Compose et volume originaux identifiés, ancienne app arrêtée, copie de la version et de la configuration conservée hors dépôt, espace disque suffisant, sauvegarde antérieure à la migration restaurée sur une cible de test. L'ancien service `reserve` était administrateur de sa DB. Ne pas changer son mot de passe existant pour cette étape.

1. Dans le dossier **ancien**, arrêter l'app : `docker compose stop app`. Sauvegarde pré-migration (ancienne table dans `public`, donc dump de la base entière) :
   ```bash
   umask 077
   # Choisir un nouveau chemin, jamais un fichier existant.
   (set -C; docker compose exec -T db pg_dump -U reserve -d reserve -Fc > reserve-pre-v04.dump)
   sha256sum reserve-pre-v04.dump
   ```
   Chiffrer et vérifier par restauration indépendante ; garder un exemplaire hors de la machine.
2. Extraire V0.4 dans une **copie** du dépôt, ne pas effacer l'ancien volume. Reprendre le nom de projet Compose (`-p` ou `COMPOSE_PROJECT_NAME`) et le `.env` historique. Ajouter `RESERVE_OWNER_PASSWORD` et `RESERVE_APP_PASSWORD`, deux secrets uniques de 64 caractères hexadécimaux, générés localement. `chmod 600 .env`. Ne pas recopier une ancienne DB de production dans des tests.
3. Lancer `docker compose up -d --build`, vérifier codes de sortie bootstrap/migrate et `/api/v1/ready`. Comparer les scénarios avant/après, notamment les dates/prix par période ; le payload reste texte JSON intact.
4. En cas d'échec, arrêter l'app. Le lot SQL est transactionnel, mais la préparation administrative peut avoir été validée séparément. Ne pas réinitialiser les tables ou éditer le registre à la main. Après diagnostic, rejouer la migration ou restaurer le dump pré-migration avec l'ancien code/configuration sur une **instance distincte**. Basculer seulement après contrôle des données. V0.3 ne sait pas lire la table déplacée ; un simple retour au binaire V0.3 n'est pas un rollback.

## Sauvegarde V0.4

```bash
mkdir -m 700 backups
scripts/backup_postgres.sh backups/reserve-2027-01-01.dump
```

Remplacer le nom par la date réelle. Le script utilise `pg_dump -Fc --schema=reserve`, puis `pg_restore --list`, crée l'archive sans écrasement et affiche son SHA-256. La lecture de la TOC n'est pas une preuve de restauration. Le dump contient potentiellement tous les scénarios et les ACL/possesseurs ; il n'est **pas chiffré**. Stocker le hash et une copie chiffrée hors machine, protéger les clés séparément et vérifier périodiquement la restauration. Les rôles globaux et la configuration serveur ne figurent pas dans le dump ; conserver séparément la procédure et les secrets protégés. RPO 24 h et RTO 4 h sont des objectifs à tester, pas des engagements.

## Répétition de restauration vers un autre cluster Compose

Ne pas utiliser le projet d'origine ou un volume existant. Réserver un **nouveau** nom de projet. Générer des secrets indépendants :

```bash
python3 scripts/init_env.py --output .env.restore
# Verifier qu'aucune instance reserve-restore n'existe deja.
docker compose -p reserve-restore --env-file .env.restore up -d db
# Attendre pg_isready sur la nouvelle DB.
docker compose -p reserve-restore --env-file .env.restore run --rm --no-deps bootstrap python -m server.bootstrap --prepare-restore
docker compose -p reserve-restore --env-file .env.restore exec -T db pg_restore -U reserve -d reserve --exit-on-error --single-transaction < backups/reserve-2027-01-01.dump
docker compose -p reserve-restore --env-file .env.restore run --rm --no-deps migrate
docker compose -p reserve-restore --env-file .env.restore run --rm --no-deps app python -c 'from server.storage import Store; s=Store(); s.initialize(); print(len(s.list()))'
```

Le bootstrap `--prepare-restore` crée les rôles et les droits de connexion, **pas** le schéma `reserve`, pour permettre au dump de recréer schéma, propriétaires et ACL. Le dump doit être de confiance ; ne jamais restaurer une archive arbitraire en administrateur. Le test de liste est limité aux 100 scénarios récents, pas un comptage global : comparer également `SELECT count(*) FROM reserve.reserve_scenario_v1`, les UUID, le contenu des payloads et le registre avec la source, et faire un calcul/CRUD via l'API restaurée. Éviter la collision du port 8000 en n'ouvrant pas la seconde app ou en arrêtant temporairement la première. Conserver les preuves d'intégrité sans données privées. Aucune commande automatique de destruction de volume dans ce guide.

## Base PostgreSQL fournie par l'opérateur (hors Compose)

Créer un **cluster ou une instance dédiée**, PostgreSQL 17 avec une base dédiée. Exécuter `python3 -m server.bootstrap` avec la connexion administrateur, `RESERVE_BOOTSTRAP_CONFIRM=dedicated-instance`, les deux secrets de rôle, puis `python3 -m server.migrate` avec `reserve_owner`. Lancer l'API avec `reserve_app`. `RESERVE_DATABASE_URL` accepte une URI PostgreSQL/conninfo correctement encodée ; alternative : `RESERVE_PG_HOST`, `RESERVE_PG_PORT`, `RESERVE_PG_DATABASE`, `RESERVE_PG_USER`, `RESERVE_PG_PASSWORD`. Ne pas mélanger les deux. Pour une base distante, configurer et vérifier TLS côté libpq via URI `sslmode=verify-full` et CA appropriée ; ne pas désactiver la vérification. Aucun bootstrap automatique au démarrage API. Voir `V04_POSTGRESQL.md` pour les privilèges et l'import SQLite.

## Accès distant et sécurité

En V0.4, boucle locale seulement. Ne pas ouvrir de port réseau ou de reverse proxy public. L'accès téléphone réel nécessite auth/TLS ou un environnement de test contrôlé sans données personnelles ; la PWA nécessite HTTPS hors localhost. Pas de certificat invalidé côté client. Avant accès réel : checkpoints C2/C3, proxy TLS, authentification, isolation foyers, quotas, base privée, limites mémoire/CPU, backups chiffrés, mises à jour de sécurité et supervision. L'opérateur SaaS ne devra pas être nécessaire à l'opérateur privé.
