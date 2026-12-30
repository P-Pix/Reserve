# RÉSERVE

**Planifier les ressources du foyer, sans supposer que tout le budget est disponible aujourd'hui.**

Version 0.4.0 (stockage et auto-hébergement, qualification partielle) — prototype local du 30 décembre 2026. Logiciel libre (AGPL-3.0-or-later proposé). Français pour les documents métier ; code et contrats en anglais.

## Démarrer en local (Linux, Python 3.12, g++ avec C++20)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
make all
make test
make run
```
Ouvrir http://127.0.0.1:8000. Le scénario de démonstration comporte quatre périodes et trois produits. Modifier les besoins, les stocks, les prix et les budgets ; calculer le plan et sauvegarder une copie. Le serveur stocke les scénarios dans `data/reserve.sqlite3` par défaut. Aucun compte externe requis. Les bibliothèques nécessaires doivent pouvoir être téléchargées lors de l'installation.

**Attention : cette version est mono-installation, sans authentification ni isolation multi-foyer. Ne jamais l'exposer à Internet ni l'utiliser pour des données réelles sensibles.**  
Le mode Compose fournit une base PostgreSQL propre à l'instance, avec rôles distincts et migrations versionnées. Les tests PostgreSQL/Docker sont fournis, mais non exécutés dans cet environnement.

## Auto-héberger la démonstration avec Docker
```bash
python3 scripts/init_env.py
docker compose up -d --build
docker compose ps -a
curl -f http://127.0.0.1:8000/api/v1/ready
```
**Pour une installation V0.3 existante, ne pas recréer les secrets ni changer de volume : suivre le guide de migration et la sauvegarde préalable dans `docs/SELF_HOSTING.md`.** Le générateur refuse d'écraser `.env`. Le bootstrap prépare les rôles `reserve_owner` et `reserve_app` ; la migration doit réussir avant le lancement de l'API. La DB n'a pas de port publié et l'API est liée à la boucle locale. Une base dédiée externe est possible, via `RESERVE_DATABASE_URL` ou les paramètres `RESERVE_PG_*`. Voir `docs/V04_POSTGRESQL.md`. Aucun serveur central obligatoire ; l'opérateur paie et maintient son instance.

## Web, téléphone et PC
- Web responsive : même application et même API.
- Téléphone : PWA (manifest + service worker) installable dans les navigateurs compatibles ; en V0.4, le téléphone réel et l'installation ne sont pas qualifiés. Le calcul demande une connexion au serveur. Un accès distant sécurisé requiert les jalons sécurité.
- PC : PWA dans un navigateur compatible ; source C++ Qt6 WebEngine en `desktop/` pour une fenêtre autonome connectée au serveur ; build et installateurs non qualifiés.

## Ce que calcule le moteur
Le prix est en centimes entiers, les quantités en unités entières. Les crédits sont disponibles au début de la période ; les achats précèdent la consommation ; le stock ne peut être négatif ni dépasser sa capacité avant consommation. Le moteur minimise la dépense totale sur l'horizon parmi les solutions faisables dans le modèle déterministe. Il n'abaisse jamais les besoins saisis. Une limite de calcul donne un statut distinct de l'impossibilité. Aucun prix magasin en direct, aucune IA ni nutrition dans cette version.

## Nouveautés V0.4

- Migrations SQL 001 et 002, registre SHA-256, transactions et verrou de migration ; reprise de la table PostgreSQL historique sans réécriture du JSON.
- Séparation administrateur / propriétaire / rôle d'exécution ; aucun DDL PostgreSQL par l'API.
- Sonde `/api/v1/ready`, erreurs de stockage HTTP 503 sans détails de connexion.
- Générateur de secrets, import SQLite explicite (pas encore qualifié en PostgreSQL), guide de sauvegarde/restauration et intégration PostgreSQL/Compose en CI.
- ZIP intégral avec `README.md`, `Makefile`, `engine/`, `server/`, `web/` directement à sa racine.

33 tests locaux réussis ; 5 méthodes d'intégration PostgreSQL non exécutées. Voir `docs/QUALIFICATION.md`. Le moteur et les parcours Web V0.3 sont conservés.

## Nouveautés V0.3 (historique)

- Calendrier facultatif (dates civiles strictement croissantes) : les périodes restent des étapes ordonnées, sans consommation interpolée entre deux dates.
- Prix et disponibilité par période : saisir un prix positif ou laisser vide pour interdire l'achat de ce conditionnement à cette période. Sans calendrier de prix, le prix habituel s'applique.
- Stock minimum après la dernière consommation : contrainte supplémentaire, jamais une diminution des besoins.
- Le bouton « Exemple avec promotion » charge un cas reproductible à 4,50 € avec deux unités de réserve finale. Prix fictifs.
- Le moteur calcule les combinaisons de lots les moins coûteuses par quantité une seule fois par produit et période. R1 est toujours accepté ; l'API envoie R2. Les anciens scénarios JSON restent lisibles.
- Comparaison de plans à calendrier, besoins et stocks comparables ; les écarts sont simulés, pas des économies observées.

Voir `docs/V03_ENGINE.md` pour le contrat et `docs/QUALIFICATION.md` pour les résultats. Les PDF du dossier de lancement restent des documents historiques V0.1 ; leurs jalons ne constituent pas une qualification actuelle.

## Lire dans l'ordre
- `presentation/01_Dossier_de_lancement.pdf` — synthèse
- `presentation/02_Presentation_grand_public.pdf` — fiche publique
- `presentation/03_Presentation_partenaires.pdf` — fiche pilote
- `docs/PRODUCT.md` — cadrage et règles métier
- `docs/REQUIREMENTS.md` — besoins et critères
- `docs/ARCHITECTURE.md` — C++, API, clients, stockage
- `docs/ROADMAP.md`, `docs/CHECKPOINTS.md`, `docs/SUITE.md` — réalisation, validation et reprise
- `budget/README.md` — coûts, hypothèses, calculateur
- `docs/QUALIFICATION.md` — preuves et limites
- `docs/OPEN_SOURCE.md`, `docs/SELF_HOSTING.md`, `docs/SECURITY.md` — exploitation et publication

## Licence et contribution
Le choix AGPL-3.0-or-later est provisoire jusqu'à validation par le porteur de projet ; voir le texte complet `LICENSE`. Le code est destiné à être public sur GitHub ; le dépôt n'a pas été créé ni publié. Les contributions utiles sont bienvenues selon `CONTRIBUTING.md`. Les données des utilisateurs ne font pas partie du code libre.
