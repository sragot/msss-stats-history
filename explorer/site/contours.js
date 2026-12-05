/* Page « tableau » des Contours financiers (contours.html) : vues D (dépenses par programme ×
   région) et B (services à domicile par programme × région), à partir des observations exportées
   par explorer/build_contours_site.py dans data/contours.js (window.CONTOURS, fonctionne en file://).

   Tout l'état est dans l'URL : ?vue=D|B&mode=exercice|evolution&annee=2016-2017&territoire=quebec|01…18
   [&de=2013-2014&a=2024-2025 : taux de variation entre deux exercices, mode évolution]
   (history.pushState / popstate, « Copier le lien »). Unités : « $ » (dollars courants) dans les
   en-têtes de colonnes, l'export CSV et « Citer ». Le Québec affiché est le total du fichier
   (est_total_fichier), jamais une somme de régions calculée côté page. */
"use strict";

const C = window.CONTOURS;
const META = C.meta;          // métadonnées du jeu (dataset.json + commit git)
const OBS = C.obs;            // clé "exercice|vue|programme|mesure|rss" -> valeur, ou liste de valeurs (doublon)
const TOT = C.tot || {};      // clés dont est_total_fichier = « oui » (total Québec du fichier, rss vide)

const $ = (id) => document.getElementById(id);

const NF0 = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 0 });   // montants à l'écran, sans décimales
const NF2 = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 2 });   // infobulle des doublons
const NFS = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 0, signDisplay: "exceptZero" }); // écarts en $
const NFP2 = new Intl.NumberFormat("fr-CA", { minimumFractionDigits: 2, maximumFractionDigits: 2, signDisplay: "exceptZero" }); // TCAM
const NFP = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 1, signDisplay: "exceptZero" }); // écarts en %

const EXERCICES = META.exercices;                 // triés : 2013-2014 … 2024-2025
const TERRITOIRES = META.territoires;             // [{rss:"", nom:"Québec"}, {rss:"01",…}, …]
const UNITE = META.unite || "$";

// Ordre canonique des mesures de la forme « blocs-lignes » de la vue B (libellés exacts du fichier)
const MESURES_BLOCS = ["SOUS TOTAL SERVICES", "ACTIVITÉS DE SOUTIEN", "TOTAL SERVICES ET SOUTIEN",
  "Organismes communautaires", "GRAND TOTAL"];

/* Index des observations : INFO["exercice|vue"] = { matrice, programmes[], mesures[] }
   (ordre de première apparition dans le CSV) et DATA imbriqué pour les lectures. */
const INFO = {};
const DATA = {};
for (const cle of Object.keys(OBS)) {
  const parties = cle.split("|"); // aucun libellé ne contient « | » (vérifié à l'export)
  const [ex, vue, prog, mesure, rss] = parties;
  const k = ex + "|" + vue;
  const info = (INFO[k] = INFO[k] || { matrice: false, programmes: [], mesures: [] });
  if (!info.programmes.includes(prog)) info.programmes.push(prog);
  if (!info.mesures.includes(mesure)) info.mesures.push(mesure);
  if (mesure === "depense") info.matrice = true; // forme « matrice » (vue D, et vue B à partir de 2016-2017)
  const d = (((DATA[ex] = DATA[ex] || {})[vue] = DATA[ex][vue] || {})[prog] = DATA[ex][vue][prog] || {});
  ((d[mesure] = d[mesure] || {}))[rss] = OBS[cle];
}
// ordre canonique des mesures en blocs-lignes
for (const k of Object.keys(INFO)) {
  const m = INFO[k].mesures;
  m.sort((a, b) => {
    const ia = MESURES_BLOCS.indexOf(a), ib = MESURES_BLOCS.indexOf(b);
    return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
  });
}

/* ---------- état et URL ---------- */

let etat = { vue: "D", mode: "exercice", annee: EXERCICES[EXERCICES.length - 1], territoire: "quebec", mesure: "GRAND TOTAL",
  de: "", a: "" }; // de/a : bornes du taux de variation entre deux exercices (mode évolution ; de = "" → désactivé)

function lireURL() {
  const p = new URLSearchParams(location.search);
  if (["D", "B"].includes(p.get("vue"))) etat.vue = p.get("vue");
  if (["exercice", "evolution"].includes(p.get("mode"))) etat.mode = p.get("mode");
  if (EXERCICES.includes(p.get("annee"))) etat.annee = p.get("annee");
  const t = p.get("territoire");
  if (t === "quebec" || TERRITOIRES.some((x) => x.rss === t)) etat.territoire = t;
  if (p.get("mesure")) etat.mesure = p.get("mesure");
  etat.de = EXERCICES.includes(p.get("de")) ? p.get("de") : "";
  etat.a = EXERCICES.includes(p.get("a")) ? p.get("a") : "";
  normaliserPeriode();
}

/* Période du taux de variation : « à » vaut le dernier exercice si absent ; bornes remises dans l'ordre. */
function normaliserPeriode() {
  if (!etat.de) { etat.a = ""; return; }
  if (!etat.a) etat.a = EXERCICES[EXERCICES.length - 1];
  if (EXERCICES.indexOf(etat.de) > EXERCICES.indexOf(etat.a)) [etat.de, etat.a] = [etat.a, etat.de];
}
function periodeActive() {
  return etat.mode === "evolution" && etat.de && etat.a && etat.de !== etat.a;
}

function mesureAffichee() {
  // sélecteur de mesure : vue B, mode exercice, forme blocs-lignes (2013-2014 à 2015-2016)
  return etat.mode === "exercice" && etat.vue === "B" && !INFO[etat.annee + "|B"].matrice;
}

function urlEtat() {
  const p = new URLSearchParams({ vue: etat.vue, mode: etat.mode, annee: etat.annee, territoire: etat.territoire });
  if (mesureAffichee()) p.set("mesure", etat.mesure);
  if (etat.mode === "evolution" && etat.de) { p.set("de", etat.de); p.set("a", etat.a); }
  return location.origin + location.pathname + "?" + p.toString();
}

/* ---------- utilitaires ---------- */

const texte = (s) => (s == null ? "" : String(s));
function esc(s) {
  return texte(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}
function cle(ex, vue, prog, mesure, rss) {
  return ex + "|" + vue + "|" + prog + "|" + mesure + "|" + rss;
}
function val(ex, vue, prog, mesure, rss) {
  const d = ((((DATA[ex] || {})[vue] || {})[prog] || {})[mesure] || {});
  return Object.prototype.hasOwnProperty.call(d, rss) ? d[rss] : undefined; // nombre, liste (doublon) ou undefined
}
function rssDe(territoire) {
  return territoire === "quebec" ? "" : territoire;
}
function nomTerritoire(t) {
  if (t === "quebec") return "Québec (total du fichier)";
  const x = TERRITOIRES.find((y) => y.rss === t);
  return t + " – " + (x ? x.nom : "");
}

/* Cellule d'un tableau : valeur fr-CA sans décimales ; « — » si absente ; « ⚠ » avec infobulle
   listant les valeurs si la cellule est en doublon (jamais additionnée). */
function cellule(v, extra) {
  const cls = "v" + (extra ? " " + extra : "");
  if (v === undefined) return `<td class="${cls} vide">—</td>`;
  if (Array.isArray(v)) {
    const liste = v.map((x) => NF2.format(x)).join(" $ ; ") + " $";
    return `<td class="${cls} doublon" title="Cellule en doublon dans le fichier source : ${esc(liste)} — valeurs non additionnées.">⚠</td>`;
  }
  return `<td class="${cls}">${NF0.format(v)}</td>`;
}

/* ---------- sélecteurs ---------- */

function remplirSelect(sel, options, valeur) {
  sel.innerHTML = "";
  for (const o of options) sel.appendChild(new Option(o.label, o.value));
  sel.value = valeur;
}

function remplirSelecteurs() {
  $("vue").value = etat.vue;
  $("mode").value = etat.mode;
  remplirSelect($("annee"), EXERCICES.slice().reverse().map((a) => ({ label: a, value: a })), etat.annee);
  remplirSelect($("territoire"),
    [{ label: "Québec (total du fichier)", value: "quebec" }]
      .concat(TERRITOIRES.filter((x) => x.rss).map((x) => ({ label: x.rss + " – " + x.nom, value: x.rss }))),
    etat.territoire);
  const afficheMesure = mesureAffichee();
  const mesures = afficheMesure ? INFO[etat.annee + "|B"].mesures : [];
  if (afficheMesure && !mesures.includes(etat.mesure)) etat.mesure = "GRAND TOTAL";
  remplirSelect($("mesure"), mesures.map((m) => ({ label: m, value: m })), etat.mesure);
  $("lab-annee").hidden = etat.mode !== "exercice";
  $("lab-territoire").hidden = etat.mode !== "evolution";
  $("lab-mesure").hidden = !afficheMesure;
  remplirSelect($("de"), [{ label: "aucun (désactivé)", value: "" }]
    .concat(EXERCICES.map((a) => ({ label: a, value: a }))), etat.de);
  remplirSelect($("a"), EXERCICES.map((a) => ({ label: a, value: a })), etat.a || EXERCICES[EXERCICES.length - 1]);
  $("a").disabled = !etat.de;
  $("lab-periode").hidden = etat.mode !== "evolution";
}

/* ---------- mode « exercice » : régions × programmes pour un exercice ---------- */

function rendreExercice() {
  const ex = etat.annee, vue = etat.vue;
  const info = INFO[ex + "|" + vue];
  const blocs = vue === "B" && !info.matrice;
  const mesure = blocs ? etat.mesure : "depense";
  const programmes = blocs ? info.programmes : info.programmes.filter((p) => p !== "");

  let h = `<div class="entete">
    <div><span class="etiq">Vue :</span> <strong>${esc(META.vues[vue].titre)}</strong></div>
    <div class="code">${esc(META.titre)}</div>
    <div><span class="etiq">Exercice financier :</span> ${esc(ex)}${blocs ? ` <span class="etiq">· mesure :</span> ${esc(mesure)}` : ""}</div>
    <div class="code etiq">${blocs ? "Forme blocs-lignes du fichier" : "Forme matrice du fichier"}</div>
  </div>`;
  h += `<h2 class="titre-page">${esc(META.vues[vue].titre)}${blocs ? ` — mesure « ${esc(mesure)} »` : ""}</h2>`;
  h += `<section class="bloc"><table class="form"><thead><tr><th>Région</th>`;
  for (const p of programmes) h += `<th>${esc(p)}<br><span class="u">${esc(UNITE)}</span></th>`;
  if (!blocs) h += `<th class="total">GRAND TOTAL<br><span class="u">${esc(UNITE)}</span></th>`;
  h += `</tr></thead><tbody>`;
  for (const t of TERRITOIRES) {
    const rss = t.rss, estQ = rss === "";
    h += `<tr${estQ ? ' class="total"' : ""}><td class="lib">${estQ ? esc("Québec (total du fichier)") : esc(rss + " – " + t.nom)}</td>`;
    for (const p of programmes) h += cellule(val(ex, vue, p, mesure, rss));
    if (!blocs) h += cellule(val(ex, vue, "", "GRAND TOTAL", rss), "total");
    h += `</tr>`;
  }
  h += `</tbody></table></section>`;
  return h;
}

/* ---------- mode « évolution » : programmes × exercices pour un territoire ---------- */

// lignes de la table d'évolution : union des programmes de la vue, puis la ligne GRAND TOTAL
function lignesEvolution(vue) {
  const progs = [];
  let total = false;
  for (const ex of EXERCICES) {
    for (const p of INFO[ex + "|" + vue].programmes) {
      if (p === "") { total = true; continue; }
      if (!progs.includes(p)) progs.push(p);
    }
  }
  if (total) progs.push("");
  return progs;
}

// mesure à lire pour un programme à un exercice : GRAND TOTAL en blocs-lignes (vue B avant
// 2016-2017, pour comparer avec la colonne GRAND TOTAL de la matrice), « depense » sinon
function mesureEvolution(ex, vue, prog) {
  if (!INFO[ex + "|" + vue].matrice) return "GRAND TOTAL";
  return prog === "" ? "GRAND TOTAL" : "depense";
}

/* Taux de variation entre deux exercices (de → a) pour une série : écart en $, variation en %
   et taux de croissance annuel moyen (TCAM, en % par an, sur le nombre d'exercices écoulés).
   Rien n'est calculé si une borne est absente, en doublon ou nulle (TCAM : bornes positives). */
function variationPeriode(vue, prog, rss) {
  const lire = (ex) => val(ex, vue, prog, mesureEvolution(ex, vue, prog), rss);
  const v1 = lire(etat.de), v2 = lire(etat.a);
  const n = EXERCICES.indexOf(etat.a) - EXERCICES.indexOf(etat.de);
  const r = { v1, v2, n, ecart: undefined, pct: undefined, tcam: undefined, motif: "" };
  if (Array.isArray(v1) || Array.isArray(v2)) { r.motif = "borne en doublon dans le fichier source"; return r; }
  if (v1 === undefined || v2 === undefined) { r.motif = "valeur absente à une borne"; return r; }
  r.ecart = v2 - v1;
  if (v1 !== 0) r.pct = (v2 - v1) / v1 * 100;
  else r.motif = "valeur nulle au départ";
  if (v1 > 0 && v2 > 0 && n > 0) r.tcam = (Math.pow(v2 / v1, 1 / n) - 1) * 100;
  return r;
}

// ruptures déclarées traversées par la période de → a
function rupturesTraversees() {
  if (!periodeActive()) return [];
  const i1 = EXERCICES.indexOf(etat.de), i2 = EXERCICES.indexOf(etat.a);
  return (META.ruptures || []).filter((r) => {
    const j = EXERCICES.indexOf(r.entre[1]);
    return j > i1 && j <= i2;
  });
}

function rendreEvolution() {
  const vue = etat.vue, rss = rssDe(etat.territoire);
  const lignes = lignesEvolution(vue);

  // ruptures déclarées dans dataset.json (affichées telles quelles, jamais réécrites en dur)
  const ruptures = (META.ruptures || []).filter((r) => r.mode === "reliee_avec_avertissement" &&
    EXERCICES.includes(r.entre[1]));
  const colsRupture = new Set(ruptures.map((r) => EXERCICES.indexOf(r.entre[1])));

  let h = `<div class="entete">
    <div><span class="etiq">Vue :</span> <strong>${esc(META.vues[vue].titre)}</strong></div>
    <div class="code">${esc(META.titre)}</div>
    <div><span class="etiq">Territoire :</span> <strong>${esc(nomTerritoire(etat.territoire))}</strong></div>
    <div class="code etiq">Exercices 2013-2014 à 2024-2025</div>
  </div>`;
  h += `<h2 class="titre-page">Évolution — ${esc(nomTerritoire(etat.territoire))}</h2>`;
  h += `<section class="bloc"><table class="form temps"><thead><tr><th>Programme</th>`;
  EXERCICES.forEach((ex, i) => {
    const r = colsRupture.has(i) ? ' class="rupt"' : "";
    const ru = ruptures.find((x) => EXERCICES.indexOf(x.entre[1]) === i);
    h += `<th${r}${ru ? ` title="${esc(ru.avertissement)}"` : ""}>${esc(ex)}<br><span class="u">${esc(UNITE)}</span></th>`;
  });
  h += `</tr></thead><tbody>`;
  for (const prog of lignes) {
    const estTotal = prog === "";
    h += `<tr${estTotal ? ' class="total"' : ""}><td class="lib">${esc(estTotal ? "GRAND TOTAL" : prog)}</td>`;
    let precedente;
    EXERCICES.forEach((ex, i) => {
      const mesure = mesureEvolution(ex, vue, prog);
      const v = val(ex, vue, prog, mesure, rss);
      const r = colsRupture.has(i) ? " rupt" : "";
      if (Array.isArray(v)) {
        // doublon : « ⚠ » + infobulle, écart non calculé, valeur précédente inchangée
        const liste = v.map((x) => NF2.format(x)).join(" $ ; ") + " $";
        h += `<td class="v${r} doublon" title="Cellule en doublon dans le fichier source : ${esc(liste)} — valeurs non additionnées.">⚠<span class="var">—</span></td>`;
      } else if (v === undefined) {
        h += `<td class="v${r} vide">—<span class="var">—</span></td>`;
      } else {
        let varHtml = '<span class="var">—</span>';
        if (typeof precedente === "number" && precedente !== 0)
          varHtml = `<span class="var">${NFP.format((v - precedente) / precedente * 100)} %</span>`;
        h += `<td class="v${r}">${NF0.format(v)}${varHtml}</td>`;
        precedente = v;
      }
    });
    h += `</tr>`;
  }
  h += `</tbody></table></section>`;
  if (periodeActive()) h += tableauPeriode(vue, rss, lignes);
  return h;
}

/* Tableau des taux de variation entre les deux exercices choisis (sous le tableau d'évolution). */
function tableauPeriode(vue, rss, lignes) {
  const n = EXERCICES.indexOf(etat.a) - EXERCICES.indexOf(etat.de);
  const tr = rupturesTraversees();
  let h = `<h2 class="titre-page">Taux de variation ${esc(etat.de)} → ${esc(etat.a)} — ${esc(nomTerritoire(etat.territoire))}</h2>`;
  if (tr.length)
    h += `<p class="avis-periode">⚠ Cette période traverse la rupture ${esc(tr.map((x) => x.entre.join(" → ")).join(", "))} ` +
      `(séries reliées avec avertissement, voir le bandeau ci-dessus) : taux à interpréter avec prudence.</p>`;
  h += `<section class="bloc"><table class="form periode"><thead><tr><th>Programme</th>
    <th>${esc(etat.de)}<br><span class="u">${esc(UNITE)}</span></th>
    <th>${esc(etat.a)}<br><span class="u">${esc(UNITE)}</span></th>
    <th>Écart<br><span class="u">${esc(UNITE)}</span></th>
    <th>Variation<br><span class="u">%</span></th>
    <th>Taux annuel moyen<br><span class="u">% par an, sur ${n} exercice${n > 1 ? "s" : ""}</span></th></tr></thead><tbody>`;
  const cel = (v, f, suff, motif) => v === undefined || Array.isArray(v)
    ? `<td class="v vide"${motif ? ` title="${esc("Non calculé : " + motif + ".")}"` : ""}>${Array.isArray(v) ? "⚠" : "—"}</td>`
    : `<td class="v">${f.format(v)}${suff}</td>`;
  for (const prog of lignes) {
    const x = variationPeriode(vue, prog, rss);
    const estTotal = prog === "";
    h += `<tr${estTotal ? ' class="total"' : ""}><td class="lib">${esc(estTotal ? "GRAND TOTAL" : prog)}</td>`;
    h += Array.isArray(x.v1) ? cellule(x.v1) : cel(x.v1, NF0, "", "");
    h += Array.isArray(x.v2) ? cellule(x.v2) : cel(x.v2, NF0, "", "");
    h += cel(x.ecart, NFS, "", x.motif) + cel(x.pct, NFP, " %", x.motif) + cel(x.tcam, NFP2, " %", x.motif);
    h += `</tr>`;
  }
  h += `</tbody></table></section>`;
  return h;
}

/* ---------- notes communes ---------- */

function notes(aDesDoublons) {
  const n = [];
  n.push(`Montants en dollars courants (${UNITE}), tels que publiés dans les fichiers.`);
  n.push("Le Québec affiché est le total du fichier (colonne GRAND TOTAL du fichier source) : aucune somme de régions " +
    "n'est calculée dans cette page. Écarts connus entre le total du fichier et la somme des régions " +
    "(rapport de contrôle §2) : 2021-2022 (vue B, Santé physique) et 2024-2025 (vues B et D, plusieurs programmes).");
  if (periodeActive()) {
    n.push(`Taux de variation ${etat.de} → ${etat.a} : écart = valeur ${etat.a} − valeur ${etat.de} (${UNITE}) ; ` +
      `variation = écart ÷ valeur ${etat.de} × 100 (%) ; taux annuel moyen = (valeur ${etat.a} ÷ valeur ${etat.de})^(1/n) − 1, ` +
      `n = ${EXERCICES.indexOf(etat.a) - EXERCICES.indexOf(etat.de)} exercices (% par an, dollars courants, inflation non retirée). ` +
      "« — » : borne absente, en doublon ou nulle.");
    const tr = rupturesTraversees();
    if (tr.length)
      n.push(`⚠ La période traverse la rupture ${tr.map((x) => x.entre.join(" → ")).join(", ")} (séries reliées avec avertissement) : ` +
        "les taux comparent des valeurs tirées de feuilles de forme différente et sont à interpréter avec prudence.");
    if (etat.vue === "B" && !INFO[etat.de + "|B"].matrice)
      n.push(`Vue B avant 2016-2017 : les feuilles n'ont pas de ligne GRAND TOTAL lue par cette page, ` +
        "le taux du GRAND TOTAL n'est donc calculable qu'à partir de 2016-2017.");
  }
  if (aDesDoublons)
    n.push("« ⚠ » : cellule présente en double dans le fichier source (mêmes exercice, vue, programme, mesure et région, " +
      "plusieurs cellules source — ex. RSS 09 en 2024-2025) : les valeurs sont listées dans l'infobulle et ne sont pas additionnées.");
  if (etat.mode === "evolution")
    n.push("Variation en % : (montant de l'exercice − montant de l'exercice précédent affiché) ÷ montant de l'exercice " +
      "précédent × 100, arrondie à 0,1 point, en dollars courants (non corrigés de l'inflation). Aucune variation n'est " +
      "calculée pour le premier exercice (« — »). Si une cellule intermédiaire est vide ou en doublon (⚠), la variation de " +
      "l'exercice suivant se calcule par rapport à la dernière valeur disponible et peut donc couvrir plus d'un an ; si le " +
      "montant précédent vaut 0, elle n'est pas calculée. La variation entre 2015-2016 et 2016-2017 est calculée comme les " +
      "autres ; elle est signalée par l'avertissement de rupture.");
  n.push(`Source : fichiers des Contours financiers publiés par le MSSS (dossier ${META.dossier_source} du dépôt). ` +
    `Transformation : Samuel Ragot, CC BY 4.0. Jeu « ${META.id} », exercices ${EXERCICES[0]} à ${EXERCICES[EXERCICES.length - 1]}.`);
  return n;
}

/* ---------- rendu principal ---------- */

function rendre() {
  remplirSelecteurs();
  const h = etat.mode === "exercice" ? rendreExercice() : rendreEvolution();
  if (etat.mode === "evolution") {
    // bandeau d'avertissement de la rupture 2015-2016 → 2016-2017 (texte du dataset.json, jamais réécrit en dur)
    const ru = (META.ruptures || []).filter((r) => r.mode === "reliee_avec_avertissement");
    avis(ru.length
      ? ru.map((r) => `<strong>Rupture ${esc(r.entre[0])} → ${esc(r.entre[1])} (reliée avec avertissement) :</strong> ${esc(r.avertissement)}`).join(" ")
      : "");
  } else avis("");
  // repérer les doublons affichés pour la note explicative
  const doublonsVus = h.includes("doublon");
  $("feuille").innerHTML = h + `<div class="notes">${notes(doublonsVus).map((x) => `<p>${x}</p>`).join("")}</div>`;
  const detail = etat.mode === "exercice" ? `exercice ${etat.annee}` : `évolution, ${nomTerritoire(etat.territoire)}` +
    (periodeActive() ? `, variation ${etat.de} → ${etat.a}` : "");
  document.title = `${META.titre_page} – vue ${etat.vue}, ${detail}`;
  const fil = $("ariane-detail");
  if (fil) fil.textContent = `vue ${etat.vue} · ${detail}`;
}

function avis(html) {
  $("avis").innerHTML = html || "";
  $("avis").hidden = !html;
}

function actualiser(pousser = true) {
  rendre();
  const url = urlEtat();
  if (pousser && url !== location.href) history.pushState(null, "", url);
  else history.replaceState(null, "", url);
}

/* ---------- export CSV (séparateur « ; », BOM UTF-8, valeurs exactes) ---------- */

function csv(lignes) {
  const q = (v) => {
    const s = texte(v);
    return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return "﻿" + lignes.map((l) => l.map(q).join(";")).join("\r\n") + "\r\n";
}

function lignesExport() {
  const vue = etat.vue;
  const out = [];
  if (etat.mode === "exercice") {
    const ex = etat.annee, info = INFO[ex + "|" + vue];
    const blocs = vue === "B" && !info.matrice;
    const mesure = blocs ? etat.mesure : "depense";
    const programmes = blocs ? info.programmes : info.programmes.filter((p) => p !== "");
    out.push(["vue", "exercice", "territoire", "rss", "programme", "mesure", "valeur", "unite", "total_fichier", "remarque"]);
    // colonnes exportées : les programmes, plus la colonne GRAND TOTAL en forme matrice
    const colonnes = blocs ? programmes.map((p) => [p, mesure]) : programmes.map((p) => [p, "depense"]).concat([["", "GRAND TOTAL"]]);
    for (const t of TERRITOIRES) {
      const terr = t.rss === "" ? "Québec" : t.nom;
      for (const [p, m] of colonnes) {
        const k = cle(ex, vue, p, m, t.rss);
        const v = OBS[k];
        if (v === undefined) continue;
        const tot = TOT[k] ? "oui" : "non";
        if (Array.isArray(v)) // doublon : une ligne par valeur, jamais additionnée
          for (const x of v) out.push([vue, ex, terr, t.rss, p, m, String(x), UNITE, tot, "cellule en doublon (valeurs non additionnées)"]);
        else out.push([vue, ex, terr, t.rss, p, m, String(v), UNITE, tot, ""]);
      }
    }
  } else {
    const rss = rssDe(etat.territoire);
    if (periodeActive()) {
      // tableau des taux de variation de la période choisie, en tête de l'export
      const tr = rupturesTraversees();
      const rem = tr.length ? `période traversant la rupture ${tr.map((x) => x.entre.join(" → ")).join(", ")}` : "";
      const dec = (x, d) => (x === undefined ? "" : String(Math.round(x * 10 ** d) / 10 ** d).replace(".", ","));
      out.push(["vue", "mode", "territoire", "rss", "programme", "exercice_debut", "exercice_fin", "nb_exercices",
        "valeur_debut", "valeur_fin", "ecart", "unite", "variation_pct", "taux_annuel_moyen_pct", "remarque"]);
      for (const prog of lignesEvolution(vue)) {
        const x = variationPeriode(vue, prog, rss);
        const num = (v) => (typeof v === "number" ? String(v) : "");
        out.push([vue, "variation_periode", nomTerritoire(etat.territoire), rss, prog === "" ? "GRAND TOTAL" : prog,
          etat.de, etat.a, String(x.n), num(x.v1), num(x.v2), num(x.ecart), UNITE, dec(x.pct, 2), dec(x.tcam, 3),
          [x.motif ? "non calculé : " + x.motif : "", rem].filter(Boolean).join(" ; ")]);
      }
      out.push([]);
    }
    out.push(["vue", "mode", "territoire", "rss", "programme", "mesure", "exercice", "valeur", "unite", "variation_pct", "remarque"]);
    for (const prog of lignesEvolution(vue)) {
      let precedente;
      for (const ex of EXERCICES) {
        const mesure = mesureEvolution(ex, vue, prog);
        const k = cle(ex, vue, prog, mesure, rss);
        const v = OBS[k];
        if (v === undefined) continue;
        const progLabel = prog === "" ? "GRAND TOTAL" : prog;
        const base = [vue, "evolution", nomTerritoire(etat.territoire), rss, progLabel, mesure, ex];
        if (Array.isArray(v))
          for (const x of v) out.push([...base, String(x), UNITE, "", "cellule en doublon (valeurs non additionnées)"]);
        else {
          // écart en % d'un exercice à l'autre, en décimal français (valeur exacte en colonne valeur)
          const varPct = typeof precedente === "number" && precedente !== 0
            ? String(Math.round((v - precedente) / precedente * 1000) / 10).replace(".", ",") : "";
          out.push([...base, String(v), UNITE, varPct, ""]);
          precedente = v;
        }
      }
    }
  }
  return out;
}

function telecharger(nom, contenu) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([contenu], { type: "text/csv;charset=utf-8" }));
  a.download = nom;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}

function nomFichier() {
  const detail = etat.mode === "exercice" ? etat.annee
    : etat.territoire + (periodeActive() ? `_${etat.de}_${etat.a}` : "");
  return `contours_${etat.vue.toLowerCase()}_${etat.mode}_${detail}.csv`;
}

/* ---------- citation (APA + BibTeX, lien stable) ---------- */

function citations() {
  const auj = new Date();
  const date = auj.toLocaleDateString("fr-CA", { day: "numeric", month: "long", year: "numeric" });
  const url = urlEtat();
  const ver = META.commit ? ` (version ${META.commit})` : "";
  const detail = etat.mode === "exercice"
    ? `vue ${etat.vue}, exercice ${etat.annee}`
    : `vue ${etat.vue}, évolution, territoire ${nomTerritoire(etat.territoire)}` +
      (periodeActive() ? `, taux de variation ${etat.de} à ${etat.a}` : "");
  const titre = `Contours financiers (jeu des Contours financiers), ${detail}`;
  const apa = `Ministère de la Santé et des Services sociaux du Québec. (${etat.annee.slice(5)}). ${titre} [Données]. ` +
    `Transformation : S. Ragot, ${META.nom}, msss-stats-history${ver}, licence CC BY 4.0. ${url} (consulté le ${date})`;
  const cleBib = `contours_${etat.vue.toLowerCase()}_${etat.mode}_${etat.annee.replace("-", "_")}`;
  const bib = `@misc{${cleBib},
  author       = {{Ministère de la Santé et des Services sociaux du Québec}},
  title        = {{${titre}}},
  year         = {${etat.annee.slice(5)}},
  howpublished = {Transformation : Samuel Ragot, ${META.nom}, msss-stats-history${ver}},
  url          = {${url}},
  urldate      = {${auj.toISOString().slice(0, 10)}},
  note         = {Données transformées sous licence CC BY 4.0}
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

$("vue").addEventListener("change", (e) => { etat.vue = e.target.value; actualiser(); });
$("mode").addEventListener("change", (e) => { etat.mode = e.target.value; actualiser(); });
$("annee").addEventListener("change", (e) => { etat.annee = e.target.value; actualiser(); });
$("territoire").addEventListener("change", (e) => { etat.territoire = e.target.value; actualiser(); });
$("de").addEventListener("change", (e) => { etat.de = e.target.value; normaliserPeriode(); actualiser(); });
$("a").addEventListener("change", (e) => { etat.a = e.target.value; normaliserPeriode(); actualiser(); });
$("mesure").addEventListener("change", (e) => { etat.mesure = e.target.value; actualiser(); });
$("export").addEventListener("click", () => telecharger(nomFichier(), csv(lignesExport())));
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

/* Titre et en-tête de la page : lus dans les métadonnées exportées (dataset.json) */
const h1 = $("titre-site");
if (h1) {
  h1.textContent = META.nom + " ";
  const petit = document.createElement("small");
  petit.textContent = META.sous_titre || "";
  h1.appendChild(petit);
}

lireURL();
actualiser(false);
