"use strict";

const $ = (id) => document.getElementById(id);
let scenario;
let currentPlan = null;
let referencePlan = null;
const money = (cents) => new Intl.NumberFormat("fr-FR", {style:"currency",currency:"EUR"}).format(cents / 100);
const node = (tag, text, cls) => {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (cls) element.className = cls;
  return element;
};
const button = (text, fn, cls = "secondary") => {
  const b = node("button", text, cls); b.type = "button"; b.addEventListener("click", fn); return b;
};
const field = (label, value, onChange, {type="number", min=0, max, step=1, cents=false}={}) => {
  const wrap = node("label", undefined, "field");
  wrap.append(node("span", label));
  const input = node("input"); input.type=type;
  if(type==="number"){input.min=min;input.step=step;if(max!==undefined)input.max=max;} else {input.maxLength=80;}
  input.value = cents ? value/100 : value;
  input.addEventListener("input", () => {
    let v = type==="number" ? input.valueAsNumber : input.value;
    if(cents && Number.isFinite(v)) v=Math.round(v*100);
    onChange(v); invalidate();
  });
  wrap.append(input); return wrap;
};
function invalidate() {
    currentPlan = null;
    $("results").hidden = true;
}
function message(text, isError=false){ $("status").textContent=text; $("status").className="wide"+(isError?" error":""); }
function adjustPeriods(count){
  if(!Number.isInteger(count)||count<1||count>14)return;
  scenario.credits_cents=Array.from({length:count},(_,i)=>scenario.credits_cents[i]??0);
  scenario.items.forEach(item=>{item.demand=Array.from({length:count},(_,i)=>item.demand[i]??0);});
  render();invalidate();
}
function render(){
  const budget=$("budget"); budget.replaceChildren();
  const top=node("div",undefined,"fields");
  top.append(field("Nom du scénario",scenario.name,v=>scenario.name=v,{type:"text"}));
  top.append(field("Budget initial (€)",scenario.initial_cash_cents,v=>scenario.initial_cash_cents=v,{cents:true,step:.01,max:10000}));
  const periodLabel=node("label",undefined,"field");periodLabel.append(node("span","Nombre de périodes"));
  const select=node("select");for(let i=1;i<=14;i++){const o=node("option",String(i));o.value=i;o.selected=i===scenario.credits_cents.length;select.append(o);}
  select.addEventListener("change",()=>adjustPeriods(Number(select.value)));periodLabel.append(select);top.append(periodLabel);budget.append(top);
  budget.append(node("p","Budget supplémentaire disponible au début de chaque période (€)."));
  const grid=node("div",undefined,"period-grid");
  scenario.credits_cents.forEach((credit,i)=>grid.append(field("P"+(i+1),credit,v=>scenario.credits_cents[i]=v,{cents:true,step:.01,max:10000})));
  budget.append(grid);
  const items=$("items");items.replaceChildren();
  scenario.items.forEach((item,idx)=>{
    const card=node("article",undefined,"item"),head=node("div",undefined,"item-head");
    head.append(node("h3","Produit "+(idx+1)));
    const remove=button("Retirer",()=>{scenario.items.splice(idx,1);render();invalidate();},"danger");
    remove.disabled=scenario.items.length===1;head.append(remove);card.append(head);
    const fields=node("div",undefined,"fields");
    fields.append(field("Nom",item.name,v=>item.name=v,{type:"text"}),
      field("Unité",item.unit,v=>item.unit=v,{type:"text"}),
      field("Stock initial",item.initial_stock,v=>item.initial_stock=v,{max:60}),
      field("Capacité maximale",item.capacity,v=>item.capacity=v,{min:1,max:60}));
    card.append(fields,node("p","Quantités nécessaires par période"));
    const demands=node("div",undefined,"period-grid");
    item.demand.forEach((v,i)=>demands.append(field("P"+(i+1),v,x=>item.demand[i]=x,{max:60})));
    card.append(demands,node("p","Conditionnements disponibles"));
    const packs=node("div",undefined,"pack-list");
    item.packs.forEach((p,i)=>{
      const row=node("div",undefined,"pack-row");
      const del=button("Retirer",()=>{item.packs.splice(i,1);render();invalidate();},"danger");del.disabled=item.packs.length===1;
      row.append(field("Quantité",p.quantity,v=>p.quantity=v,{min:1,max:60}),field("Prix (€)",p.price_cents,v=>p.price_cents=v,{cents:true,min:.01,max:10000,step:.01}),del);packs.append(row);
    });
    const plus=button("+ Conditionnement",()=>{item.packs.push({quantity:1,price_cents:100});render();invalidate();});
    plus.disabled=item.packs.length>=3;card.append(packs,plus);items.append(card);
  });
  $("add-item").disabled=scenario.items.length>=6;
}
async function request(path,options={}){
  const res=await fetch(path,{...options,headers:{"Content-Type":"application/json",...(options.headers||{})}});
  if(!res.ok){
    const err=await res.json().catch(()=>({detail:"Erreur serveur"}));
    throw new Error(Array.isArray(err.detail)?err.detail.map(d=>d.loc.slice(1).join(" / ")+": "+d.msg).join(" ; "):String(err.detail||"Erreur serveur"));
  }
  return res.status===204?null:res.json();
}
function resultView(result, snapshot){
  currentPlan = result.status === "optimal" ? {result, snapshot} : null;
  $("reference").disabled = !currentPlan;
  $("export").disabled = !currentPlan;
  showComparison();
  const summary=$("summary"),periods=$("periods");summary.replaceChildren();periods.replaceChildren();$("results").hidden=false;
  if(result.status!=="optimal"){
    summary.append(node("p",result.status==="infeasible"?"Aucun plan réalisable pour les besoins et le budget renseignés. Première période sans solution : "+result.failed_period+". Vérifiez vos données ; ne diminuez pas un besoin essentiel pour forcer un résultat.":"La limite de calcul a été atteinte. Aucun résultat optimal n'est certifié."));
    return;
  }
  const metrics=node("div",undefined,"metric-grid");
  [["Coût des achats",money(result.total_cost_cents)],["Budget restant",money(result.periods.at(-1).cash_cents)],["Périodes couvertes",result.periods.length]].forEach(([label,value])=>{
    const m=node("div",label,"metric");m.append(node("strong",String(value)));metrics.append(m);
  });summary.append(metrics,node("p","Plan optimal pour les données saisies et le modèle V0.2. Les achats sont hypothétiques."));
  result.periods.forEach(p=>{
    const div=node("div",undefined,"period");div.append(node("h3","Période "+p.period+" — "+money(p.cost_cents)),node("p","Budget disponible après achats : "+money(p.cash_cents)));
    const wrap=node("div",undefined,"table-wrap"),table=node("table"),thead=node("thead"),tr=node("tr");
    ["Produit","Achats","Besoin","Stock final"].forEach(t=>{const th=node("th",t);th.scope="col";tr.append(th);});thead.append(tr);table.append(thead);
    const body=node("tbody");snapshot.items.forEach((item,i)=>{
      const row=node("tr");const purchases=p.purchases[i].map((n,j)=>n? n+" × "+item.packs[j].quantity+" ("+money(item.packs[j].price_cents)+")":null).filter(Boolean).join(" + ")||"Aucun";
      [item.name,purchases,item.demand[p.period-1]+" "+item.unit,p.stock[i]+" "+item.unit].forEach(t=>row.append(node("td",t)));body.append(row);
    });table.append(body);wrap.append(table);div.append(wrap);periods.append(div);
  });
}
async function loadSaved(){
  const list=$("saved");list.replaceChildren();
  try{
    const rows=await request("/api/v1/scenarios");
    if(!rows.length)list.append(node("p","Aucun scénario enregistré."));
    rows.forEach(row=>{const line=node("div",undefined,"saved-row");
      line.append(button(row.name,async()=>{try{scenario=await request("/api/v1/scenarios/"+row.id);render();invalidate();message("Scénario chargé.");}catch(e){message(e.message,true);}}),
        button("Supprimer",async()=>{if(!confirm("Supprimer ce scénario enregistré ?"))return;try{await request("/api/v1/scenarios/"+row.id,{method:"DELETE"});await loadSaved();message("Scénario supprimé.");}catch(e){message(e.message,true);}},"danger"));list.append(line);
    });
  }catch(e){list.append(node("p","Enregistrements indisponibles."));}
}
async function loadExample(){scenario=await request("/example.json");render();invalidate();message("Exemple chargé.");}
$("example").addEventListener("click",()=>loadExample().catch(e=>message(e.message,true)));
$("add-item").addEventListener("click",()=>{scenario.items.push({name:"Nouveau produit "+(scenario.items.length+1),unit:"unité",initial_stock:0,capacity:10,demand:Array(scenario.credits_cents.length).fill(1),packs:[{quantity:1,price_cents:100}]});render();invalidate();});
$("calculate").addEventListener("click",async()=>{
  $("calculate").disabled=true;invalidate();message("Calcul en cours…");
  try{const snapshot=structuredClone(scenario);const result=await request("/api/v1/plan",{method:"POST",body:JSON.stringify(snapshot)});
    if(JSON.stringify(snapshot)!==JSON.stringify(scenario)){message("Données modifiées pendant le calcul. Relancez le calcul.",true);return;}
    resultView(result,snapshot);message("Calcul terminé.");}
  catch(e){message(e.message,true);}finally{$("calculate").disabled=false;}
});
$("save").addEventListener("click",async()=>{try{await request("/api/v1/scenarios",{method:"POST",body:JSON.stringify(scenario)});message("Copie enregistrée.");await loadSaved();}catch(e){message(e.message,true);}});
loadExample().then(loadSaved).catch(e=>message(e.message,true));
if("serviceWorker" in navigator)navigator.serviceWorker.register("/sw.js").catch(()=>{});


// Comparison is only meaningful for identical needs and starting stocks.
function comparableInputs(snapshot) {
    return JSON.stringify(snapshot.items.map(item => ({
        name: item.name,
        unit: item.unit,
        initial_stock: item.initial_stock,
        demand: item.demand
    })));
}

function showComparison() {
    const panel = $("comparison");
    panel.replaceChildren();
    panel.hidden = !referencePlan || !currentPlan;

    if (panel.hidden) {
        return;
    }

    panel.append(node("h3", "Comparaison avec la référence"));

    if (comparableInputs(referencePlan.snapshot) !== comparableInputs(currentPlan.snapshot)) {
        panel.append(node("p", "Comparaison impossible : besoins ou stocks initiaux différents."));
        return;
    }

    const before = referencePlan.result;
    const after = currentPlan.result;
    const sameStock = JSON.stringify(before.periods.at(-1).stock) ===
        JSON.stringify(after.periods.at(-1).stock);

    panel.append(node("p", "Référence : " + money(before.total_cost_cents)));
    panel.append(node("p", "Plan actuel : " + money(after.total_cost_cents)));
    panel.append(node("p", sameStock
        ? "Écart de coût : " + money(after.total_cost_cents - before.total_cost_cents)
        : "Stocks finaux différents : aucun gain comparable ne peut être affirmé."));

    currentPlan.snapshot.items.forEach((item, index) => {
        panel.append(node("p", item.name + " : " + before.periods.at(-1).stock[index] +
            " → " + after.periods.at(-1).stock[index] + " " + item.unit));
    });
}

$("reference").addEventListener("click", () => {
    if (!currentPlan) return;
    referencePlan = structuredClone(currentPlan);
    showComparison();
    message("Référence conservée pour cette session.");
});

$("export").addEventListener("click", () => {
    if (!currentPlan) return;
    const blob = new Blob([JSON.stringify(currentPlan, null, 4)], {type: "application/json"});
    const url = URL.createObjectURL(blob);
    const link = node("a");
    link.href = url;
    link.download = "reserve-plan.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
});
