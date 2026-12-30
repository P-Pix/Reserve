"use strict";

const $ = id => document.getElementById(id);
const currency = new Intl.NumberFormat("fr-FR", {
    style: "currency",
    currency: "EUR"
});

let scenario = null;
let revision = 0;
let calculating = false;
let currentPlan = null;
let referencePlan = null;

// Shared controls

function money(cents) {
    return currency.format(cents / 100);
}

function node(tag, text, cls) {
    const element = document.createElement(tag);

    if (text !== undefined) {
        element.textContent = text;
    }

    if (cls) {
        element.className = cls;
    }

    return element;
}

function button(text, action, cls = "secondary") {
    const element = node("button", text, cls);
    element.type = "button";
    element.addEventListener("click", action);

    return element;
}

function field(label, value, onChange, options = {}) {
    const {
        type = "number",
        min = 0,
        max,
        step = 1,
        cents = false,
        optional = false
    } = options;

    const wrap = node("label", undefined, "field");
    const input = node("input");

    input.type = type;
    input.required = !optional;

    if (type === "number") {
        input.min = min;
        input.step = step;

        if (max !== undefined) {
            input.max = max;
        }
    } else if (type === "text") {
        input.maxLength = 80;
    }

    input.value = value == null ? "" : cents ? value / 100 : value;

    input.addEventListener("input", () => {
        let next = type === "number" ? input.valueAsNumber : input.value;

        if (optional && input.value === "" && !input.validity.badInput) {
            next = null;
        } else if (cents && Number.isFinite(next)) {
            next = Math.round(next * 100);
        }

        onChange(next);
        invalidate();
    });

    wrap.append(node("span", label), input);

    return wrap;
}

function toggle(label, checked, onChange) {
    const wrap = node("label", undefined, "toggle");
    const input = node("input");

    input.type = "checkbox";
    input.checked = checked;
    input.addEventListener("change", () => {
        onChange(input.checked);
        invalidate();
        render();
        // Rendering replaces controls; restore focus to the matching checkbox.
        const replacement = Array.from(document.querySelectorAll(".toggle input"))
            .find(element => element.parentElement.textContent === label);
        replacement?.focus();
    });

    wrap.append(input, node("span", label));

    return wrap;
}

function invalidate() {
    revision++;
    currentPlan = null;
    $("results").hidden = true;
    $("reference").disabled = true;
    $("export").disabled = true;
}

function message(text, isError = false) {
    $("status").textContent = text;
    $("status").className = "wide" + (isError ? " error" : "");
}

function containsInvalidNumber(value) {
    if (typeof value === "number") {
        return !Number.isFinite(value);
    }

    return value !== null && typeof value === "object" &&
        Object.values(value).some(containsInvalidNumber);
}

function validForm() {
    if (!scenario) {
        return false;
    }

    for (const control of document.querySelectorAll("#budget input, #items input")) {
        if (!control.checkValidity()) {
            control.reportValidity();
            message("Vérifiez les champs signalés.", true);

            return false;
        }
    }

    if (containsInvalidNumber(scenario)) {
        message("Un champ numérique est invalide. Vérifiez les données avant le calcul.", true);

        return false;
    }

    return true;
}

function periodLabel(snapshot, index) {
    const date = snapshot.period_dates?.[index];

    return date
        ? "P" + (index + 1) + " · " + date.split("-").reverse().join("/")
        : "P" + (index + 1);
}

function priceAt(pack, index) {
    return pack.period_prices_cents == null
        ? pack.price_cents
        : pack.period_prices_cents[index];
}

// Scenario editor

function resize(values, count, fallback) {
    return Array.from({length: count}, (_, index) =>
        index < values.length ? values[index] : fallback
    );
}

function adjustPeriods(count) {
    if (!Number.isInteger(count) || count < 1 || count > 14) {
        return;
    }

    scenario.credits_cents = resize(scenario.credits_cents, count, 0);

    if (scenario.period_dates != null) {
        scenario.period_dates = resize(scenario.period_dates, count, "");
    }

    for (const item of scenario.items) {
        item.demand = resize(item.demand, count, 0);

        for (const pack of item.packs) {
            if (pack.period_prices_cents != null) {
                pack.period_prices_cents = resize(pack.period_prices_cents, count, pack.price_cents);
            }
        }
    }

    render();
    invalidate();
    $("period-count").focus();
}

function renderBudget() {
    const budget = $("budget");
    const fields = node("div", undefined, "fields");
    const periodField = node("label", undefined, "field");
    const select = node("select");
    select.id = "period-count";

    for (let count = 1; count <= 14; count++) {
        const option = node("option", String(count));
        option.value = count;
        option.selected = count === scenario.credits_cents.length;
        select.append(option);
    }

    select.addEventListener("change", () => adjustPeriods(Number(select.value)));
    periodField.append(node("span", "Nombre de périodes"), select);

    fields.append(
        field("Nom du scénario", scenario.name, value => scenario.name = value, {type: "text"}),
        field("Budget initial (€)", scenario.initial_cash_cents,
            value => scenario.initial_cash_cents = value, {cents: true, step: .01, max: 10000}),
        periodField
    );

    budget.replaceChildren(fields);
    budget.append(toggle("Associer des dates aux périodes", scenario.period_dates != null, enabled => {
        scenario.period_dates = enabled ? scenario.credits_cents.map(() => "") : null;
    }));

    if (scenario.period_dates != null) {
        const dates = node("div", undefined, "period-grid date-grid");

        scenario.period_dates.forEach((value, index) => {
            dates.append(field("Date P" + (index + 1), value,
                next => scenario.period_dates[index] = next, {type: "date"}));
        });

        budget.append(node("p", "Dates strictement croissantes. Les dates servent à repérer les périodes ; les besoins restent ceux que vous saisissez."), dates);
    }

    const credits = node("div", undefined, "period-grid");

    scenario.credits_cents.forEach((value, index) => {
        credits.append(field("Crédit P" + (index + 1), value,
            next => scenario.credits_cents[index] = next, {cents: true, step: .01, max: 10000}));
    });

    budget.append(node("p", "Budget supplémentaire au début de chaque période (€)."), credits);
}

function renderPack(item, pack, itemIndex, packIndex) {
    const card = node("div", undefined, "pack-card");
    const row = node("div", undefined, "pack-row");
    const label = "Produit " + (itemIndex + 1) + " · format " + (packIndex + 1);
    card.setAttribute("role", "group");
    card.setAttribute("aria-label", label);

    const remove = button("Retirer", () => {
        item.packs.splice(packIndex, 1);
        render();
        invalidate();
    }, "danger");

    remove.disabled = item.packs.length === 1;
    remove.setAttribute("aria-label", "Retirer " + label);

    row.append(
        field("Quantité", pack.quantity, value => pack.quantity = value, {min: 1, max: 60}),
        field("Prix habituel (€)", pack.price_cents, value => pack.price_cents = value,
            {cents: true, min: .01, max: 10000, step: .01}),
        remove
    );

    card.append(row, toggle("Prix par période — " + label, pack.period_prices_cents != null, enabled => {
        pack.period_prices_cents = enabled ? scenario.credits_cents.map(() => pack.price_cents) : null;
    }));

    if (pack.period_prices_cents != null) {
        const prices = node("div", undefined, "period-grid");

        pack.period_prices_cents.forEach((price, index) => {
            prices.append(field("Prix P" + (index + 1) + " (€)", price,
                value => pack.period_prices_cents[index] = value,
                {cents: true, min: .01, max: 10000, step: .01, optional: true}));
        });

        card.append(node("p", "Chaque prix remplace le prix habituel. Champ vide = format indisponible."), prices);
    }

    return card;
}

function renderItem(item, index) {
    const card = node("article", undefined, "item");
    const head = node("div", undefined, "item-head");
    card.setAttribute("aria-label", "Produit " + (index + 1));
    const remove = button("Retirer", () => {
        scenario.items.splice(index, 1);
        render();
        invalidate();
    }, "danger");

    remove.disabled = scenario.items.length === 1;
    remove.setAttribute("aria-label", "Retirer produit " + (index + 1));
    head.append(node("h3", "Produit " + (index + 1)), remove);

    const fields = node("div", undefined, "fields");

    fields.append(
        field("Nom", item.name, value => item.name = value, {type: "text"}),
        field("Unité", item.unit, value => item.unit = value, {type: "text"}),
        field("Stock initial", item.initial_stock, value => item.initial_stock = value, {max: 60}),
        field("Capacité maximale", item.capacity, value => item.capacity = value, {min: 1, max: 60}),
        field("Stock minimum final", item.minimum_final_stock ?? 0,
            value => item.minimum_final_stock = value, {max: 60})
    );

    const demands = node("div", undefined, "period-grid");

    item.demand.forEach((demand, period) => {
        demands.append(field("Besoin P" + (period + 1), demand,
            value => item.demand[period] = value, {max: 60}));
    });

    const packs = node("div", undefined, "pack-list");

    item.packs.forEach((pack, packIndex) => {
        packs.append(renderPack(item, pack, index, packIndex));
    });

    const add = button("+ Conditionnement", () => {
        item.packs.push({quantity: 1, price_cents: 100});
        render();
        invalidate();
    });

    add.disabled = item.packs.length >= 3;

    card.append(
        head, fields,
        node("h4", "Quantités nécessaires par période"), demands,
        node("h4", "Conditionnements disponibles"), packs, add
    );

    return card;
}

function render() {
    if (!scenario) {
        return;
    }

    renderBudget();
    $("items").replaceChildren(...scenario.items.map(renderItem));
    $("add-item").disabled = scenario.items.length >= 6;
    $("save").disabled = false;
    $("calculate").disabled = calculating;
}

// Results and comparison

function renderPeriod(period, snapshot) {
    const section = node("section", undefined, "period");
    const index = period.period - 1;
    const wrap = node("div", undefined, "table-wrap");
    const table = node("table");
    const head = node("thead");
    const header = node("tr");
    const body = node("tbody");

    section.append(
        node("h3", periodLabel(snapshot, index) + " — " + money(period.cost_cents)),
        node("p", "Budget disponible après achats : " + money(period.cash_cents))
    );

    wrap.tabIndex = 0;
    wrap.setAttribute("role", "region");
    wrap.setAttribute("aria-label", "Achats de " + periodLabel(snapshot, index));

    for (const title of ["Produit", "Achats", "Besoin", "Stock final"]) {
        const cell = node("th", title);
        cell.scope = "col";
        header.append(cell);
    }

    head.append(header);

    snapshot.items.forEach((item, itemIndex) => {
        const row = node("tr");
        const purchases = period.purchases[itemIndex].flatMap((count, packIndex) => {
            const pack = item.packs[packIndex];

            return count ? [count + " × " + pack.quantity + " (" + money(priceAt(pack, index)) + "/lot)"] : [];
        });

        const name = node("th", item.name);
        name.scope = "row";
        row.append(name);

        for (const value of [purchases.join(" + ") || "Aucun", item.demand[index] + " " + item.unit,
            period.stock[itemIndex] + " " + item.unit]) {
            row.append(node("td", value));
        }

        body.append(row);
    });

    table.append(head, body);
    wrap.append(table);
    section.append(wrap);

    return section;
}

function resultView(result, snapshot) {
    currentPlan = result.status === "optimal" ? {result, snapshot} : null;
    $("reference").disabled = !currentPlan;
    $("export").disabled = !currentPlan;
    $("summary").replaceChildren();
    $("periods").replaceChildren();
    $("results").hidden = false;
    showComparison();

    if (!currentPlan) {
        const text = result.status === "infeasible"
            ? "Aucun plan réalisable pour les contraintes renseignées. Première période sans solution : " +
                periodLabel(snapshot, result.failed_period - 1) + ". Vérifiez les données, disponibilités et stocks minimums. Ne diminuez pas un besoin essentiel pour forcer un résultat."
            : "Le calcul n'a pas certifié de plan optimal. La limite peut avoir été atteinte ; cela ne prouve pas une impossibilité.";

        $("summary").append(node("p", text, "result-alert"));

        return;
    }

    const metrics = node("div", undefined, "metric-grid");

    for (const [label, value] of [
        ["Coût des achats", money(result.total_cost_cents)],
        ["Budget restant", money(result.periods.at(-1).cash_cents)],
        ["Périodes couvertes", result.periods.length]
    ]) {
        const metric = node("div", label, "metric");
        metric.append(node("strong", String(value)));
        metrics.append(metric);
    }

    $("summary").append(metrics, node("p", "Plan optimal pour les données saisies et le modèle V0.3. Les prix et disponibilités restent hypothétiques."));
    $("periods").append(...result.periods.map(period => renderPeriod(period, snapshot)));
}

function comparableInputs(snapshot) {
    return JSON.stringify({
        dates: snapshot.period_dates ?? null,
        items: snapshot.items.map(item => ({
            name: item.name,
            unit: item.unit,
            initial_stock: item.initial_stock,
            minimum_final_stock: item.minimum_final_stock ?? 0,
            demand: item.demand
        }))
    });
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
        panel.append(node("p", "Comparaison impossible : calendrier, besoins ou contraintes de stock différents."));

        return;
    }

    const before = referencePlan.result;
    const after = currentPlan.result;
    const sameStock = JSON.stringify(before.periods.at(-1).stock) === JSON.stringify(after.periods.at(-1).stock);

    panel.append(
        node("p", "Référence : " + money(before.total_cost_cents)),
        node("p", "Plan actuel : " + money(after.total_cost_cents)),
        node("p", sameStock
            ? "Écart de coût simulé : " + money(after.total_cost_cents - before.total_cost_cents)
            : "Stocks finaux différents : aucun gain comparable ne peut être affirmé.")
    );

    currentPlan.snapshot.items.forEach((item, index) => {
        panel.append(node("p", item.name + " : " + before.periods.at(-1).stock[index] +
            " → " + after.periods.at(-1).stock[index] + " " + item.unit));
    });
}

// API and persistence

async function request(path, options = {}) {
    const response = await fetch(path, {
        ...options,
        headers: {"Content-Type": "application/json", ...(options.headers || {})}
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({detail: "Erreur serveur"}));
        const detail = Array.isArray(error.detail)
            ? error.detail.map(entry => entry.loc.slice(1).join(" / ") + ": " + entry.msg).join(" ; ")
            : String(error.detail || "Erreur serveur");

        throw new Error(detail);
    }

    return response.status === 204 ? null : response.json();
}

async function loadScenario(path, text) {
    const next = await request(path);
    scenario = next;
    invalidate();
    render();
    message(text);
}

async function loadSaved() {
    const list = $("saved");
    list.replaceChildren();

    try {
        const rows = await request("/api/v1/scenarios");

        if (!rows.length) {
            list.append(node("p", "Aucun scénario enregistré."));
        }

        for (const row of rows) {
            const line = node("div", undefined, "saved-row");
            const path = "/api/v1/scenarios/" + row.id;

            line.append(
                button(row.name, () => loadScenario(path, "Scénario chargé.").catch(error => message(error.message, true))),
                button("Supprimer", async () => {
                    if (!confirm("Supprimer ce scénario enregistré ?")) {
                        return;
                    }

                    try {
                        await request(path, {method: "DELETE"});
                        await loadSaved();
                        message("Scénario supprimé.");
                    } catch (error) {
                        message(error.message, true);
                    }
                }, "danger")
            );

            list.append(line);
        }
    } catch (error) {
        list.append(node("p", "Enregistrements indisponibles."));
    }
}

async function calculate() {
    if (calculating || !validForm()) {
        return;
    }

    calculating = true;
    $("calculate").disabled = true;
    invalidate();
    message("Calcul en cours…");

    const snapshot = structuredClone(scenario);
    const startRevision = revision;

    try {
        const result = await request("/api/v1/plan", {
            method: "POST",
            body: JSON.stringify(snapshot)
        });

        if (revision !== startRevision) {
            message("Données modifiées pendant le calcul. Relancez le calcul.", true);

            return;
        }

        resultView(result, snapshot);
        message("Calcul terminé.");
    } catch (error) {
        message(error.message, true);
    } finally {
        calculating = false;
        $("calculate").disabled = false;
    }
}

// User actions

$("example").addEventListener("click", () => {
    loadScenario("/example.json", "Exemple chargé.").catch(error => message(error.message, true));
});

$("promotion-example").addEventListener("click", () => {
    loadScenario("/promotion.json", "Exemple promotion chargé.").catch(error => message(error.message, true));
});

$("add-item").addEventListener("click", () => {
    if (!scenario || scenario.items.length >= 6) {
        return;
    }

    scenario.items.push({
        name: "Nouveau produit " + (scenario.items.length + 1),
        unit: "unité",
        initial_stock: 0,
        capacity: 10,
        minimum_final_stock: 0,
        demand: Array(scenario.credits_cents.length).fill(1),
        packs: [{quantity: 1, price_cents: 100}]
    });

    render();
    invalidate();
});

$("calculate").addEventListener("click", calculate);

$("save").addEventListener("click", async () => {
    if (!validForm()) {
        return;
    }

    try {
        await request("/api/v1/scenarios", {method: "POST", body: JSON.stringify(scenario)});
        message("Copie enregistrée.");
        await loadSaved();
    } catch (error) {
        message(error.message, true);
    }
});

$("reference").addEventListener("click", () => {
    if (!currentPlan) {
        return;
    }

    referencePlan = structuredClone(currentPlan);
    showComparison();
    message("Référence conservée pour cette session.");
});

$("export").addEventListener("click", () => {
    if (!currentPlan) {
        return;
    }

    const blob = new Blob([JSON.stringify(currentPlan, null, 4)], {type: "application/json"});
    const url = URL.createObjectURL(blob);
    const link = node("a");

    link.href = url;
    link.download = "reserve-plan.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
});

loadScenario("/example.json", "Exemple chargé.").then(loadSaved).catch(error => message(error.message, true));

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
}
