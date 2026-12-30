# Auto-hébergement et SaaS

## Responsabilité
| Domaine | Instance personnelle | SaaS géré (cible) |
|---|---|---|
| Serveur, matériel, Internet, énergie | Opérateur personnel | Opérateur SaaS |
| Base de données, comptes, sauvegardes, mises à jour | Opérateur personnel | Opérateur SaaS |
| TLS, accès distant, DNS | Opérateur personnel | Opérateur SaaS |
| Données et export | Sous contrôle de l'instance | Sous contrôle du titulaire + obligations de l'opérateur |
| Moteur et code | Même code libre accessible | Même code libre accessible |
| Assistance | Communauté ; pas de SLA | Offre selon conditions à définir |

Pas de frais obligatoires vers le projet pour l'installation libre ; coûts énergétiques/hébergement externes restent chez l'opérateur. Aucun service central de licence, base ou IA nécessaire pour le calcul.

## SQLite (démonstration locale)
Installer C++20, Python et dépendances ; `make run` sur localhost. Les scénarios sont dans `data/reserve.sqlite3`. Arrêter le serveur avant copie de ce fichier ; réserver une destination protégée. Ne jamais commiter DB ni .env. SQLite n'est pas l'architecture SaaS cible.

## PostgreSQL (Compose non qualifié)
1. Copier .env.example, renseigner un secret unique hexadécimal (voir README).
2. `docker compose up -d --build`; `docker compose ps` et logs ; DB inaccessible depuis l'extérieur.
3. Vérifier `curl http://127.0.0.1:8000/api/v1/health`, charger exemple, sauvegarder et rouvrir ; redémarrer puis contrôler.
4. Sauvegarder (opérateur) : `docker compose exec -T db pg_dump -U reserve -d reserve -Fc > reserve-backup.dump`. Chiffrer/contrôler accès, copie hors machine.
5. Tester restauration sur une deuxième installation isolée et base vide ; `pg_restore --exit-on-error --no-owner -U reserve -d reserve` en alimentant le dump via stdin dans le conteneur de destination. Ne jamais écraser une base vivante. La commande seule ne prouve pas une restauration validée.
6. Mettre à jour à partir d'une version taguée, sauvegarde préalable, lecture notes de migration, tests locaux. `docker compose down` ne supprime pas le volume par défaut ; ne jamais ajouter `-v` sans intention de supprimer les données.
7. Le Dockerfile et le fichier Compose sont un socle, pas une infrastructure publiable. Utiliser une base dédiée avec rôle propriétaire limité à l'application pour la démo ; séparer rôle migration et runtime en production.

## Accès distant
En V0.1 uniquement boucle locale. Ne pas ouvrir de port réseau ou reverse proxy public. L'accès téléphone réel nécessite l'étape auth/TLS ou un environnement de test contrôlé sans données personnelles ; la PWA nécessite HTTPS hors localhost. Aucun certificat invalidé par le client.
Lorsque les checkpoints sécurité seront terminés : proxy TLS, authentification, quotas, base privée, limites mémoire/CPU, backups chiffrés, mises à jour de sécurité et supervision. L'opérateur SaaS ne devra pas être nécessaire à l'opérateur privé.
