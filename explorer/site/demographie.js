/* Données démographiques du jeu courant du registre window.SITE (data/site.js, généré depuis
   explorer/datasets/) — reconstruction des onglets « Populational data » et
   « Population (historical) » du classeur Stats.xlsx).
     ?annee=2022-2023&portee=quebec|region|etab&id=…
   Portrait d'un exercice : page 23 du formulaire (2013-2014 et après) ou pages 4A et 4B, ligne 08 (avant),
   avec les colonnes calculées du classeur (45 ans et plus, part des 45 ans et plus).
   Historique : usagers différents desservis par groupe d'âge harmonisé, population du Québec, prévalence,
   variation et vieillissement, de 2010-2011 au dernier exercice. */
"use strict";

const SITE = window.SITE;
const DS = SITE.datasets[SITE.courant];   // jeu courant (déclaration explorer/datasets/<id>/dataset.json)
const NS = window[DS.prefixe_export];      // namespace des données exportées (window.AS485)
const META = NS.meta;
const POP = NS.population || { quebec: {}, regions: {}, annee: {}, statut: {} };
const $ = (id) => document.getElementById(id);
const PAGE = location.pathname.split("/").pop() || "index.html";
const VUE = (DS.vues || []).find((v) => v.page === PAGE) || {};
const NF = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 0 });
const NF2 = new Intl.NumberFormat("fr-CA", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const PC = new Intl.NumberFormat("fr-CA", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });
const ANNEES = Object.keys(META.annees).sort();
const FORM_NOM = DS.form_nom;

let etat = { annee: ANNEES[ANNEES.length - 1], portee: "quebec", id: "" };
const DATA = {};
const GAB = {};
let EXPORT = [];

/* ---------- utilitaires ---------- */
const texte = (s) => (s == null ? "" : String(s));
function esc(s) {
  return texte(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}
const court = (a) => `${a.slice(2, 4)}-${a.slice(7)}`;
const charges = {};
function charger(src) {
  if (!charges[src]) {
    charges[src] = new Promise((ok, ko) => {
      const s = document.createElement("script");
      s.src = src;
      s.onload = ok;
      s.onerror = () => ko(new Error("Impossible de charger " + src));
      document.head.appendChild(s);
    });
  }
  return charges[src];
}
async function toutCharger() {
  const fams = [...new Set(ANNEES.map((a) => META.annees[a].famille))];
  await Promise.all([...ANNEES.map((a) => charger(`data/${a}.js`)), ...fams.map((f) => charger(`data/gabarits/${f}.js`))]);
  for (const a of ANNEES) DATA[a] = NS["annee:" + a].cellules;
  for (const f of fams) GAB[f] = NS["gabarit:" + f];
}
function nomEtab(no) { return (META.etablissements[no] || {}).nom || no; }
function nomEntite() {
  if (etat.portee === "etab") return `${nomEtab(etat.id)} (${etat.id})`;
  if (etat.portee === "region") return `Région ${String(etat.id).padStart(2, "0")} – ${META.regions[etat.id]}`;
  return "Ensemble du Québec";
}
const avant2013 = (a) => a < "2013-2014";

/* ---------- URL ---------- */
function lireURL() {
  const p = new URLSearchParams(location.search);
  if (ANNEES.includes(p.get("annee"))) etat.annee = p.get("annee");
  if (["quebec", "region", "etab"].includes(p.get("portee"))) etat.portee = p.get("portee");
  etat.id = p.get("id") || "";
}
function urlEtat() {
  const p = new URLSearchParams({ annee: etat.annee, portee: etat.portee });
  if (etat.portee !== "quebec") p.set("id", etat.id);
  return location.origin + location.pathname + "?" + p.toString();
}
function urlPage(annee, page) {
  const p = new URLSearchParams({ annee, portee: etat.portee });
  if (etat.portee !== "quebec") p.set("id", etat.id);
  p.set("page", page);
  return "index.html?" + p.toString();
}

/* ---------- valeurs ---------- */
/* Établissements additionnés pour l'exercice (même règle que la vue Évolution). */
function entites(annee) {
  const cel = DATA[annee];
  const tous = Object.keys(cel);
  if (etat.portee === "quebec") return { nos: tous, rem: "" };
  if (etat.portee === "region") return { nos: tous.filter((no) => String((META.etablissements[no] || {}).rss) === etat.id), rem: "" };
  if (cel[etat.id]) return { nos: [etat.id], rem: "" };
  const succ = (META.etablissements[etat.id] || {}).successeur;
  if (succ && cel[succ]) return { nos: [succ], rem: `successeur : ${nomEtab(succ)}` };
  const pred = tous.filter((no) => (META.etablissements[no] || {}).successeur === etat.id);
  if (pred.length) return { nos: pred, rem: `prédécesseur${pred.length > 1 ? "s" : ""} : ${pred.map(nomEtab).join(", ")}` };
  return { nos: [], rem: "" };
}
/* somme d'une ou plusieurs colonnes d'une ligne ; null = aucune valeur, NaN = ambigu */
function cellule(annee, page, l, cols) {
  const { nos } = entites(annee);
  let v = 0, n = 0;
  for (const no of nos) {
    const cs = (DATA[annee][no] || {})[page];
    if (!cs) continue;
    for (const c of cols) {
      const k = `${l}.${c}`;
      if (!(k in cs)) continue;
      if (cs[k] === null) return NaN;
      v += cs[k]; n++;
    }
  }
  if (!n) return META.annees[annee].zeros_omis && nos.length ? 0 : null;
  return v;
}
const ok = (v) => typeof v === "number" && !Number.isNaN(v);
const somme = (...vs) => (vs.some((v) => Number.isNaN(v)) ? NaN : vs.every((v) => v === null) ? null : vs.reduce((s, v) => s + (v || 0), 0));
const ratio = (a, b) => (ok(a) && ok(b) && b > 0 ? a / b : null);

function td(v, { fmt = "n", lien = "", titre = "", cls = "" } = {}) {
  if (Number.isNaN(v)) return `<td class="v ambigu ${cls}" title="Valeur ambiguë dans le CSV publié">?</td>`;
  if (v === null || v === undefined) return `<td class="v vide ${cls}">–</td>`;
  const t = fmt === "%" ? PC.format(v) : fmt === "‰" ? NF2.format(v * 1000) : fmt === "var" ? (v > 0 ? "+" : "") + NF.format(v) : NF.format(v);
  const contenu = lien ? `<a href="${esc(lien)}"${titre ? ` title="${esc(titre)}"` : ""}>${t}</a>` : t;
  return `<td class="v ${cls}"${!lien && titre ? ` title="${esc(titre)}"` : ""}>${contenu}</td>`;
}

/* ---------- portrait d'un exercice ---------- */
const AGES_23 = ["0 à 4 ans", "5 à 11 ans", "12 à 17 ans", "18 à 21 ans", "22 à 44 ans", "45 à 64 ans",
  "65 à 74 ans", "75 ans et plus", "Total (C.1 à C.8)"];
const AGES_HIST = ["22 à 30 ans", "31 à 40 ans", "41 à 50 ans", "51 à 60 ans", "61 à 70 ans", "71 à 80 ans",
  "81 ans et plus", "Total (C.1 à C.7)"];
const AGES_4 = ["0-4 ans", "5-17 ans", "18-21 ans", "22-44 ans", "45-64 ans", "65 ans et plus", "Total"];

function libelle(fam, page, l, defaut) {
  const p = GAB[fam] && GAB[fam].pages[page];
  if (p) for (const b of p.blocs) if (b.lignes[l] && b.lignes[l].libelle) return b.lignes[l].libelle;
  return defaut;
}
function titrePage(fam, page, defaut) {
  return (GAB[fam] && GAB[fam].pages[page] && GAB[fam].pages[page].titre) || defaut;
}

/* tableau de formulaire + colonnes calculées ; lignes : [{lib, no, unite, vals:[…], src:{page,l}}] */
function tableau(titre, entetes, calc, lignes, annee, tableauId) {
  let h = `<section class="bloc"><h3>${esc(titre)}</h3><table class="form"><thead>` +
    `<tr class="nums"><th></th><th class="no"></th><th class="unite"></th>${entetes.map((_, i) => `<th>${String(i + 1).padStart(2, "0")}</th>`).join("")}` +
    `<th class="sep"></th>${calc.map(() => `<th class="calc">calc.</th>`).join("")}</tr>` +
    `<tr><th>Description</th><th class="no">L.</th><th class="unite">Unité</th>${entetes.map((e) => `<th>${esc(e)}</th>`).join("")}` +
    `<th class="sep"></th>${calc.map((c) => `<th class="calc">${esc(c.nom)}</th>`).join("")}</tr></thead><tbody>`;
  for (const r of lignes) {
    h += `<tr><td class="lib">${esc(r.lib)}</td><td class="no">${r.no}</td><td class="unite">${esc(r.unite)}</td>`;
    r.vals.forEach((v, i) => {
      const ref = r.src ? `Page ${r.src.page}, ligne ${r.src.l}, colonne ${i + 1}` : "Calculé";
      h += td(v, { lien: r.src ? urlPage(annee, r.src.page) : "", titre: ref, cls: r.src ? "" : "calc" });
      EXPORT.push(["portrait", tableauId, annee, r.lib, entetes[i], ok(v) ? v : "", r.unite, r.src ? ref : "calculé"]);
    });
    h += `<td class="sep"></td>`;
    for (const c of calc) {
      const v = c.f(r.vals);
      h += td(v, { fmt: c.fmt, cls: "calc", titre: c.aide });
      EXPORT.push(["portrait", tableauId, annee, r.lib, c.nom, ok(v) ? (c.fmt === "%" ? Math.round(v * 10000) / 10000 : v) : "",
        c.fmt === "%" ? "%" : r.unite, "calculé : " + c.aide]);
    }
    h += `</tr>`;
  }
  return h + `</tbody></table></section>`;
}

function rendrePortrait() {
  const a = etat.annee;
  const fam = META.annees[a].famille;
  const { rem } = entites(a);
  let h = `<div class="entete"><div><span class="etiq">Territoire :</span> <strong>${esc(nomEntite())}</strong>` +
    `${rem ? ` <small class="etiq">(${esc(rem)})</small>` : ""}</div>
    <div class="code">${esc(DS.titre)} · Démographie</div>
    <div><span class="etiq">Exercice :</span> ${esc(a)} (formulaire ${esc(fam)})</div>
    <div class="code etiq">Du 1er avril au 31 mars</div></div>`;
  if (!avant2013(a)) {
    h += `<h2 class="titre-page">Page 23 – ${esc(titrePage(fam, "23", "Répartition des usagers différents desservis par groupe d'âge et par déficience"))}</h2>`;
    const L = [1, 2, 3].map((l) => ({
      lib: libelle(fam, "23", l, ["", "Déficience intellectuelle", "Trouble du spectre de l'autisme", "Total (L.1 + L.2)"][l]),
      no: String(l).padStart(2, "0"), unite: "usagers différents", src: { page: "23", l },
      vals: AGES_23.map((_, i) => cellule(a, "23", l, [i + 1])),
    }));
    h += tableau("Déficience (usagers différents)", AGES_23, [
      { nom: "45 à 64 ans", f: (v) => v[5], aide: "C.6" },
      { nom: "65 ans et plus", f: (v) => somme(v[6], v[7]), aide: "C.7 + C.8" },
      { nom: "45 ans et plus", f: (v) => somme(v[5], v[6], v[7]), aide: "C.6 + C.7 + C.8" },
      { nom: "% 45 ans et plus", fmt: "%", f: (v) => ratio(somme(v[5], v[6], v[7]), v[8]), aide: "(C.6 + C.7 + C.8) / C.9" },
    ], L, a, "page23_deficience");
    const H = [4, 5, 6, 7, 8].map((l) => ({
      lib: libelle(fam, "23", l, ""), no: String(l).padStart(2, "0"), unite: "clients", src: { page: "23", l },
      vals: AGES_HIST.map((_, i) => cellule(a, "23", l, [i + 1])),
    }));
    h += tableau("Clientèle historique : nombre de clients par type de résidence", AGES_HIST, [
      { nom: "41 à 60 ans", f: (v) => somme(v[2], v[3]), aide: "C.3 + C.4" },
      { nom: "61 ans et plus", f: (v) => somme(v[4], v[5], v[6]), aide: "C.5 + C.6 + C.7" },
      { nom: "41 ans et plus", f: (v) => somme(v[2], v[3], v[4], v[5], v[6]), aide: "C.3 à C.7" },
      { nom: "% 41 ans et plus", fmt: "%", f: (v) => ratio(somme(v[2], v[3], v[4], v[5], v[6]), v[7]), aide: "(C.3 à C.7) / C.8" },
    ], H, a, "page23_clientele_historique");
  } else {
    h += `<h2 class="titre-page">Pages 4A et 4B, ligne 08 – Usagers « différents » desservis du 1er avril au 31 mars</h2>`;
    h += `<p class="sous-titre">Avant 2013-2014, le formulaire n'a pas de page 23 : la répartition par âge vient de la
      ligne 08 des pages 4A (déficience intellectuelle) et 4B (trouble envahissant du développement), qui excluent
      les usagers admis. La clientèle historique par type de résidence n'existe pas encore.</p>`;
    const di = AGES_4.map((_, i) => cellule(a, "4A", 8, [i + 1]));
    const ted = AGES_4.map((_, i) => cellule(a, "4B", 8, [i + 1]));
    const L = [
      { lib: libelle(fam, "4A", 8, "Usagers « différents » desservis") + " – déficience intellectuelle (page 4A)", no: "08",
        unite: "usagers différents", src: { page: "4A", l: 8 }, vals: di },
      { lib: libelle(fam, "4B", 8, "Usagers « différents » desservis") + " – trouble envahissant du développement (page 4B)", no: "08",
        unite: "usagers différents", src: { page: "4B", l: 8 }, vals: ted },
      { lib: "Total DI et TED (4A + 4B)", no: "", unite: "usagers différents", vals: di.map((v, i) => somme(v, ted[i])) },
    ];
    h += tableau("Usagers « différents » desservis par groupe d'âge", AGES_4, [
      { nom: "45 à 64 ans", f: (v) => v[4], aide: "C.5" },
      { nom: "65 ans et plus", f: (v) => v[5], aide: "C.6" },
      { nom: "45 ans et plus", f: (v) => somme(v[4], v[5]), aide: "C.5 + C.6" },
      { nom: "% 45 ans et plus", fmt: "%", f: (v) => ratio(somme(v[4], v[5]), v[6]), aide: "(C.5 + C.6) / C.7" },
    ], L, a, "pages4A4B_ligne08");
  }
  return h;
}

/* ---------- historique ---------- */
const GROUPES = ["0-4 ans", "5-17 ans", "18-21 ans", "22-44 ans", "45-64 ans", "65 ans et plus", "Total"];
const COLS_23 = [[1], [2, 3], [4], [5], [6], [7, 8], [9]];
const COLS_4 = [[1], [2], [3], [4], [5], [6], [7]];
/* clientèle : di | tsa | total -> 7 valeurs harmonisées et la source */
function groupes(annee, clientele) {
  if (avant2013(annee)) {
    const pages = clientele === "di" ? ["4A"] : clientele === "tsa" ? ["4B"] : ["4A", "4B"];
    return { vals: COLS_4.map((cs) => somme(...pages.map((p) => cellule(annee, p, 8, cs)))), src: { page: pages[0], l: 8, txt: `page${pages.length > 1 ? "s 4A + 4B" : " " + pages[0]}, ligne 08` } };
  }
  const l = { di: 1, tsa: 2, total: 3 }[clientele];
  return { vals: COLS_23.map((cs) => cellule(annee, "23", l, cs)), src: { page: "23", l, txt: `page 23, ligne ${String(l).padStart(2, "0")}` } };
}
/* Population du territoire pour un exercice (ISQ, 1er juillet N+1). Un établissement n'a de population que
   s'il est le seul de sa région sociosanitaire cet exercice-là (CISSS d'une région entière, ou CRDITED régional). */
function population(a) {
  if (etat.portee === "quebec") return { pop: POP.quebec[a] || null, popRem: "Ensemble du Québec" };
  if (etat.portee === "region") return { pop: (POP.regions[etat.id] || {})[a] || null, popRem: `Région ${etat.id}` };
  const { nos } = entites(a);
  const rss = [...new Set(nos.map((no) => String((META.etablissements[no] || {}).rss)))];
  if (rss.length !== 1) return { pop: null, popRem: "" };
  const tous = Object.keys(DATA[a]).filter((no) => String((META.etablissements[no] || {}).rss) === rss[0]);
  if (tous.length !== nos.length) return { pop: null, popRem: "plusieurs établissements dans la région : pas de population propre" };
  return { pop: (POP.regions[rss[0]] || {})[a] || null, popRem: `population de la région ${rss[0]} (seul établissement de la région)` };
}
const libPop = () => (etat.portee === "quebec" ? "Population du Québec" : "Population du territoire");
function titrePop(r) {
  if (!r.pop) return r.popRem || "Population non disponible pour ce territoire";
  return `ISQ, population au 1er juillet ${POP.annee[r.a]}${POP.statut[r.a] === "p" ? " (provisoire)" : POP.statut[r.a] === "r" ? " (révisée)" : ""} · ${r.popRem}`;
}

function serieHistorique(clientele) {
  return ANNEES.map((a) => {
    const { vals, src } = groupes(a, clientele);
    const tot = vals[6];
    const p45 = somme(vals[4], vals[5]);
    const { pop, popRem } = population(a);
    return { a, vals, src, tot, p45, part45: ratio(p45, tot), pop, popRem, prev: ratio(tot, pop) };
  });
}
const CLIENTELES = [
  { id: "di", nom: "Déficience intellectuelle", detail: "page 4A avant 2013-2014, page 23 ligne 01 ensuite" },
  { id: "tsa", nom: "Trouble du spectre de l'autisme (TED avant 2013-2014)", detail: "page 4B avant 2013-2014, page 23 ligne 02 ensuite" },
  { id: "total", nom: "Total DI et TSA", detail: "pages 4A + 4B avant 2013-2014, page 23 ligne 03 ensuite" },
];

function variation(x, y) { return ok(x) && ok(y) && x !== 0 ? (y - x) / x : null; }

function tableauHistorique(cl) {
  const S = serieHistorique(cl.id);
  const prevOk = true;
  let h = `<section class="bloc"><h3>${esc(cl.nom)} <span class="u">${esc(cl.detail)}</span></h3>` +
    `<table class="form temps"><thead><tr><th>Exercice</th><th>Source</th>` +
    GROUPES.map((g) => `<th>${esc(g)}</th>`).join("") +
    `<th class="sep"></th><th class="calc">Variation annuelle</th><th class="calc">45 ans et plus</th><th class="calc">% 45 ans et plus</th>` +
    (prevOk ? `<th class="calc">${libPop()}</th><th class="calc">Prévalence (‰)</th>` : "") +
    `</tr><tr class="nums"><th></th><th></th>${GROUPES.map(() => `<th>usagers</th>`).join("")}<th class="sep"></th>` +
    `<th class="calc">usagers</th><th class="calc">usagers</th><th class="calc">%</th>` +
    (prevOk ? `<th class="calc">habitants</th><th class="calc">pour 1 000 hab.</th>` : "") + `</tr></thead><tbody>`;
  let rupture = false;
  S.forEach((r, i) => {
    if (!avant2013(r.a) && !rupture && i > 0) {
      rupture = true;
      h += `<tr class="groupe"><td colspan="${GROUPES.length + 6 + (prevOk ? 2 : 0)}">Refonte de 2013-2014 : page 23 (groupes d'âge plus fins, regroupés ici)</td></tr>`;
    }
    const prec = S[i - 1];
    const varAn = prec && ok(prec.tot) && ok(r.tot) ? r.tot - prec.tot : null;
    h += `<tr><td>${r.a}</td><td class="lib-col">${esc(r.src.txt)}</td>` +
      r.vals.map((v, j) => td(v, { lien: urlPage(r.a, r.src.page), titre: `${r.src.txt}, ${GROUPES[j]}` })).join("") +
      `<td class="sep"></td>` + td(varAn, { fmt: "var", cls: "calc" }) + td(r.p45, { cls: "calc" }) + td(r.part45, { fmt: "%", cls: "calc" }) +
      (prevOk ? td(r.pop, { cls: "calc", titre: titrePop(r) }) + td(r.prev, { fmt: "‰", cls: "calc" }) : "") +
      `</tr>`;
    r.vals.forEach((v, j) => EXPORT.push(["historique", cl.id, r.a, cl.nom, GROUPES[j], ok(v) ? v : "", "usagers différents", r.src.txt]));
    EXPORT.push(["historique", cl.id, r.a, cl.nom, "45 ans et plus", ok(r.p45) ? r.p45 : "", "usagers différents", "calculé : 45-64 + 65 et plus"]);
    EXPORT.push(["historique", cl.id, r.a, cl.nom, "% 45 ans et plus", ok(r.part45) ? Math.round(r.part45 * 10000) / 10000 : "", "%", "calculé"]);
    if (prevOk) {
      EXPORT.push(["historique", cl.id, r.a, cl.nom, libPop(), r.pop || "", "habitants", r.pop ? `${POP.source}, 1er juillet ${POP.annee[r.a]}` : r.popRem]);
      EXPORT.push(["historique", cl.id, r.a, cl.nom, "Prévalence", ok(r.prev) ? Math.round(r.prev * 1e6) / 1000 : "", "pour 1 000 habitants", "calculé : total / population"]);
    }
  });
  // variations sur la période, comme dans Stats.xlsx (depuis 2013-2014 et depuis le premier exercice)
  const dernier = [...S].reverse().find((r) => ok(r.tot));
  for (const debut of [S.find((r) => r.a === "2013-2014"), S.find((r) => ok(r.tot))]) {
    if (!debut || !dernier || debut === dernier) continue;
    h += `<tr class="variation"><td colspan="2"><strong>Variation ${court(debut.a)} → ${court(dernier.a)}</strong></td>` +
      GROUPES.map((_, j) => td(variation(debut.vals[j], dernier.vals[j]), { fmt: "%" })).join("") +
      `<td class="sep"></td>` + td(ok(debut.tot) && ok(dernier.tot) ? dernier.tot - debut.tot : null, { fmt: "var", cls: "calc" }) +
      td(variation(debut.p45, dernier.p45), { fmt: "%", cls: "calc" }) +
      td(ok(debut.part45) && ok(dernier.part45) ? dernier.part45 - debut.part45 : null, { fmt: "%", cls: "calc", titre: "Écart en points de pourcentage" }) +
      (prevOk ? td(variation(debut.pop, dernier.pop), { fmt: "%", cls: "calc" }) + td(variation(debut.prev, dernier.prev), { fmt: "%", cls: "calc" }) : "") +
      `</tr>`;
  }
  return { html: h + `</tbody></table></section>`, S };
}

const COULEURS = ["#1f4e79", "#b5562a", "#4d7c32"];
function graphique(series, { titre, fmt = (v) => NF.format(v), unite = "", min0 = true }) {
  const W = 720, H = 250, g = 64, d = 20, hh = 30, b = 28;
  const ys = series.flatMap((s) => s.vals.filter(ok));
  if (ys.length < 2) return "";
  let min = min0 ? 0 : Math.min(...ys), max = Math.max(...ys);
  if (max === min) max = min + 1;
  const n = ANNEES.length;
  const x = (i) => g + (i / (n - 1)) * (W - g - d);
  const y = (v) => hh + (1 - (v - min) / (max - min)) * (H - hh - b);
  let s = `<figure class="graphe"><svg class="graphique" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(titre)}">`;
  s += `<text class="axe" x="${g}" y="12">${esc(titre)}${unite ? " (" + esc(unite) + ")" : ""}</text>`;
  for (const t of [min, (min + max) / 2, max])
    s += `<line class="grille" x1="${g}" x2="${W - d}" y1="${y(t)}" y2="${y(t)}"/><text class="axe" x="${g - 6}" y="${y(t) + 4}" text-anchor="end">${fmt(t)}</text>`;
  ANNEES.forEach((a, i) => { if (i % 2 === 0 || i === n - 1) s += `<text class="axe" x="${x(i)}" y="${H - 8}" text-anchor="middle">${court(a)}</text>`; });
  const i13 = ANNEES.indexOf("2013-2014");
  if (i13 > 0) s += `<line class="rupture" x1="${(x(i13) + x(i13 - 1)) / 2}" x2="${(x(i13) + x(i13 - 1)) / 2}" y1="${hh}" y2="${H - b}"><title>Refonte du formulaire en 2013-2014</title></line>`;
  series.forEach((se, k) => {
    let p = "";
    se.vals.forEach((v, i) => { if (ok(v)) p += `${i > 0 && ok(se.vals[i - 1]) ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`; });
    s += `<path d="${p}" fill="none" stroke="${COULEURS[k]}" stroke-width="2"/>`;
    se.vals.forEach((v, i) => { if (ok(v)) s += `<circle cx="${x(i)}" cy="${y(v)}" r="3" fill="${COULEURS[k]}"><title>${esc(se.nom)}, ${ANNEES[i]} : ${fmt(v)}</title></circle>`; });
  });
  s += `</svg><p class="legende">${series.map((se, k) => `<span><i style="background:${COULEURS[k]}"></i>${esc(se.nom)}</span>`).join("")}</p></figure>`;
  return s;
}

function rendreHistorique() {
  let h = `<h2 class="titre-page" id="historique">Historique ${ANNEES[0]} à ${ANNEES[ANNEES.length - 1]} : usagers différents desservis par groupe d'âge</h2>`;
  h += `<p class="sous-titre">Groupes d'âge harmonisés sur ceux d'avant 2013-2014 : à partir de la page 23, « 5-17 ans » = 5 à 11 ans + 12 à 17 ans
    et « 65 ans et plus » = 65 à 74 ans + 75 ans et plus.</p>`;
  const res = CLIENTELES.map(tableauHistorique);
  h += `<div class="graphes">` + graphique(res.map((r, k) => ({ nom: CLIENTELES[k].nom, vals: r.S.map((x) => x.tot) })),
    { titre: "Usagers différents desservis", unite: "usagers" }) +
    graphique(res.map((r, k) => ({ nom: CLIENTELES[k].nom, vals: r.S.map((x) => x.part45) })),
      { titre: "Part des 45 ans et plus", unite: "%", fmt: (v) => PC.format(v) }) + `</div>`;
  h += res.map((r) => r.html).join("");
  return h;
}

function notes() {
  const n = [
    "Usagers différents : une personne desservie par plusieurs centres d'activités de l'établissement n'est comptée " +
    "qu'une fois. Clientèle historique : nombre de clients. Les colonnes « calc. » (fond gris) sont calculées par " +
    "l'explorateur, comme dans le classeur Stats.xlsx ; elles ne figurent pas au formulaire.",
    "Avant 2013-2014, les pages 4A et 4B excluent les usagers admis ; la page 23 qui les remplace couvre tous les " +
    "centres d'activités. Le saut entre 2012-2013 et 2013-2014 vient en partie de ce changement.",
  ];
  n.push(`Population : ${esc(POP.source)} (<code>explorer/demographie/population_isq.csv</code>). Comme dans ` +
    "Stats.xlsx, l'exercice N-(N+1) prend la population au 1er juillet N+1. Les régions sociosanitaires suivent les " +
    "régions administratives, sauf la région 04 = Mauricie + Centre-du-Québec. Les limites sont celles de 2025 " +
    "(l'Estrie comprend la Haute-Yamaska et Brome-Missisquoi depuis 2021). Prévalence = usagers différents desservis / " +
    "population, pour 1 000 habitants. Pour un établissement, la prévalence n'est calculée que s'il est le seul de sa " +
    "région cet exercice-là.");
  const omis = ANNEES.filter((a) => META.annees[a].zeros_omis);
  if (omis.length) n.push(`Le fichier ${omis.join(", ")} omet les zéros : une cellule absente y vaut 0.`);
  if (etat.portee === "region") n.push("Valeurs régionales : sommes des établissements de la région.");
  if (etat.portee === "etab")
    n.push("Avant la réforme de 2015, un CISSS/CIUSSS est représenté par ses prédécesseurs (additionnés) ; après, " +
      "un ancien établissement est représenté par son successeur.");
  n.push("Chaque valeur du formulaire renvoie à la page brute de l'exercice dans l'explorateur. « – » : aucune valeur " +
    "publiée ; « ? » : valeur ambiguë dans le CSV publié.");
  return `<div class="notes">${n.map((x) => `<p>${x}</p>`).join("")}</div>`;
}

/* ---------- sélecteurs ---------- */
function remplirSelect(sel, options, valeur) {
  sel.innerHTML = "";
  for (const o of options) {
    if (o.groupe) {
      const g = document.createElement("optgroup");
      g.label = o.groupe;
      for (const oo of o.options) g.appendChild(new Option(oo.label, oo.value));
      sel.appendChild(g);
    } else sel.appendChild(new Option(o.label, o.value));
  }
  sel.value = valeur;
}
function remplirSelecteurs() {
  remplirSelect($("annee"), [...ANNEES].reverse().map((a) => ({ label: a, value: a })), etat.annee);
  $("portee").value = etat.portee;
  remplirSelect($("region"), Object.entries(META.regions).map(([r, n]) =>
    ({ label: `${String(r).padStart(2, "0")} – ${n}`, value: r })), etat.id);
  const groupes = {};
  for (const [no, e] of Object.entries(META.etablissements)) {
    const t = e.type || "Autre";
    (groupes[t] = groupes[t] || []).push({ label: e.nom, value: no });
  }
  const ordre = ["CISSS/CIUSSS", "Avant la réforme", "Autre établissement"];
  remplirSelect($("etab"), Object.keys(groupes).sort((a, b) => ordre.indexOf(a) - ordre.indexOf(b)).map((g) => ({
    groupe: g === "Avant la réforme" ? "CRDITED et CR (avant la réforme de 2015)" : g,
    options: groupes[g].sort((a, b) => a.label.localeCompare(b.label, "fr")),
  })), etat.id);
  $("lab-region").hidden = etat.portee !== "region";
  $("lab-etab").hidden = etat.portee !== "etab";
  $("vers-pages").href = urlPage(etat.annee, avant2013(etat.annee) ? "4A" : "23");
}

function actualiser(pousser = true) {
  if (etat.portee === "region" && !META.regions[etat.id]) etat.id = Object.keys(META.regions)[0];
  if (etat.portee === "etab" && !META.etablissements[etat.id])
    etat.id = Object.keys(META.etablissements).find((no) => META.etablissements[no].type === "CISSS/CIUSSS");
  remplirSelecteurs();
  EXPORT = [];
  $("feuille").innerHTML = rendrePortrait() + rendreHistorique() + notes();
  document.title = `${DS.titre} · Démographie – ${nomEntite()}`;
  if ($("ariane-detail")) $("ariane-detail").textContent = `${nomEntite()} · ${etat.annee}`;
  const url = urlEtat();
  if (pousser && url !== location.href) history.pushState(null, "", url);
  else history.replaceState(null, "", url);
}

/* ---------- export et citation ---------- */
function exporter() {
  const ent = etat.portee === "quebec" ? "" : etat.id;
  const out = [["section", "tableau", "exercice", "ligne", "colonne", "valeur", "unite", "source", "portee", "code_entite", "entite"]];
  for (const r of EXPORT) out.push([...r.map((x) => (typeof x === "number" ? String(x).replace(".", ",") : x)), etat.portee, ent, nomEntite()]);
  const q = (x) => { const s = texte(x); return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  const contenu = "﻿" + out.map((l) => l.map(q).join(";")).join("\r\n") + "\r\n";
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([contenu], { type: "text/csv;charset=utf-8" }));
  a.download = `${DS.prefixe_export}_demographie_${etat.annee}_${etat.portee === "quebec" ? "quebec" : `${etat.portee}-${etat.id}`}.csv`;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
function citations() {
  const auj = new Date();
  const date = auj.toLocaleDateString("fr-CA", { day: "numeric", month: "long", year: "numeric" });
  const url = urlEtat();
  const ver = META.commit ? ` (version ${META.commit})` : "";
  const per = `${ANNEES[0]} à ${ANNEES[ANNEES.length - 1]}`;
  const titre = `${FORM_NOM}, données démographiques (page 23 et pages 4A-4B), exercices ${per}, ${nomEntite()}`;
  const apa = `Ministère de la Santé et des Services sociaux du Québec. (${ANNEES[0].slice(0, 4)}-${ANNEES[ANNEES.length - 1].slice(5)}). ` +
    `${titre} [Données]. Transformation : S. Ragot, ${DS.nom_explorateur}, msss-stats-history${ver}, licence CC BY 4.0. ${url} (consulté le ${date})`;
  const bib = `@misc{${DS.cle_citation}_demographie_${(etat.portee + "_" + (etat.id || "qc")).replace(/[^A-Za-z0-9]/g, "_")},
  author       = {{Ministère de la Santé et des Services sociaux du Québec}},
  title        = {{${titre}}},
  year         = {${ANNEES[ANNEES.length - 1].slice(5)}},
  howpublished = {Transformation : Samuel Ragot, ${DS.nom_explorateur}, msss-stats-history${ver}},
  note         = {Données transformées sous licence CC BY 4.0},
  url          = {${url}},
  urldate      = {${auj.toISOString().slice(0, 10)}}
}`;
  return { apa, bib };
}
async function copier(t, bouton) {
  try {
    await navigator.clipboard.writeText(t);
    const ancien = bouton.textContent;
    bouton.textContent = "Copié";
    setTimeout(() => (bouton.textContent = ancien), 1200);
  } catch (e) {
    prompt("Copier :", t);
  }
}

/* ---------- événements ---------- */
$("annee").addEventListener("change", (e) => { etat.annee = e.target.value; actualiser(); });
$("portee").addEventListener("change", (e) => {
  etat.portee = e.target.value;
  etat.id = etat.portee === "region" ? Object.keys(META.regions)[0] : "";
  actualiser();
});
$("region").addEventListener("change", (e) => { etat.id = e.target.value; actualiser(); });
$("etab").addEventListener("change", (e) => { etat.id = e.target.value; actualiser(); });
$("export").addEventListener("click", exporter);
$("lien").addEventListener("click", (e) => copier(urlEtat(), e.target));
$("citer").addEventListener("click", () => {
  const c = citations();
  $("cit-apa").textContent = c.apa;
  $("cit-bib").textContent = c.bib;
  $("dlg-citer").showModal();
});
document.querySelectorAll("[data-copie]").forEach((b) =>
  b.addEventListener("click", () => copier($(b.dataset.copie).textContent, b)));
window.addEventListener("popstate", () => { lireURL(); actualiser(false); });

$("version").textContent = META.commit ? `Données générées au commit ${META.commit}.` : "";
/* Titre et en-tête de la page : lus dans le registre du jeu courant */
document.title = VUE.titre || DS.nom_explorateur;
const h1 = $("titre-site");
if (h1) {
  h1.textContent = DS.nom_explorateur + " ";
  const petit = document.createElement("small");
  petit.textContent = VUE.sous_titre || "";
  h1.appendChild(petit);
}
lireURL();
toutCharger().then(() => actualiser(false))
  .catch((err) => { $("feuille").innerHTML = `<p class="charge">${esc(err.message)}</p>`; });
