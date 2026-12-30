# Politique open source (proposition à confirmer)

Licence recommandée : GNU Affero General Public License v3 ou ultérieure (AGPL-3.0-or-later). Elle permet l'utilisation, la modification et la redistribution sous ses conditions, y compris à des fins commerciales. La section 13 prévoit l'offre du code source correspondant aux utilisateurs interagissant à distance avec une version modifiée. Ce n'est pas le domaine public ni une interdiction de SaaS commercial. Texte complet dans LICENSE ; référence https://opensource.org/license/AGPL-3.0. Le porteur devra confirmer le choix avant mise en ligne.

Le SaaS vendu est l'hébergement, la maintenance, la disponibilité et éventuellement l'assistance ; le code et les fonctionnalités essentielles restent accessibles aux auto-hébergeurs. Pas de verrouillage artificiel ni de licence par instance. Données de chaque foyer/opérateur exclues du dépôt ; le nom, les logos, les données tierces et dépendances peuvent nécessiter des droits distincts. Vérifier disponibilité du nom RÉSERVE et droits avant création du dépôt.

## Préparer GitHub (non créé par cet assistant)
- Choisir compte/organisation et nom de dépôt, vérifier disponibilité.
- Créer dépôt public après validation licence, audit des fichiers, suppression DB/secret.
- `git init -b main`; `git add .`; `git diff --cached --stat`; commit et tag v0.1.0 après vérification ; configurer la remote réelle soi-même.
- Protéger main par CI/revue ; activer signalement privé vulnérabilités, Dependabot, scanning si disponibles.
- Publier des sources et instructions reproductibles ; fournir le code correspondant et notices de dépendances avec chaque distribution.
- Mise à jour de versions, changelog, documentation et modèle de contribution.

## Modèle économique
Auto-hébergement gratuit côté projet ; opérateur prend en charge matériel, énergie, DB et maintenance. SaaS : gratuité de base ou sponsor, hébergement géré facultatif ; prix à tester, pas de fonctionnalités essentielles réservées. Ne pas monétiser les données de foyers.
