"""Build the three French PDF presentation documents from editable project copy."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation"
FONT = Path("/usr/share/fonts/truetype/dejavu")

for name,file in [("D","DejaVuSans.ttf"),("DB","DejaVuSans-Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/file)))

W, H = A4

GREEN = "#183c34"
DARK = "#183129"
MUTE = "#536761"
PALE = "#edf4e9"
LIME = "#d5e8b8"
CREAM = "#f7f8f3"
GOLD = "#805a2b"
LINE = "#d7e3d8"

def col(v):
    return HexColor(v)

def rect(c, x, y, w, h, fill, stroke = None, r = 0):
    c.setFillColor(col(fill))
    c.setStrokeColor(col(stroke or fill))

    if r:
        c.roundRect(
            x,
            y,
            w,
            h,
            r,
            fill = 1,
            stroke = int(stroke is not None)
        )
    else:
        c.rect(
            x,
            y,
            w,
            h,
            fill = 1,
            stroke = int(stroke is not None)
        )

def para(c, txt, x, top, width, size = 11, leading = None, color = DARK, bold = False):
    style = ParagraphStyle(
        "p",
        fontName = "DB" if bold else "D",
        fontSize = size,
        leading = leading or size*1.35,
        textColor = col(color),
        spaceAfter = 0
        )
    p = Paragraph(escape(txt).replace("\n","<br/>"), style)
    _ , h = p.wrap(width,1000)
    p.drawOn(c, x, top-h)
    return top-h

def title(c, number, kicker, heading, sub = None):
    rect(c, 0, 0, W, H, CREAM)
    rect(c, 0, H - 15, W, 15, GREEN)
    para(c, "RÉSERVE", 42, H - 38, 250, 11, color = GREEN, bold = True)
    para(c, kicker.upper(), 42, H - 73, 510, 9, color = MUTE, bold = True)
    y = para(c, heading, 42, H - 96, W - 84, 25, 30, color = GREEN, bold = True)
    if sub:
        y = para(c, sub, 42, y - 13, W - 84, 11, 15, color = MUTE)
    footer(c, number)
    return y - 23

def footer(c,n):
    c.setStrokeColor(col(LINE));c.line(42,43,W-42,43)
    para(c,"RÉSERVE  /  Dossier de travail  /  30 décembre 2026",42,33,460,8,color=MUTE)
    if n:para(c,str(n),W-58,33,20,8,color=MUTE)
def heading(c,txt,y):return para(c,txt,42,y,W-84,13,17,color=GREEN,bold=True)-8
def block(c,label,body,x,top,w,h):
    rect(c,x,top-h,w,h,"#ffffff",LINE,10)
    y=para(c,label,x+14,top-13,w-28,13,17,color=GREEN,bold=True)
    para(c,body,x+14,y-8,w-28,10.5,14,color=MUTE)
def bullet(c,txt,y,x=42,w=W-84):
    rect(c,x,y-9,5,5,GREEN,r=1)
    return para(c,txt,x+15,y,w-15,11,15)-10
def table(c,headers,rows,top,widths):
    x=42; head_h=33
    rect(c,x,top-head_h,sum(widths),head_h,GREEN,r=4)
    for i,header in enumerate(headers):
        para(c,header,x+8,top-8,widths[i]-16,9,11,color="#ffffff",bold=True);x+=widths[i]
    y=top-head_h
    for j,row in enumerate(rows):
        heights=[]
        for i,v in enumerate(row):
            p=Paragraph(escape(str(v)),ParagraphStyle("t",fontName="D",fontSize=9.5,leading=13));_,h=p.wrap(widths[i]-16,500);heights.append(h)
        rh=max(heights)+18; x=42
        rect(c,x,y-rh,sum(widths),rh,"#ffffff" if j%2==0 else PALE)
        for i,v in enumerate(row):
            para(c,str(v),x+8,y-9,widths[i]-16,9.5,13);x+=widths[i]
        y-=rh
    return y-18

def main_document():
    c=canvas.Canvas(str(OUT/"01_Dossier_de_lancement.pdf"),pagesize=A4)
    c.setTitle("RÉSERVE - Dossier de lancement V0.1")
    rect(c,0,0,W,H,GREEN)
    rect(c,42,H-96,42,42,LIME,r=10);para(c,"R",54,H-61,25,21,color=GREEN,bold=True)
    para(c,"PROJET OPEN SOURCE",42,H-133,500,10,color=LIME,bold=True)
    para(c,"réserve.",42,H-174,510,52,60,color="#ffffff",bold=True)
    y=para(c,"Anticiper les besoins du foyer, au rythme du budget disponible",42,H-250,W-84,24,31,color="#ffffff",bold=True)
    para(c,"Planification des stocks et des achats pour les foyers. Du prototype local à un service web, mobile et PC libre et auto-hébergeable.",42,y-18,500,13,19,color=LIME)
    rect(c,42,112,W-84,145,"#28554a",r=12)
    para(c,"Objectif principal",58,239,W-116,13,color=LIME,bold=True)
    para(c,"Couvrir les besoins déclarés sur plusieurs périodes au moindre coût réalisable, sans dépasser à aucun moment l'argent disponible ni réduire les besoins.",58,214,W-116,16,22,color="#ffffff")
    para(c,"Guillaume Lemonnier  /  Dossier V0.1  /  Décembre 2026",42,70,510,10,color=LIME)
    c.showPage()
    y=title(c,2,"Problème et solution","Un budget mensuel n'est pas un budget disponible aujourd'hui","Le coût du lot est parfois avantageux, mais il faut pouvoir le payer avant la rupture de stock.")
    block(c,"Aujourd'hui","Un foyer connaît ses ressources, mais le meilleur achat dépend du stock restant, des quantités et des crédits à venir.",42,y,246,128)
    block(c,"RÉSERVE","Le moteur simule les périodes, compare les formats et produit un calendrier d'achats cohérent. Il signale les impossibilités.",307,y,246,128)
    y-=148;y=heading(c,"Les trois contraintes indissociables",y)
    x=42
    for label,desc in [("Stock","Quantité disponible et capacité"),("Besoin","Quantité imposée par période"),("Budget","Fonds disponibles à cette date")]:
        block(c,label,desc,x,y,163,91);x+=174
    y-=112;y=heading(c,"Ce qui distingue l'hypothèse",y)
    y=para(c,"Tuck associe déjà budget et inventaire ; Stockroom couvre les stocks domestiques. La recherche opérationnelle connaît la gestion des stocks sous contraintes de trésorerie. RÉSERVE cherche à appliquer précisément une planification multiproduit et multipériode au foyer, avec un moteur explicable et sans dépendance centrale.",42,y,W-84,11,16)-18
    para(c,"Nouveauté commerciale à confirmer par tests de concurrents, revue d'antériorités et pilote. Pas de revendication d'invention mondiale.",42,y,W-84,10,14,color=GOLD,bold=True)
    para(c,"Sources : apps.apple.com/fr/app/tuck-budget-pantry/id6831638106 ; github.com/Timo348/Stockroom ; DOI 10.1002/nav.20322 ; 10.1016/j.ifacol.2019.11.408",42,84,W-84,8,11,color=MUTE)
    c.showPage()
    y=title(c,3,"Démonstration","Un plan testé sur quatre périodes","Exemple fictif, calcul réellement exécuté par le moteur C++ de la V0.1. Trois produits ménagers, sans recommandation nutritionnelle.")
    for x,label,value in [(42,"Fonds totaux","27,00 €"),(216,"Achats optimaux","19,50 €"),(390,"Solde final","7,50 €")]:
        rect(c,x,y-79,163,79,PALE,LINE,9)
        para(c,label,x+10,y-10,143,10,color=MUTE)
        para(c,value,x+10,y-30,143,21,26,color=GREEN,bold=True)
    y-=100
    y=table(c,["Période","Crédit","Achats","Solde"],[["P1","0,00 €","11,50 €","0,50 €"],["P2","15,00 €","6,50 €","9,00 €"],["P3","0,00 €","0,00 €","9,00 €"],["P4","0,00 €","1,50 €","7,50 €"]],y,[125,125,125,136])
    y=heading(c,"Stocks et demandes conservés",y)
    y=table(c,["Produit","Stock initial","Besoin total","Stock final"],[["Lessive (lavages)","0","16","0"],["Papier (rouleaux)","2","12","2"],["Vaisselle (100 ml)","1","8","1"]],y,[185,105,110,111])
    y=para(c,"Le modèle suppose un budget initial de 12 €. Le crédit de 15 € devient disponible au début de P2. Les stocks sont toujours non négatifs et la capacité est respectée. Les prix sont saisis, et non récupérés en magasin.",42,y,W-84,11,15)-12
    para(c,"Le coût n'est pas une économie constatée : il faut une comparaison de référence à besoins, prix, durée et stocks finaux identiques.",42,y,W-84,10,14,color=GOLD,bold=True)
    c.showPage()
    y=title(c,4,"Architecture","Une logique, trois interfaces","Le même code pour le service géré et l'installation personnelle. Aucun serveur central obligatoire pour l'auto-hébergement.")
    x=42
    for l,d in [("Web","Navigateur"),("Téléphone","PWA"),("PC","PWA / Qt6")]:
        block(c,l,d,x,y,163,62);x+=174
    y-=62
    for x in [123,297,471]:
        c.setStrokeColor(col(GREEN));c.line(x,y,x,y-18);c.line(x,y-18,297,y-18)
    y-=18;c.line(297,y,297,y-13);y-=13
    rect(c,100,y-67,395,67,GREEN,r=10);para(c,"API Python  /  Serveur choisi",115,y-14,365,15,color="#ffffff",bold=True);para(c,"Validation, compte et permissions (cible)",115,y-38,365,10,color=LIME)
    y-=67;c.line(297,y,297,y-18);c.line(166,y-18,429,y-18);c.line(166,y-18,166,y-31);c.line(429,y-18,429,y-31);y-=31
    block(c,"PostgreSQL","Base dédiée à chaque installation. SQLite pour la démo locale.",42,y,246,94)
    block(c,"Moteur C++20","Calcul borné, centimes entiers, exact dans son modèle si terminé.",307,y,246,94)
    y-=112;y=heading(c,"Deux modes d'exploitation",y)
    y=table(c,["Auto-hébergement","SaaS facultatif (cible)"],[["L'opérateur paie matériel, énergie, base et maintenance.","Le projet paie l'hébergement du service, la base, la sécurité et le support."],["Aucune redevance logicielle obligatoire. Données dans sa propre instance.","Financement par hébergement géré ou partenaires. Export et réversibilité."]],y,[255,256])
    para(c,"Licence proposée : AGPL-3.0-or-later. V0.1 locale sans authentification : aucune exposition publique.",42,y,W-84,10,14,color=GOLD,bold=True)
    c.showPage()
    y=title(c,5,"Feuille de route","Priorité à une démonstration fiable","Charge restante indicative : 225 à 395 h, soit environ 28 à 50 semaines à 8 h/semaine.")
    y=table(c,["Jalon","Livrable / critère de sortie","Charge"],[
        ["0.1","Socle C++, API, SQLite ; source PWA et Qt","Partiel"],
        ["0.2","Moteur robuste, comparaison, tests de référence","35–55 h"],
        ["0.3","PostgreSQL, déploiement, restauration validés","25–45 h"],
        ["0.4","Comptes, droits par foyer, tests sécurité","50–80 h"],
        ["0.5","PWA mobile et PC qualifiées","30–55 h"],
        ["0.6","Pilote fermé, retours utilisateurs et mesures","25–50 h"],
        ["0.7","Bêta SaaS gérée, exploitation qualifiée","35–65 h"],
        ["1.0","Dépôt public, release, checklist de lancement","25–45 h"]],y,[62,356,93])
    y=heading(c,"Décisions de passage",y)
    y=bullet(c,"Ne pas ouvrir le SaaS avant authentification, isolation, TLS et restauration testés.",y)
    y=bullet(c,"Mesurer la valeur du plan avant les fonctions IA ou les applications natives.",y)
    y=bullet(c,"Valider le nom, la licence et le budget avant publication.",y)
    c.showPage()
    y=title(c,6,"Prévisionnel","Commencer avec le matériel existant","Enveloppes indicatives en euros, et non devis. Développement et prestations non chiffrées séparément.")
    y=table(c,["Scénario","Initial","Mensuel","Année 1"],[
        ["POC : PC déjà possédé","0 €","2,70 €","32,40 €"],
        ["Pilote SaaS privé","350 €","26,25 €","665 €"],
        ["Bêta SaaS gérée","1 200 €","91,25 €","2 295 €"]],y,[206,102,100,103])
    y=heading(c,"Pilote : postes mensuels",y)
    y=table(c,["Poste","Montant mensuel"],[
        ["VPS + base colocalisée","12,00 €"],["Sauvegarde externe","5,00 €"],["Domaine proratisé","1,25 €"],["E-mail transactionnel","3,00 €"],["Marge","5,00 €"]],y,[340,171])
    y=heading(c,"Coûts et financement à confirmer",y)
    y=para(c,"Le POC suppose 15 W moyens, 24 h/j, 30 j/mois et 0,25 €/kWh. Temps de développement restant : 6 750 à 11 850 € s'il était valorisé à 30 €/h, non décaissé en solo. Prévoir devis pour sécurité, conformité et support ; pas de salaires ni commissions de paiement dans les totaux.",42,y,W-84,10.5,14)-12
    para(c,"Le SaaS peut être financé par un hébergement géré facultatif ou des partenaires. L'auto-hébergeur maintient et paie sa propre instance.",42,y,W-84,10.5,14,color=GREEN,bold=True)
    c.showPage()
    y=title(c,7,"Validation","Mesurer le bénéfice avant de vendre","Un pilote progressif doit établir que l'effort de saisie est compensé par un résultat réellement utile.")
    for label,body in [("Phase 1 – entretiens","5 foyers volontaires : comprendre les achats reportés, la saisie des stocks, les dates de budget et les données manquantes."),
                       ("Phase 2 – prototype","Scénarios fictifs : mesurer temps de saisie et compréhension du plan ; comparer à un calcul manuel équivalent."),
                       ("Phase 3 – pilote fermé","5 à 10 foyers, 4 semaines, uniquement après qualification de la sécurité et information des participants."),
                       ("Phase 4 – lancement","Si bénéfice confirmé : dépôt public, documentation d'instance, financement, audits et exploitation qualifiés.")]:
        block(c,label,body,42,y,W-84,91);y-=104
    y=heading(c,"Décision immédiate",y)
    para(c,"Poursuivre la V0.2 sans engagement d'hébergement : améliorer l'optimisation, la comparaison et la fiabilité du parcours. Les tests de V0.1 sont locaux, pas une preuve de préparation au SaaS.",42,y,W-84,11,15,color=GREEN,bold=True)
    c.showPage();c.save()

def flyer(filename,audience,title_text,subtitle,blocks,closing):
    c=canvas.Canvas(str(OUT/filename),pagesize=A4);c.setTitle(title_text)
    y=title(c,None,audience,title_text,subtitle)
    for label,body in blocks:
        block(c,label,body,42,y,W-84,102);y-=115
    rect(c,42,y-90,W-84,90,GREEN,r=10)
    para(c,closing,57,y-14,W-114,12,17,color="#ffffff",bold=True)
    c.showPage();c.save()

main_document()
flyer("02_Presentation_grand_public.pdf","Présentation grand public",
      "Planifier ses achats, à son rythme",
      "RÉSERVE est un logiciel libre en développement. Son but : rendre plus lisible l'organisation des achats quand le budget est serré.",
      [("Vous indiquez vos ressources","Stocks, besoins, prix des formats et disponibilité du budget par période. Pas besoin de connecter votre compte bancaire."),
       ("Vous obtenez un calendrier","Réserve calcule une stratégie d'achat respectant les ressources indiquées. Le plan montre les quantités, le coût et le stock restant."),
       ("Vous restez maître de vos besoins","Si aucun plan ne respecte les contraintes, Réserve le signale. Il ne vous demande pas de vous priver et ne garantit pas les prix en magasin."),
       ("Vous choisissez votre installation","Web, téléphone et PC sont les cibles. Le code est destiné à être libre ; utilisez l'hébergement géré ou votre propre serveur et votre base.")],
      "À ce stade : expérimentation locale sur données fictives. Service public et applications distribuées non encore disponibles.")
flyer("03_Presentation_partenaires.pdf","Présentation partenaires",
      "Expérimenter une planification solidaire",
      "RÉSERVE cherche à réduire les ruptures et achats évitables en tenant compte des stocks et des fonds disponibles au fil de plusieurs périodes.",
      [("Un mécanisme explicable","Moteur C++ multiproduit. Les besoins restent imposés ; les choix respectent la capacité, les conditionnements et les crédits datés."),
       ("Une expérimentation ciblée","Nous proposons 5 à 10 foyers volontaires pendant quatre semaines, après une phase fictive et la qualification de la sécurité."),
       ("Des résultats à démontrer","Comparer les coûts sur des besoins et stocks finaux équivalents, le temps de saisie, la compréhension du plan et les situations impossibles."),
       ("Un modèle ouvert","Une association ou collectivité peut soutenir le pilote. Le code est destiné à rester libre et auto-hébergeable ; le SaaS est un service facultatif.")],
      "Recherche de retours et de partenaires volontaires. Aucun gain ni déploiement public promis à ce stade.")
