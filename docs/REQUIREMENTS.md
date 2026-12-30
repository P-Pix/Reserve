# Cahier des charges et trace de recette

Statuts : V = vérifié automatiquement ; P = partiel ; N = non réalisé ; A = analysé statiquement. Priorités Must/Should/Could.
Ne pas valider une fonction future sur un simple écran.

| ID | Besoin / exigence | Priorité | Recette observable / preuve | V0.1 |
|---|---|---|---|---|
| F01 | Définir budget initial et crédits datés par période | Must | Crédit tardif non dépensé avant disponibilité ; test_credit_not_spent_early | V |
| F02 | Stock initial, capacité, demande par période | Must | Recalcul invariant de stock dans assert_plan ; API 422 si incohérent | V |
| F03 | Plusieurs formats et prix de lots par article | Must | Choix du lot économique si possible ; test_bulk_when_affordable | V |
| F04 | Calcul exact multiproduit sans déficit | Must | Coût contre oracle indépendant sur 50 petites instances, invariant cash | V |
| F05 | Impossibilité distincte des limites | Must | test_infeasible_without_reducing_need et test_complexity_limit_is_not_infeasibility | V |
| F06 | Explication : période bloquante, détail des achats, cash, stock | Must | JSON vérifié ; écran implémenté, test visuel non exécuté | P |
| F07 | Sauvegarder, lister, ouvrir et supprimer un scénario | Must | SQLite persistance testée ; PostgreSQL non exécuté | P |
| F08 | Comparer deux scénarios, même besoin et stock | Should | Deux résultats côte à côte, différences de stock signalées | N |
| F09 | Catalogue de produits/format/prix et dates de validité | Should | Prix non daté signalé, sources utilisateur, promotion datée | N |
| F10 | Historique des achats et consommations réelles | Should | Enregistrement et recalage sans écraser historique | N |
| F11 | Export et suppression de données foyer | Must avant SaaS | Export JSON réimportable, test de suppression cascade | N |
| F12 | Modifier un scénario enregistré et révision optimiste | Should | Conflit de version contrôlé ; copie seule en V0.1 | N |
| F13 | Alertes locales de rupture / échéance | Could | Opt-in, sans notifier tiers, désactivation | N |
| F14 | IA assistance par OCR ticket/code-barres facultative | Could | Confirmation des unités, seuil d'incertitude, aucun appel tiers par défaut | N |
| F15 | PWA mobile et desktop | Must | Installer et ouvrir sur Android/iOS/navigateurs compatibles, clavier, tactile | P |
| F16 | Client PC Qt6 | Should | Compile Linux/Windows/macOS, TLS valide, mises à jour signées | A |
| N01 | Modèle SaaS multi-foyer, auth et RBAC | Must avant hébergement public | Tests d'accès inter-foyers, session, CSRF, réinitialisation | N |
| N02 | Auto-hébergement sur PostgreSQL dédié | Must | Compose, restauration d'un dump sur instance neuve | P |
| N03 | Pas de service central obligatoire | Must | Calcul local via serveur, pas d'appel cloud runtime dans les sources ; audit réseau | A |
| N04 | Limiter calculs et tailles des requêtes | Must | Limites d'instance et timeout testés partiellement ; quotas multi-compte futurs | P |
| N05 | Précision monétaire entière | Must | Fixtures/oracle et rejet flottants | V |
| N06 | Accessibilité et responsive | Must | WCAG 2.2 AA / audit mobile / lecteur d'écran, contrastes et clavier | P |
| N07 | Confidentialité, minimisation, rétention | Must | Cartographie traitements, droits data, journaux sans données sensibles | N |
| N08 | Exploitation et sauvegarde | Must | RPO/RTO validés par exercice ; documentation initiale | P |
| N09 | Code libre et build reproductible | Must | Licence complète, CI, versions verrouillées + SBOM à produire | P |
| N10 | Absence de conseils de privation | Must | Besoin immuable, messages neutres, test utilisateurs | P |
| N11 | Mise à jour/rollback | Must | Migration testée et retour arrière planifié | N |
| N12 | Délai de calcul mesuré | Should | p95 objectif 2 s sur jeu pilote de référence (à créer) | N |

## Environnements cibles
Linux serveur en priorité. PostgreSQL 17 proposé pour le package Compose (non qualifié ici). Web navigateurs récents ; mobile iOS/Android via PWA ; desktop Windows/macOS/Linux via PWA ou Qt6. Les trois clients doivent utiliser la même API/version et le même moteur. Ne pas maintenir trois bases de données clientes ; les données demeurent dans l'instance choisie.


## Différentiel de recette V0.3 (preuves récentes)

| ID | Extension / preuve | Statut |
|---|---|---|
| F01 | Dates civiles facultatives et strictement croissantes ; test_invalid_dates_and_schedules | V API, P UI |
| F03/F09 | Prix et indisponibilité par période, oracle daté ; catalogue externe et sources de prix non réalisés | P |
| F02 | Stock minimum final, test_final_stock_changes_optimum et test_final_stock_impossible | V moteur/API, P UI |
| F04/F05 | 150 instances exhaustives au total, 5 comparaisons MILP, limite distincte | V sur jeux exécutés |
| F07 | Conservation des JSON anciens et étendus ; test_dated_scenario_roundtrip | V SQLite, P global |
| F08 | Dates, besoins et stocks comparés, écart simulé, stock final différent signalé | A code, navigateur bloqué |
| F11 | Export du plan côté client (source seulement), pas d'export complet du foyer ni réimport validé | P |
| N12 | Profilage indicatif 3/6/14 périodes, pas de p95 sur un jeu représentatif | P |

Aucune promotion n'est récupérée automatiquement. Aucun changement de statut pour C2 à C6 sans preuve nouvelle. Les anciennes matrices sont historiques.
