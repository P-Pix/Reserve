# Feuille de route 2027

Estimation de charge indicative pour un développeur solo à temps partiel. Les phases peuvent se chevaucher ; dates non contractuelles. Temps de travail valorisé séparément du cash.

| Version | Objectif | Travail estimé | Critère de sortie |
|---|---|---:|---|
| 0.1 | Socle technique, démo locale et dossier | Livré partiellement | Engine+API+SQLite testés, sources et réserves |
| 0.2 | Moteur robuste et UX de scénarios | 35–55 h | Oracle élargi, stock terminal, scénarios comparables, profilage et explications |
| 0.3 | Auto-hébergement reproductible | 25–45 h | Compose PostgreSQL testé, migrations et sauvegarde/restauration, doc d'instance |
| 0.4 | Comptes et multi-foyer | 50–80 h | Auth, isolation serveur, droits négatifs, export/suppression, secrets |
| 0.5 | PWA et PC qualifiés | 30–55 h | Android/iOS + navigateur bureau, clavier, lecteur d'écran ; Qt compilé |
| 0.6 | Pilote privé avec volontaires | 25–50 h | 5–10 tests consentis, résultats et retours, modèle de prix/stock révisé |
| 0.7 | SaaS bêta géré | 35–65 h | HTTPS, quotas, observabilité, sécurité, sauvegardes restaurées, support |
| 1.0 | Lancement public open source | 25–45 h | Checklist lancement intégralement validée, docs, releases signées, pilote concluant |

Total indicatif restant 225–395 h, hors corrections majeures, entretien et audit externe. À 8 h/semaine : environ 28–50 semaines. Ne pas viser une date de lancement au détriment de la sécurité.

## Arbitrages
- 0.2 avant IA : valider la décision utile avant de faciliter la saisie.
- 0.3 puis 0.4 : ne pas ouvrir un service tant que l'isolation n'est pas démontrée.
- 0.5 : un code d'interface commun, emballage natif seulement sur demande.
- 0.6 : si la saisie coûte plus de temps que le gain perçu, revoir le parcours avant de dépenser.
- 0.7 : cloud facultatif, pas de fonctions essentielles réservées au SaaS.
- After 1.0 : catalogue de prix opt-in/licites, OCR local, alertes, multi-devise ; alimentation séparée seulement après validation des règles.
