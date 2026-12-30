# Checkpoints de passage (à cocher sur preuve)

## C0 — Décision produit
- [x] Cadrer objectif, modes SaaS et auto-hébergement.
- [x] Produire première architecture et licence proposée.
- [ ] Confirmer AGPL, nom disponible (marque, domaine, GitHub), rôle de mainteneur et budget maximal.
- [ ] Vérifier concurrence, brevets et nouveauté commerciale ; aucun brevet/nom validé.
- [ ] Entretien exploratoire avec 5 foyers volontaires, collecte minimale.
- [ ] Fixer indicateurs et règles de comparaison.
**Go** : problème confirmé + effort de saisie acceptable.

## C1 — Démonstrateur
- [x] Compilation C++20 Makefile avec warnings traités en erreurs.
- [x] Unité cash, besoins non modifiés, oracle indépendant 50 cas.
- [x] API / persistance SQLite et validations.
- [x] Source Web/PWA et JS syntaxiquement contrôlée.
- [ ] Vérifier écran et parcours navigateur réel (environnement sans exécutable Chromium).
- [x] Stock minimum final et disponibilité/prix par période : tests V0.3, oracle et MILP sur jeux bornés.
- [x] Profilage exploratoire 3/6/14 périodes : voir BENCHMARK_V03_LOG.txt ; aucune garantie générale.
- [ ] Qualifier les limites sur des scénarios réalistes plus larges, et parcours Web de comparaison/export. Les limites de complexité restent présentes.
**Go** : dossier + démo locale, jamais accès public.

## C2 — Auto-hébergement
- [x] Scripts de migration 001/002, bootstrap de rôles, sonde de disponibilité, import SQLite, génération de secrets et suite PG/Compose livrés (preuves locales seulement).
- [x] Non-régression locale V0.4 : 33 méthodes réussies, 5 méthodes PG non exécutées.
- [ ] Build Docker vierge sur Linux ; attendre DB, app en non-root.
- [ ] POST/GET/DELETE PostgreSQL et tests transactions, migration.
- [ ] Secrets générés, DB non exposée, rôle DB minimal.
- [ ] Dump chiffré, restauration dans seconde instance, version épinglée et rollback.
- [ ] Vérifier absence d'appel sortant à l'opérateur (audit réseau).
- [ ] Mesurer coût électrique et performance réelle.
**Go** : restaurer et migrer sans perte ; usage privé uniquement après protections adéquates.

## C3 — Sécurité multi-foyer
- [ ] Authentification, cookies sécurisés/HttpOnly/SameSite, CSRF, limitation de débit.
- [ ] Appartenance au foyer contrôlée serveur sur lecture/écriture/export/suppression et jobs.
- [ ] Tester IDOR inter-foyers, injection, XSS, droits insuffisants, expiration, concurrence, réinitialisation.
- [ ] CSP appropriée, TLS, headers, reverse proxy, secrets et rotation.
- [ ] Audit dépendances, SBOM, politique vulnérabilités ; revue externe selon risque.
- [ ] Registre traitements, information RGPD, durée de conservation, export/suppression, analyse d'impact si nécessaire.
- [ ] Backups, logs sans payload, quotas CPU/mémoire, résilience.
**Go** : aucune réserve bloquante, revue sécurité avant tout pilote distant.

## C4 — Clients
- [ ] Chromium et Firefox bureau, Safari, clavier, lecteur d'écran, axe, zoom, contraste.
- [ ] Android et iOS réels, PWA installabilité via HTTPS, portrait/paysage.
- [ ] Mode déconnecté : indication claire, ne pas afficher de plan périmé.
- [ ] Desktop Qt6 Linux puis Windows/macOS, TLS et serveur choisi, lien de téléchargement.
- [ ] Traductions, unités, euros et erreurs lisibles.
**Go** : parcours critiques qualifiés.

## C5 — Pilote solidaire
- [ ] Données synthétiques, puis consentement et information si collecte réelle.
- [ ] 5–10 foyers, 4 semaines, aucun engagement de dépense.
- [ ] Mesurer temps de saisie, taux de couverture, gains comparables, explication d'impossibilité.
- [ ] Accueillir les abandons et échecs, réviser hypothèses.
- [ ] Validation du porteur sur tarif SaaS optionnel, accès gratuit ou sponsoring.
**Go** : bénéfice observé sans dégradation des besoins.

## C6 — Publication et exploitation
- [ ] GitHub public, licence complète/mentions auteurs, contributions, versions taguées.
- [ ] CI sur Linux, releases reproductibles, dépendances figées, vulnérabilités corrigées.
- [ ] Publication README installation et support ; pas d'URL réelle inventée.
- [ ] Domaine, mentions/information, sauvegardes et CAPEX/OPEX validés.
- [ ] Test de charge, quotas, supervision, alertes, procédures incident et rollback.
- [ ] Prévoir coût support, capacité financière, processus fin de service/export.
- [ ] Validation de non-régression et décision de mise en production explicite.
**Go** : validation sécurité + finances + pilote. Toujours garder l'auto-hébergement possible.
