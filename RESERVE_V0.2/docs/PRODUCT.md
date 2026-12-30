# Vision et cadrage produit — 0.1

## Mission
Permettre aux foyers de couvrir leurs besoins matériels déclarés en anticipant leurs achats, leurs stocks et leur budget disponible à chaque date. L'objectif n'est pas d'apprendre aux personnes à se priver ni de donner des conseils financiers personnalisés : il est de rendre l'organisation plus lisible et de révéler quand un scénario est impossible.

## Problème et hypothèse
Le prix à l'unité d'un lot peut être plus bas, mais le lot peut être trop cher aujourd'hui. Un budget mensuel total ne garantit pas la faisabilité à chaque date. Hypothèse à tester : une planification conjointe stock + conditionnements + dates de budget peut réduire des dépenses évitables et des ruptures, sans réduire les besoins. Les économies ne sont ni garanties ni mesurées sur de vrais foyers.

| Élément | Nature | À confirmer |
|---|---|---|
| SaaS, web/téléphone/PC, code libre GitHub, instance indépendante | Demande exprimée | Non |
| Coût de serveur, énergie et maintenance de l'instance personnelle supporté par l'opérateur | Demande exprimée | Non |
| C++20 + API Python + PostgreSQL | Décision proposée | Oui |
| PWA commune d'abord, applications natives ensuite si besoin | Décision proposée | Oui |
| AGPL-3.0-or-later | Décision proposée | Oui |
| 5 à 10 foyers volontaires pour une expérimentation | Hypothèse de validation | Oui |
| Première cible : produits non alimentaires courants | Décision de limitation du risque | Oui |
| Hébergement associatif/financé ou abonnement SaaS facultatif | Hypothèse économique | Oui |

## Publics et acteurs
- Foyer : saisit les stocks et les achats, contrôle les besoins et interprète le plan ; exporte/supprime ses données.
- Opérateur auto-hébergé : administre domaine, serveur, base, sauvegardes, sécurité et ses coûts.
- Opérateur SaaS : fournit le service géré et supporte exploitation, confidentialité et support de son offre.
- Mainteneur : code, versions, documentation et canal de vulnérabilités ; n'a pas accès par défaut aux instances privées.
- Partenaire solidaire : aide à tester et éventuellement à financer l'accessibilité du service ; aucun accès aux foyers sans accord et autorisation.

## Parcours
1. Créer un scénario ou reprendre le dernier.
2. Choisir horizon/périodes, fonds disponibles (uniquement l'enveloppe réservée au scénario).
3. Déclarer stock, demande et conditionnements réels. Pas de connexion bancaire nécessaire.
4. Calculer : afficher coûts, achats par période, stock final et cash restant.
5. Comprendre une impossibilité ou une limite de calcul ; corriger des données erronées, tester une autre offre ou un autre calendrier par choix volontaire. Ne pas proposer une privation.
6. Confirmer les achats réellement effectués et actualiser les stocks (cible).
7. Exporter/imprimer et comparer des scénarios (cible).

## Règles V0.1
R1. Tous les coûts sont en centimes EUR, entiers et non négatifs ; prix des lots > 0.
R2. Le crédit arrive au début de chaque période. Le cumul payé ne dépasse jamais les fonds cumulés.
R3. Stock initial + achats - demande = stock final. Capacité avant consommation, stock final >= 0.
R4. L'achat est un nombre entier de lots ; prix et lot constants sur l'horizon.
R5. Une demande par produit et période ; elle est imposée, jamais ajustée automatiquement.
R6. Minimiser le coût total parmi les plans faisables, pas le coût moyen au kilo isolément. Solutions ex aequo : ordre déterministe d'exploration, pas de préférence métier garantie.
R7. Si toutes les trajectoires sont éliminées, indiquer la première période sans état faisable ; aucune solution partielle présentée comme valable.
R8. Si délai/complexité dépassé, statut « limit », ne pas confondre avec impossibilité.
R9. Un scénario est une simulation, pas une commande ni une garantie de prix. Le modèle ne couvre ni frais de déplacement, ni péremption, ni produits substituables, ni promotions datées en 0.1.

## Hors périmètre initial
Nutrition/portions selon l'âge, santé, conseil de désendettement, accès bancaire, paiements, cartes de fidélité, scraping d'enseignes, déclenchement automatique de commandes, collecte photo et service IA distant. Évaluer ensuite les données autorisées, les coûts et les risques. La gestion des repas pourra être une extension séparée et ne devra pas définir des besoins minimaux dangereux.

## Critères de valeur (cibles à valider)
- Faisabilité : 100 % des plans affichés respectent demande, capacité et cash pour les données saisies.
- Temps : premier scénario simple en moins de 5 min lors de tests utilisateurs.
- Comparaison : coût vs achats habituels sur les mêmes besoins, horizon, prix et stock final ; signaler tout écart de stocks.
- Confiance : distinguer « impossible », « non calculé » et « prévision » ; les utilisateurs comprennent les limites.
- Rétention : nombre de personnes actualisant réellement leurs données après 4 semaines, sans suivi publicitaire.

## Questions d'entretien (avant investissement)
Racontez un achat récent reporté pour manque de liquidité. Comment saviez-vous ce qu'il restait ? Quelles unités et quantités avez-vous en tête ? Quand votre budget devient-il disponible ? Comment réagissez-vous à un manque de prix ? Quel moment rendrait la saisie inutilement difficile ? Quel niveau d'effort acceptez-vous chaque semaine ? Tester sur données fictives et ne pas collecter de justificatifs, identité ou revenus exacts inutiles.
