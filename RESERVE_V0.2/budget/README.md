# Budget et viabilité financière

## Hypothèses
Les montants sont des enveloppes de travail en euros, pas des devis ni des recettes garanties. Hypothèses TTC lorsque pertinent ; ne pas confondre prix HT, TTC, fiscalité ou revenu net. Modifier assumptions.json puis exécuter `python3 budget/calculate.py` pour recalculer RESULTATS.md. Hypothèse de 12 mois d'exploitation dans le scénario choisi ; année 1 = dépenses initiales + 12 × charges mensuelles. Le domaine annuel est proratisé dans les charges, pas compté deux fois. Pas de salaire ni matériel neuf dans les totaux.

### Coûts directs estimés
- POC sur PC déjà possédé : 0 € d'achat ; environ 2,70 €/mois pour une moyenne de 15 W en fonctionnement 24/7, à 0,25 €/kWh supposés. Si le PC est éteint une partie du temps ou a une autre consommation, ajuster. Internet et support de backup déjà possédés. Si achat matériel nécessaire, comparer devis (enveloppe indicative 100–300 € d'occasion, non incluse).
- Pilote SaaS privé : 350 € initiaux + 26,25 €/mois, soit 665 € sur 12 mois. Ce n'est pas une autorisation d'ouvrir le SaaS : C3 requis.
- Bêta SaaS gérée : 1 200 € initiaux + 91,25 €/mois, soit 2 295 € sur 12 mois. Sous réserve de dimensionnement, méthode de protection, devis d'audit et exigences légales actualisés. Le budget sécurité est une provision faible, pas une revue professionnelle complète garantie.
- Référence de marché (30/12/2026, page consultée) OVHcloud affiche des VPS à partir de 3,81 € HT / 4,57 € TTC par mois. La disponibilité, période promotionnelle, sauvegarde, fiscalité et conditions doivent être contrôlées avant engagement : https://www.ovhcloud.com/fr/vps/. Les budgets ci-dessus sont indépendants des promotions.

### Dépenses à chiffrer avant production
| Poste | Hypothèse / traitement |
|---|---|
| Développement restant | 225–395 h, valeur indicative à 30 €/h = 6 750–11 850 € hors décaissement solo |
| Maintenance et support | Charge récurrente à mesurer ; prévoir 4–12 h/mois au pilote (non incluse) |
| Audit sécurité approfondi, tests de charge | Devis séparés, souvent supérieurs aux provisions ; pas de prix promis |
| Assurance, comptabilité, création structure, fiscalité | Dépend du statut, demander devis et conseil qualifié ; provisions non exhaustives |
| Paiement SaaS | Frais à appliquer au revenu net selon prestataire, moyen de paiement, TVA et remboursements |
| Stockage / sauvegardes / trafic | Dépendent du volume, de la rétention et du débit ; stress-test sur vraie instance |
| Nom commercial et domaine | Vérification, éventuelle marque ; pas de réservation/dépôt réalisé |
| Apple/Google stores, signature desktop | PWA d'abord : pas de store requis ; frais/licences à vérifier si distribution native |
| IA OCR / extraction | V0.1 sans IA ni API facturée. Option locale (CPU/énergie/latence) ou service opt-in (devis et consentement) |
| Jeux de données/catalogue prix | Saisie manuelle V0.1 ; droits, source, licences, collecte et maintenance à valider |
| Communication, accompagnement, partenariats | 50–100 € initiaux en hypothèse ; temps et événements à évaluer |
| Matériel personnel, remplacement, accès Internet | Aux frais de l'opérateur auto-hébergé ; pas facturés par Réserve |
| DNS/TLS | Domaine provisionné ; automatisation TLS à qualifier ; pas de coût de certificat chiffré |
| Imprévus | Provisions explicites, revoir toutes les hypothèses avant engagement |

## Financement et modèle économique
Option préférable pour préserver la mission sociale : logiciel libre complet, hébergement auto-géré sans redevance ; SaaS gestionnaire rémunéré si utilisateurs volontaires ou partenaires financent. Éviter la publicité ciblée et ne pas revendre de données. Le projet peut rechercher soutien associatif / collectivités / mécénat et contributions open source. Ne pas vendre la version locale non sécurisée.

Exemple de sensibilité, pas une prévision : si une offre hébergée apportait 2,20 € de contribution nette mensuelle par compte (après prélèvements et coût variable), il faudrait au moins 12 comptes pour couvrir les 26,25 € de charges du pilote, ou 42 comptes pour les 91,25 € de la bêta ; cela ne couvre pas l'investissement initial ni le temps de travail. Ne pas viser un abonnement avant avoir testé la volonté de payer, le coût marginal et les alternatives de financement. Pas de paiement ou facturation dans le code livré.

## Décision de dépenses
1. POC local : ne rien acheter tant que les tests d'utilité ne sont pas concluants.
2. Hébergement privé seulement une fois accès/auth/sauvegardes qualifiés.
3. Engagement plus important uniquement après pilote, sécurité, budget disponible et devis.
4. Si budget insuffisant, limiter la taille du pilote ; ne pas réduire la protection des données.
