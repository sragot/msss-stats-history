/* Évolution dans le temps pour le jeu courant du registre window.SITE (data/site.js).
   Deux vues, tous les paramètres dans l'URL :
     ?vue=theme&theme=logement&portee=…&id=…&col=total|toutes   lignes d'un thème × exercices
     ?vue=serie&serie=<famille:page:ligne.colonne>&portee=…&id=…  une cellule × exercices
   Une « série » relie les cellules équivalentes des familles de formulaires
   (explorer/equivalences/series.json, exporté dans data/series.js).
   Le jeu courant et ses valeurs (nom du formulaire, préfixe des exports, vues) sont lus
   dans le registre window.SITE, généré depuis explorer/datasets/. */
"use strict";

const SITE = window.SITE;
const DS = SITE.datasets[SITE.courant];   // jeu courant (déclaration explorer/datasets/<id>/dataset.json)
const NS = window[DS.prefixe_export];      // namespace des données exportées (window.AS485)
const META = NS.meta;
const SER = NS.series;
const $ = (id) => document.getElementById(id);
const PAGE = location.pathname.split("/").pop() || "index.html";
const VUE = (DS.vues || []).find((v) => v.page === PAGE) || {};
const NF = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 2 });
const ANNEES = Object.keys(META.annees).sort();
const THEMES = SER.themes.themes;
const NON_ADDITIF = /moyen|médian|median|durée|duree|taux|délai|delai|%/i;
const FORM_NOM = DS.form_nom;

let etat = { vue: "theme", theme: THEMES[0].id, serie: "", portee: "quebec", id: "", col: "total" };
const DATA = {};   // annee -> cellules
const GAB = {};    // famille -> gabarit

/* index des séries : famille -> numéro de série -> "page:ligne.colonne" */
const INV = {};
for (const [fam, cells] of Object.entries(SER.familles)) {
  INV[fam] = {};
  for (const [k, i] of Object.entries(cells)) if (!(i in INV[fam])) INV[fam][i] = k;
}
const IDX = Object.fromEntries(SER.ids.map((s, i) => [s, i]));

/* ---------- utilitaires ---------- */
const texte = (s) => (s == null ? "" : String(s));
function esc(s) {
  return texte(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}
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

/* ---------- URL ---------- */
function lireURL() {
  const p = new URLSearchParams(location.search);
  if (["theme", "serie"].includes(p.get("vue"))) etat.vue = p.get("vue");
  if (THEMES.some((t) => t.id === p.get("theme"))) etat.theme = p.get("theme");
  etat.serie = p.get("serie") || "";
  if (etat.serie && !(etat.serie in IDX)) etat.serie = "";
  if (etat.vue === "serie" && !etat.serie) etat.vue = "theme";
  if (["quebec", "region", "etab"].includes(p.get("portee"))) etat.portee = p.get("portee");
  etat.id = p.get("id") || "";
  if (["total", "toutes"].includes(p.get("col"))) etat.col = p.get("col");
}
function urlEtat() {
  const p = new URLSearchParams({ vue: etat.vue });
  if (etat.vue === "theme") { p.set("theme", etat.theme); p.set("col", etat.col); }
  else p.set("serie", etat.serie);
  p.set("portee", etat.portee);
  if (etat.portee !== "quebec") p.set("id", etat.id);
  return location.origin + location.pathname + "?" + p.toString();
}
function urlPage(annee, page) {
  const p = new URLSearchParams({ annee, portee: etat.portee });
  if (etat.portee !== "quebec") p.set("id", etat.id);
  p.set("page", page);
  return "index.html?" + p.toString();
}

/* ---------- portée d'un exercice ---------- */
/* Établissements additionnés pour l'exercice. Un CISSS/CIUSSS choisi avant 2015 prend ses
   prédécesseurs ; un ancien établissement choisi après la réforme prend son successeur. */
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

/* page du fichier de données pour une page de gabarit (alias de 2010-2011 : 6T -> 6) */
function pagesDonnees(annee, pageGab) {
  const g = GAB[META.annees[annee].famille];
  const alias = g.alias || {};
  const src = Object.keys(alias).filter((k) => alias[k] === pageGab);
  return src.length ? src : [pageGab];
}

/* infos d'une cellule de gabarit */
function uniteDe(fam, page, l, c) {
  return (((GAB[fam] || {}).unites || {})[page] || {})[`${l}.${c}`] || "";
}
function infoCellule(fam, page, l, c) {
  const u = uniteDe(fam, page, l, c);
  const p = GAB[fam] && GAB[fam].pages[page];
  if (!p) return { titre: "", bloc: "", ligne: `Ligne ${l}`, col: `Colonne ${c}`, unite: u };
  for (const b of p.blocs) {
    if (b.lignes[l]) {
      return { titre: p.titre || "", bloc: b.titre || "", ligne: b.lignes[l].libelle || `Ligne ${l}`,
        col: b.colonnes[c] || `Colonne ${c}`, unite: u };
    }
  }
  return { titre: p.titre || "", bloc: "", ligne: `Ligne ${l}`, col: `Colonne ${c}`, unite: u };
}

/* valeur d'une série pour un exercice et la portée */
function valeur(annee, sidx) {
  const fam = META.annees[annee].famille;
  const k = INV[fam] && INV[fam][sidx];
  if (!k) return { absente: true };
  const [pageGab, lc] = k.split(":");
  const [l, c] = lc.split(".");
  const { nos, rem } = entites(annee);
  const info = infoCellule(fam, pageGab, l, c);
  let v = 0, n = 0, ambigu = false, page = pageGab;
  const parEtab = []; // [{v, cs}] pour pondérer les moyennes et médianes
  for (const no of nos) {
    for (const pg of pagesDonnees(annee, pageGab)) {
      const cs = (DATA[annee][no] || {})[pg];
      if (!cs || !(lc in cs)) continue;
      page = pg;
      if (cs[lc] === null) ambigu = true;
      else { v += cs[lc]; n++; parEtab.push({ v: cs[lc], cs }); }
    }
  }
  const res = { fam, page, l: +l, c: +c, info, rem, nos };
  if (ambigu) return { ...res, ambigu: true };
  if (!n) return { ...res, v: META.annees[annee].zeros_omis && nos.length ? 0 : null };
  if (nos.length > 1 && NON_ADDITIF.test(info.ligne)) {
    const p = ((GAB[fam].poids || {})[pageGab] || {})[l];
    const e = p && combiner(parEtab, `${p[0]}.${p[1] || c}`, /médian|median/i.test(info.ligne));
    return e ? { ...res, ...e } : { ...res, nonAdditif: true };
  }
  return { ...res, v };
}

/* Moyenne ou médiane d'un territoire à partir des établissements : moyenne pondérée par le nombre de
   personnes (ou de départs) de chaque établissement ; pour une médiane, médiane pondérée des médianes
   (approximation : la vraie médiane demanderait les données individuelles). */
function combiner(parEtab, clePoids, mediane) {
  const pts = parEtab.map(({ v, cs }) => ({ v, w: cs[clePoids] })).filter((x) => typeof x.w === "number" && x.w > 0);
  // personne en attente nulle part : le formulaire inscrit 0 partout
  if (!pts.length) return parEtab.length && parEtab.every((x) => x.v === 0) ? { v: 0 } : null;
  const W = pts.reduce((s, x) => s + x.w, 0);
  if (!mediane) {
    const v = pts.reduce((s, x) => s + x.v * x.w, 0) / W;
    return { v: Math.round(v * 100) / 100, estime: "moyenne pondérée", nEtabs: pts.length };
  }
  pts.sort((a, b) => a.v - b.v);
  let cumul = 0;
  for (const x of pts) { cumul += x.w; if (cumul >= W / 2) return { v: x.v, estime: "médiane approximative", nEtabs: pts.length }; }
  return null;
}

/* ---------- rendu ---------- */
function celluleHTML(annee, r) {
  if (r.absente) return `<td class="v vide" title="Cette donnée n'existe pas dans le formulaire ${esc(annee)}">·</td>`;
  const ref = `Page ${r.page}, ligne ${r.l}, colonne ${r.c}${r.rem ? " (" + r.rem + ")" : ""}`;
  const lien = (t, cls = "") => `<td class="v ${cls}"><a href="${esc(urlPage(annee, r.page))}" title="${esc(ref)}">${t}</a></td>`;
  if (r.ambigu) return lien("?", "ambigu");
  if (r.nonAdditif) return lien("n.a.", "vide");
  if (r.estime) {
    const t = r.estime === "moyenne pondérée"
      ? `Moyenne pondérée par le nombre de personnes de ${r.nEtabs} établissement(s).`
      : `Approximation : médiane des médianes de ${r.nEtabs} établissement(s), pondérée par leur nombre de personnes.`;
    return `<td class="v estime"><a href="${esc(urlPage(annee, r.page))}" title="${esc(t + " " + ref)}">` +
      `${r.estime === "moyenne pondérée" ? "" : "≈ "}${NF.format(r.v)}</a></td>`;
  }
  if (r.v === null) return lien("–", "vide");
  return lien(NF.format(r.v));
}
function sparkline(vals, larg = 120, haut = 24) {
  const pts = vals.map((v, i) => [i, v]).filter(([, v]) => typeof v === "number");
  if (pts.length < 2) return "";
  const ys = pts.map(([, v]) => v);
  const min = Math.min(...ys), max = Math.max(...ys);
  const x = (i) => 2 + (i / (vals.length - 1)) * (larg - 4);
  const y = (v) => (max === min ? haut / 2 : haut - 2 - ((v - min) / (max - min)) * (haut - 4));
  const d = pts.map(([i, v], k) => `${k ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
  return `<svg class="spark" viewBox="0 0 ${larg} ${haut}" width="${larg}" height="${haut}" aria-hidden="true">` +
    `<path d="${d}"/></svg>`;
}
function graphique(annees, vals, unite = "") {
  const L = 720, H = 240, g = 56, d = 28, h = 26, b = 28;
  const ys = vals.filter((v) => typeof v === "number");
  if (ys.length < 2) return "";
  let min = Math.min(0, ...ys), max = Math.max(...ys);
  if (max === min) max = min + 1;
  const x = (i) => g + (i / (annees.length - 1)) * (L - g - d);
  const y = (v) => h + (1 - (v - min) / (max - min)) * (H - h - b);
  let s = `<svg class="graphique" viewBox="0 0 ${L} ${H}" role="img" aria-label="Évolution de la valeur par exercice${unite ? " (" + esc(unite) + ")" : ""}">`;
  if (unite) s += `<text class="axe" x="${g}" y="12" text-anchor="start">${esc(unite)}</text>`;
  for (const t of [min, (min + max) / 2, max]) {
    s += `<line class="grille" x1="${g}" x2="${L - d}" y1="${y(t)}" y2="${y(t)}"/>` +
      `<text class="axe" x="${g - 6}" y="${y(t) + 4}" text-anchor="end">${NF.format(Math.round(t))}</text>`;
  }
  annees.forEach((a, i) => {
    if (i % 2 === 0 || i === annees.length - 1)
      s += `<text class="axe" x="${x(i)}" y="${H - 8}" text-anchor="middle">${a.slice(2, 4)}-${a.slice(7)}</text>`;
  });
  // segments continus seulement entre exercices consécutifs qui ont une valeur
  let chemin = "";
  vals.forEach((v, i) => {
    if (typeof v !== "number") return;
    chemin += `${i > 0 && typeof vals[i - 1] === "number" ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`;
  });
  s += `<path class="ligne" d="${chemin}"/>`;
  vals.forEach((v, i) => {
    if (typeof v === "number")
      s += `<circle class="point" cx="${x(i)}" cy="${y(v)}" r="3.5"><title>${annees[i]} : ${NF.format(v)}${unite ? " " + esc(unite) : ""}</title></circle>`;
  });
  return s + `</svg>`;
}

function colonnesChoisies(bloc) {
  const cols = Object.keys(bloc.colonnes).map(Number).sort((a, b) => a - b);
  if (etat.col === "toutes") return cols;
  const tot = cols.filter((c) => /^total/i.test(bloc.colonnes[c] || ""));
  return tot.length ? [tot[0]] : cols.slice(-1);
}

/* lignes d'un thème : [{titrePage, page, fam, bloc, ligne, col, sidx, libelle}] */
function lignesTheme(theme) {
  const out = [];
  for (const { famille, page } of theme.pages) {
    const p = GAB[famille].pages[page];
    if (!p) continue;
    for (const b of p.blocs) {
      for (const l of Object.keys(b.lignes).map(Number).sort((x, y) => x - y)) {
        for (const c of colonnesChoisies(b)) {
          const sidx = SER.familles[famille][`${page}:${l}.${c}`];
          if (sidx === undefined) continue;
          out.push({ titrePage: p.titre, page, fam: famille, bloc: b.titre || "", ligne: l, col: c, sidx,
            libelle: b.lignes[l].libelle || `Ligne ${l}`, entete: b.colonnes[c] || "",
            unite: uniteDe(famille, page, l, c) });
        }
      }
    }
  }
  return out;
}

function rendreTheme() {
  const theme = THEMES.find((t) => t.id === etat.theme);
  const lignes = lignesTheme(theme);
  const refAnnee = (fam) => META.familles[fam].annees.slice(-1)[0];
  let h = `<div class="entete"><div><span class="etiq">Territoire :</span> <strong>${esc(nomEntite())}</strong></div>
    <div class="code">${esc(DS.titre)} · Thème</div>
    <div><span class="etiq">Exercices :</span> ${ANNEES[0]} à ${ANNEES[ANNEES.length - 1]}</div>
    <div class="code etiq">${etat.col === "toutes" ? "Toutes les colonnes" : "Colonne Total"}</div></div>`;
  h += `<h2 class="titre-page">${esc(theme.titre)}</h2>`;
  let pageCourante = null, blocCourant = null;
  const fermer = () => (pageCourante !== null ? `</tbody></table></section>` : "");
  for (const r of lignes) {
    if (r.page !== pageCourante) {
      h += fermer();
      pageCourante = r.page; blocCourant = null;
      h += `<section class="bloc"><h3>Page ${esc(r.page)} – ${esc(r.titrePage)} ` +
        `<a class="brut" href="${esc(urlPage(refAnnee(r.fam), r.page))}">page brute ${esc(refAnnee(r.fam))}</a></h3>` +
        `<table class="form temps"><thead><tr><th>Description</th><th class="no">L.</th><th class="unite">Unité</th>` +
        (etat.col === "toutes" ? `<th>Colonne</th>` : "") +
        ANNEES.map((a) => `<th>${a.slice(2, 4)}-${a.slice(7)}</th>`).join("") + `<th>Tendance</th></tr></thead><tbody>`;
    }
    if (r.bloc !== blocCourant) {
      blocCourant = r.bloc;
      if (r.bloc) h += `<tr class="groupe"><td colspan="${ANNEES.length + 4 + (etat.col === "toutes")}">${esc(r.bloc)}</td></tr>`;
    }
    const vals = ANNEES.map((a) => valeur(a, r.sidx));
    const serie = SER.ids[r.sidx];
    h += `<tr><td class="lib"><a href="?${esc(new URLSearchParams({ vue: "serie", serie, portee: etat.portee, ...(etat.portee !== "quebec" ? { id: etat.id } : {}) }))}" title="Voir l'évolution de cette cellule">${esc(r.libelle)}</a></td>` +
      `<td class="no">${String(r.ligne).padStart(2, "0")}</td><td class="unite">${esc(r.unite)}</td>` +
      (etat.col === "toutes" ? `<td class="lib-col">${esc(r.entete)}</td>` : "") +
      vals.map((v, i) => celluleHTML(ANNEES[i], v)).join("") +
      `<td class="spark-td">${sparkline(vals.map((v) => (v.absente || v.ambigu || v.nonAdditif ? null : v.v)))}</td></tr>`;
  }
  h += fermer();
  h += notes();
  $("feuille").innerHTML = h;
  document.title = `${DS.titre} · ${theme.titre} – ${nomEntite()}`;
  if ($("ariane-detail")) $("ariane-detail").textContent = `Thème : ${theme.titre} · ${nomEntite()}`;
}

function rendreSerie() {
  const sidx = IDX[etat.serie];
  const [fam0, page0, lc0] = etat.serie.split(":");
  const [l0, c0] = lc0.split(".");
  const vals = ANNEES.map((a) => valeur(a, sidx));
  // libellés de la forme la plus récente (gabarits plus propres)
  const recent = vals.slice().reverse().find((v) => !v.absente);
  const i0 = recent ? recent.info : infoCellule(fam0, page0, l0, c0);
  const nums = vals.map((v) => (v.absente || v.ambigu || v.nonAdditif ? null : v.v));
  let h = `<div class="entete"><div><span class="etiq">Territoire :</span> <strong>${esc(nomEntite())}</strong></div>
    <div class="code">${esc(DS.titre)} · Évolution d'une cellule</div>
    <div><span class="etiq">Première forme :</span> famille ${esc(fam0)}, page ${esc(page0)}, ligne ${esc(l0)}, colonne ${esc(c0)}</div>
    <div class="code etiq">Série ${esc(etat.serie)}</div></div>`;
  h += `<h2 class="titre-page">${esc(i0.ligne)} · ${esc(i0.col)}</h2>`;
  h += `<p class="sous-titre">${esc(i0.titre)}${i0.bloc ? " — " + esc(i0.bloc) : ""}</p>`;
  if (i0.unite) h += `<p class="sous-titre"><span class="etiq">Unité :</span> <strong>${esc(i0.unite)}</strong></p>`;
  h += graphique(ANNEES, nums, i0.unite);
  h += `<section class="bloc"><table class="form"><thead><tr><th>Exercice</th><th>Famille</th><th>Page</th>` +
    `<th class="no">Ligne</th><th class="no">Col.</th><th>Libellé dans le formulaire de l'exercice</th><th>Valeur</th></tr></thead><tbody>`;
  vals.forEach((r, i) => {
    const a = ANNEES[i];
    if (r.absente) {
      h += `<tr><td>${a}</td><td>${esc(META.annees[a].famille)}</td><td colspan="4" class="vide">Pas d'équivalent dans le formulaire de cet exercice</td><td class="v vide">·</td></tr>`;
      return;
    }
    h += `<tr><td>${a}</td><td>${esc(r.fam)}</td><td><a href="${esc(urlPage(a, r.page))}">${esc(r.page)}</a></td>` +
      `<td class="no">${r.l}</td><td class="no">${r.c}</td><td>${esc(r.info.ligne)} · ${esc(r.info.col)}` +
      `${r.rem ? `<br><small class="etiq">${esc(r.rem)}</small>` : ""}</td>${celluleHTML(a, r)}</tr>`;
  });
  h += `</tbody></table></section>`;
  const themes = THEMES.filter((t) => lignesTheme(t).some((r) => r.sidx === sidx));
  if (themes.length)
    h += `<p class="aide">Thème : ${themes.map((t) => `<a href="?${esc(new URLSearchParams({ vue: "theme", theme: t.id, col: "toutes", portee: etat.portee, ...(etat.portee !== "quebec" ? { id: etat.id } : {}) }))}">${esc(t.titre)}</a>`).join(", ")}</p>`;
  h += notes();
  $("feuille").innerHTML = h;
  document.title = `${DS.titre} · ${i0.ligne} – ${nomEntite()}`;
  if ($("ariane-detail")) $("ariane-detail").textContent = `${i0.ligne} · ${i0.col} · ${nomEntite()}`;
}

function notes() {
  const n = [
    "Chaque valeur renvoie à la page brute du formulaire de l'exercice. « · » : la donnée n'existe pas dans le " +
    "formulaire de cet exercice ou n'a pas d'équivalent sûr. « – » : aucune valeur publiée. « ? » : valeur ambiguë " +
    "dans le CSV publié.",
    "Les équivalences entre familles de formulaires (2010-2011, 2011-2013, 2013-2015, 2015-2023, 2023-2025) sont " +
    "établies d'après les libellés des pages, des lignes et des colonnes (<code>explorer/equivalences/</code>). " +
    "À la refonte de 2013-2014, les groupes d'âge et la structure des pages changent : peu de cellules ont un " +
    "équivalent avant 2013-2014.",
  ];
  n.push("Unités : délais d'attente et durée de séjour en jours, HPS en heures de prestation de services, taux en " +
    "pourcentage et présence en demi-journée, selon les notes explicatives du MSSS. Les autres unités (usagers, places, " +
    "dossiers, demandes) sont déduites des libellés du formulaire.");
  const omis = ANNEES.filter((a) => META.annees[a].zeros_omis);
  if (omis.length) n.push(`Le fichier ${omis.join(", ")} omet les zéros : une cellule absente y vaut 0.`);
  if (etat.portee !== "etab")
    n.push("Valeurs régionales et québécoises : sommes des établissements. Délais et durées moyens : moyenne des " +
      "établissements pondérée par leur nombre de personnes (ou de départs). Délais médians (« ≈ ») : médiane " +
      "pondérée des médianes des établissements, une approximation, car la vraie médiane demanderait les données " +
      "individuelles. Les taux et les valeurs sans nombre de référence ne se combinent pas (« n.a. »).");
  else
    n.push("Avant la réforme de 2015, un CISSS/CIUSSS est représenté par ses prédécesseurs (additionnés) ; après, " +
      "un ancien établissement est représenté par son successeur. Le détail est dans l'infobulle de chaque valeur.");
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
  remplirSelect($("theme"), THEMES.map((t) => ({ label: t.titre, value: t.id })), etat.theme);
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
  remplirSelect($("col"), [{ label: "Total", value: "total" }, { label: "Toutes les colonnes", value: "toutes" }], etat.col);
  $("lab-region").hidden = etat.portee !== "region";
  $("lab-etab").hidden = etat.portee !== "etab";
  $("lab-col").hidden = etat.vue !== "theme";
  $("lab-theme").hidden = false;
  const p = new URLSearchParams({ portee: etat.portee });
  if (etat.portee !== "quebec") p.set("id", etat.id);
  $("vers-pages").href = "index.html?" + p.toString();
}

function actualiser(pousser = true) {
  if (etat.portee === "region" && !META.regions[etat.id]) etat.id = Object.keys(META.regions)[0];
  if (etat.portee === "etab" && !META.etablissements[etat.id])
    etat.id = Object.keys(META.etablissements).find((no) => META.etablissements[no].type === "CISSS/CIUSSS");
  remplirSelecteurs();
  if (etat.vue === "serie") rendreSerie(); else rendreTheme();
  const url = urlEtat();
  if (pousser && url !== location.href) history.pushState(null, "", url);
  else history.replaceState(null, "", url);
}

/* ---------- export et citation ---------- */
function exporter() {
  const out = [["vue", "theme_ou_serie", "portee", "code_entite", "entite", "serie", "libelle_ligne", "entete_colonne",
    "exercice", "famille", "page", "ligne", "colonne", "valeur", "unite", "remarque"]];
  const rangs = etat.vue === "serie"
    ? [{ sidx: IDX[etat.serie] }]
    : lignesTheme(THEMES.find((t) => t.id === etat.theme));
  for (const r of rangs) {
    for (const a of ANNEES) {
      const v = valeur(a, r.sidx);
      if (v.absente) continue;
      const rem = v.ambigu ? "ambigu" : v.nonAdditif ? "non additif" : v.v === null ? "aucune valeur" :
        v.estime ? `${v.estime} de ${v.nEtabs} établissement(s)` : "";
      out.push([etat.vue, etat.vue === "serie" ? etat.serie : etat.theme, etat.portee, etat.portee === "quebec" ? "" : etat.id,
        nomEntite(), SER.ids[r.sidx], v.info.ligne, v.info.col, a, v.fam, v.page, v.l, v.c,
        typeof v.v === "number" && !v.nonAdditif ? String(v.v).replace(".", ",") : "", v.info.unite, [rem, v.rem].filter(Boolean).join(" ; ")]);
    }
  }
  const q = (x) => { const s = texte(x); return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  const contenu = "﻿" + out.map((l) => l.map(q).join(";")).join("\r\n") + "\r\n";
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([contenu], { type: "text/csv;charset=utf-8" }));
  const ent = etat.portee === "quebec" ? "quebec" : `${etat.portee}-${etat.id}`;
  a.download = `${DS.prefixe_export}_evolution_${etat.vue === "serie" ? etat.serie.replace(/[:.]/g, "_") : etat.theme}_${ent}.csv`;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
function citations() {
  const auj = new Date();
  const date = auj.toLocaleDateString("fr-CA", { day: "numeric", month: "long", year: "numeric" });
  const url = urlEtat();
  const ver = META.commit ? ` (version ${META.commit})` : "";
  const quoi = etat.vue === "serie" ? `série ${etat.serie}` : `thème « ${THEMES.find((t) => t.id === etat.theme).titre} »`;
  const per = `${ANNEES[0]} à ${ANNEES[ANNEES.length - 1]}`;
  const titre = `${FORM_NOM}, exercices ${per}, ${quoi}, ${nomEntite()}`;
  const apa = `Ministère de la Santé et des Services sociaux du Québec. (${ANNEES[0].slice(0, 4)}-${ANNEES[ANNEES.length - 1].slice(5)}). ` +
    `${titre} [Données]. Transformation : S. Ragot, ${DS.nom_explorateur}, msss-stats-history${ver}, licence CC BY 4.0. ${url} (consulté le ${date})`;
  const bib = `@misc{${DS.cle_citation}_evolution_${(etat.vue === "serie" ? etat.serie : etat.theme).replace(/[^A-Za-z0-9]/g, "_")},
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
$("theme").addEventListener("change", (e) => { etat.vue = "theme"; etat.theme = e.target.value; actualiser(); });
$("portee").addEventListener("change", (e) => {
  etat.portee = e.target.value;
  etat.id = etat.portee === "region" ? Object.keys(META.regions)[0] : "";
  actualiser();
});
$("region").addEventListener("change", (e) => { etat.id = e.target.value; actualiser(); });
$("etab").addEventListener("change", (e) => { etat.id = e.target.value; actualiser(); });
$("col").addEventListener("change", (e) => { etat.col = e.target.value; actualiser(); });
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
$("feuille").addEventListener("click", (e) => {
  const a = e.target.closest("a");
  if (a && a.getAttribute("href").startsWith("?")) {
    e.preventDefault();
    history.pushState(null, "", a.getAttribute("href"));
    lireURL();
    actualiser(false);
  }
});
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
