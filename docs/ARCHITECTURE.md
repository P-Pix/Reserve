# Architecture et décisions

## Topologie cible
```text
Web responsive       PWA Android/iOS       Qt6 desktop
       \                  |                    /
         HTTPS / API versionnée, même instance
                        |
              Reverse proxy + contrôle accès       (cible)
                        |
              Services Python / FastAPI
            /                            \
  PostgreSQL dédié                 moteur C++20
  (scénarios/foyers)                worker borné
```
Une instance SaaS opérée par le projet et les instances auto-hébergées sont indépendantes. Pas de DB commune, synchronisation imposée, licence serveur ni appel IA obligatoire. Un utilisateur sélectionne l'URL de son instance, jamais automatiquement une autre. Le SaaS est un futur mode d'exploitation du même code ouvert.

## V0.4 : PostgreSQL et déploiement local

Base dédiée PostgreSQL 17, schéma `reserve`, scripts 001/002 et registre version/hash. Le service bootstrap prépare les rôles distincts ; le service migrate possède le schéma ; `reserve_app` ne crée aucun objet et ne possède que SELECT/INSERT/DELETE des scénarios et SELECT du registre. Les volumes, secrets et coûts restent propres à l'opérateur. La table historique est déplacée sans réécriture ; import SQLite explicite. Voir [V04_POSTGRESQL.md](V04_POSTGRESQL.md). Implémentation fournie, qualification réelle PostgreSQL/Compose en attente. Aucun changement de modèle de calcul ou isolation multi-foyer à ce stade.

## V0.3 : contrat et calcul (historique)

Le moteur accepte R1 et R2 ; l'API conserve `/api/v1` et ajoute les champs optionnels décrits dans [V03_ENGINE.md](V03_ENGINE.md). Une table de quantités optimales est construite par produit et période avant l'exploration des stocks. La persistance SQLite/PostgreSQL conserve le JSON fourni, avec les nouveaux champs seulement s'ils sont renseignés. Les dates ne déclenchent aucun traitement planifié. À cette version, la topologie de déploiement ne changeait pas.

## V0.1 réellement fournie (historique)
- Core C++20 sans bibliothèque tierce, CLI binaire `R1`.
- API Python 3.12, FastAPI + Pydantic, subprocess sans shell, timeout 8 s, 2 calculs simultanés par processus.
- SQLite locale, même interface de persistance avec PostgreSQL via psycopg conditionnel. Table unique `reserve_scenario_v1`: id UUID texte, nom, JSON texte, date UTC. Pas de mise à jour ni multi-tenancy.
- Web HTML/CSS/JS sans CDN, manifeste PWA, shell mis en cache mais jamais réponses API. Pas de calcul hors ligne.
- Enveloppe Qt6 C++ WebEngine optionnelle. Pas de binaire desktop distribué.
- Docker/Compose fournis, PostgreSQL volume à l'opérateur (non exécutés ici).

## Algorithme initial (voir V03_ENGINE.md pour les extensions)
Pour p périodes, i articles, k conditionnements :
- Cumulative cash A(t) = initial + somme des crédits jusqu'à t.
- Achat x(i,k,t) entier >=0 ; coût = somme prix(i,k) × x(i,k,t).
- Stock de la période : S(i,t)=S(i,t-1)+somme quantité(i,k)×x(i,k,t)-D(i,t).
- S >=0 et stock avant consommation <= capacité.
- Somme des coûts jusqu'à t <= A(t). Minimise somme des coûts sur l'horizon.
- Programmation dynamique : clé vecteur des stocks de fin de période, valeur coût cumulé minimal + trajectoire. À stock et date identiques, la trajectoire moins chère domine l'autre (mêmes choix futurs et plus de fonds).
- Génération des achats par article, réduit aux options les moins coûteuses par stock final, puis produit cartésien sous budget. Exact seulement dans le modèle et si terminé avant limites.
- Bornes V0.1 : 14 périodes, 6 articles, 3 lots/article, capacité 60 unités, prix et crédits <= 1 000 000 centimes, 25 000 états et 1 000 000 étapes d'exploration. Limites ne constituent pas une garantie que 6×14 est calculable. Les périodes n'ont pas de date calendrier en V0.1, mais un ordre explicite.
- Le modèle n'optimise pas les stocks finaux à égalité de coût ; l'ordre de parcours tranche. Les comparaisons économiques doivent contrôler la différence de stock final.
- V0.2 : référence MILP/CP-SAT, état plus compact, profilage, options datées, coût de déplacement, stock terminal, simulation de scénarios de consommation/prix incertains. Ne pas injecter une décision LLM dans les règles financières.

## Contrat API
OpenAPI via /docs en local (généré par FastAPI). /api/v1 :
| Méthode | Route | Entrée | Résultat |
|---|---|---|---|
| GET | /health | — | état API (pas sonde de DB) |
| GET | /ready | — | 200 stockage prêt, 503 sinon |
| POST | /plan | Scenario JSON (voir examples/) | optimal/infeasible/limit + coût nullable, période bloquée, achats par index |
| GET | /scenarios | — | liste max 100 |
| POST | /scenarios | Scenario | 201 + UUID |
| GET | /scenarios/{uuid} | — | scénario ou 404 |
| DELETE | /scenarios/{uuid} | — | 204/404 |
422 sur validation, 503 calculateur ou stockage indisponible, 413 taille refusée. Contrat natif R1 : première ligne version, nb périodes, nb articles, cash initial ; crédits ; pour chaque article stock initial / capacité / nb lots, lignes quantité/prix puis demande(s). JSON de sortie sans noms ; correspondance par index. Protocole privé et borné.

## Modèle de données cible (pas encore migré)
household(id), user(id, auth subject), membership(household_id,user_id,role), product(household_id,id,unit), stock_event(household_id,product_id,quantity,date), offer(household_id,product_id,qty,price,validity), budget_event(household_id,amount,date), scenario(household_id,id,revision), plan_run(household_id,id,scenario_id,input_snapshot,result,engine_version), consent/preference et audit minimal. Toutes les contraintes et FK transverses portent household_id. Transactions et vérifications d'accès côté serveur ; éventuellement RLS en défense supplémentaire. Ne pas migrer des données privées dans la démo.

## ADR
| ADR | Alternatives | Choix | Pourquoi / réexamen |
|---|---|---|---|
| 001 | App natives séparées vs PWA partagée | PWA + Qt wrapper optionnel | Réduit maintenance ; natif uniquement si besoin confirmé |
| 002 | Tout Python vs C++/Python | C++ exact + API Python | Moteur testable isolément et compétences du porteur ; profiler avant optimisation |
| 003 | SQLite vs PostgreSQL | SQLite démo, PostgreSQL pour serveur | Facilité et isolement ; PostgreSQL réellement testé avant pilote |
| 004 | SaaS propriétaire vs logiciel libre | AGPL proposée, même code | Financement du service et droit d'auto-hébergement |
| 005 | IA générative vs règles | Déterministe d'abord | Explicabilité et coûts ; IA uniquement extraction/assistants sous contrôle |
| 006 | Microservices vs monolithe | Modularité simple | Un déploiement, DB et binaire ; workers dédiés seulement après mesures |
