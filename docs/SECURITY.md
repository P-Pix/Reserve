# Sécurité, confidentialité et risques

**V0.4 : démo locale sans login, sans isolation multi-foyer et sans promesse de conformité.** Interdiction de publier le service. Ne saisir que du fictif. La persistance n'est pas chiffrée par l'application.

## Menaces et mesures projetées
| Menace | Mesure actuelle | Avant pilote distant |
|---|---|---|
| Accès tiers aux scénarios | localhost | Auth et autorisation foyer sur tous endpoints |
| Accès croisé / IDOR | Pas de multi-foyer | Tests négatifs API et DB, FK tenant, contrôle export |
| Modification cross-origin | Contrôle d'origine rudimentaire | Sessions sécurisées et CSRF, politique CORS stricte |
| DoS calcul | Taille déclarée 64 kB, limites moteur, 2 slots par processus, timeout | Limite réelle proxy/body, jobs cancellables, quotas, sandbox worker, mesure mémoire |
| Injection SQL | Requêtes paramétrées ; rôles SQL séparés et migrations fournis | Qualification réelle des privilèges et audit |
| XSS | DOM textContent, pas de CDN | CSP, audit navigateur, test données malveillantes |
| Perte de donnée | Stockage local, script dump sans écrasement et guide | Chiffrement, copie hors site, restauration qualifiée |
| Mauvais prix/plan interprété comme garantie | Prix utilisateur, statut, besoins imposés | Explications et dates, tests terrain |
| Fuite d'informations financières | Pas d'API bancaire ni logs métier | Minimiser, chiffrer transport, rétention et suppression |
| Dépendances | Bornes de versions, CI proposée | Lockfiles, SBOM, scan, patch et release signée |

## Exploitation cible
RPO pilote visé 24 h, RTO 4 h, à vérifier par exercice. Journaux de requêtes sans budget, stock, nom ni corps ; accès admin audité ; alerte saturation CPU/mémoire, 5xx, échec des backups. Processus incident et notification selon obligations applicables (à confirmer juridiquement). Données utilisateurs jamais distribuées sur GitHub. Pas de publicité ni collecte comportementale imposée. L'auto-hébergement n'implique pas que l'instance soit automatiquement sécurisée.

## Privacy by design
Ne demander que l'enveloppe de budget allouée, pas le salaire ni relevé bancaire. Au pilote : notices, finalités, base légale, minimisation, conservation définie, export/suppression, gestion des droits, analyse d'impact au besoin. Référence CNIL : https://www.cnil.fr/fr/securite-encadrer-les-developpements-informatiques. Faire valider les obligations applicables avant lancement.
