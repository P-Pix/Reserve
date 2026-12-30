"""Regenerate the editable budget summary from assumptions.json."""
import json
from decimal import Decimal
from math import ceil
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "assumptions.json").read_text(), parse_float=Decimal)
e = data["energy"]
kwh = Decimal(e["average_watts"]) / 1000 * e["hours_per_day"] * e["days_per_month"]
energy = kwh * e["eur_per_kwh"]
lines = ["# Budget prévisionnel recalculé", "", "Estimations modifiables, non devis. Dépenses directes uniquement.", "",
         f"Auto-hébergement : {kwh:.2f} kWh/mois, environ {energy:.2f} €/mois aux hypothèses saisies.", "",
         "| Scénario | Dépenses initiales € | Mensuel € | Première année € |", "|---|---:|---:|---:|"]
details = []
for s in data["scenarios"]:
    initial = sum(s["initial"].values())
    monthly = sum(s["monthly"].values()) + (energy if s["energy"] else 0)
    lines.append(f"| {s['name']} | {initial:.2f} | {monthly:.2f} | {initial + monthly * 12:.2f} |")
    details += ["", f"## {s['name']}", "", "Initial :" ]
    details += [f"- {k} : {v:.2f} €" for k,v in s["initial"].items()]
    details += ["", "Mensuel :"] + [f"- {k} : {v:.2f} €" for k,v in s["monthly"].items()]
    if s["energy"]:
        details.append(f"- Électricité : {energy:.2f} €")
    else:
        contribution = data["illustrative_net_contribution_per_month"]
        details.append(f"- Seuil de couverture des coûts mensuels à {contribution:.2f} € nets/compte (hypothèse) : {ceil(monthly/contribution)} comptes actifs, hors investissement initial.")
d = data["developer"]
details += ["", "## Valorisation du développement (non décaissée si réalisé seul)", "",
    f"{d['remaining_hours_low']}–{d['remaining_hours_high']} h × {d['illustrative_hour_value']} €/h : {d['remaining_hours_low']*d['illustrative_hour_value']}–{d['remaining_hours_high']*d['illustrative_hour_value']} € de temps illustratif."]
(HERE / "RESULTATS.md").write_text("\n".join(lines + details)+"\n", encoding="utf-8")
print("\n".join(lines))
