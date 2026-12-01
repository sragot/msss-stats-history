/* Explorateur de formulaires : rend une page du formulaire du jeu courant pour un exercice
   et une portée (Québec, région ou établissement) à partir des gabarits et des cellules
   exportées par explorer/build_site.py. Tous les paramètres sont dans l'URL.
   Le jeu courant et ses valeurs (nom du formulaire, préfixe des exports, vues) sont lus
   dans le registre window.SITE (data/site.js, généré depuis explorer/datasets/). */
"use strict";

const SITE = window.SITE;
const DS = SITE.datasets[SITE.courant];   // jeu courant (déclaration explorer/datasets/<id>/dataset.json)
const NS = window[DS.prefixe_export];      // namespace des données exportées (window.AS485)
const META = NS.meta;
const PAGE = location.pathname.split("/").pop() || "index.html";
const VUE = (DS.vues || []).find((v) => v.page === PAGE) || {};

const $ = (id) => document.getElementById(id);
const NF = new Intl.NumberFormat("fr-CA", { maximumFractionDigits: 2 });
const FORM_NOM = DS.form_nom;
const ANNEES = Object.keys(META.annees).sort();

let etat = { annee: ANNEES[ANNEES.length - 1], portee: "quebec", id: "", page: "" };
let courant = null; // { cellules, gabarit, pages, entite }

/* ---------- chargement des fichiers .js (fonctionne aussi en file://) ---------- */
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
async function donnees(annee) {
  const fam = META.annees[annee].famille;
  await Promise.all([charger(`data/${annee}.js`), charger(`data/gabarits/${fam}.js`)]);
  const d = NS["annee:" + annee];
  return { cellules: d.cellules, corrections: d.corrections || {}, gabarit: NS["gabarit:" + fam] };
}

/* ---------- utilitaires ---------- */
function cleePage(code) {
  const m = /^(\d+)([A-Z]?)(?:-(\d+))?$/.exec(code);
  return m ? [+m[1], m[2], +(m[3] || 0)] : [999, code, 0];
}
function triPages(a, b) {
  const x = cleePage(a), y = cleePage(b);
  for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;
  return 0;
}
const texte = (s) => (s == null ? "" : String(s));
function esc(s) {
  return texte(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}
function nomEtab(no, annee) {
  return META.annees[annee].etablissements[no] || (META.etablissements[no] || {}).nom || no;
}

/* ---------- URL ---------- */
function lireURL() {
  const p = new URLSearchParams(location.search);
  if (META.annees[p.get("annee")]) etat.annee = p.get("annee");
  if (["quebec", "region", "etab"].includes(p.get("portee"))) etat.portee = p.get("portee");
  etat.id = p.get("id") || "";
  etat.page = p.get("page") || "";
}
function urlEtat() {
  const p = new URLSearchParams({ annee: etat.annee, portee: etat.portee });
  if (etat.portee !== "quebec") p.set("id", etat.id);
  if (etat.page) p.set("page", etat.page);
  return location.origin + location.pathname + "?" + p.toString();
}

/* ---------- agrégation selon la portée ---------- */
function etabsDeLaPortee(cellules) {
  const tous = Object.keys(cellules);
  if (etat.portee === "etab") return tous.filter((no) => no === etat.id);
  if (etat.portee === "region") return tous.filter((no) => String((META.etablissements[no] || {}).rss) === etat.id);
  return tous;
}
/* Renvoie { page: { "ligne.col": {v, ambigu, n} } } */
function agreger(cellules, etabs, corrections) {
  const out = {};
  for (const no of etabs) {
    const corr = (corrections || {})[no] || {};
    for (const [page, cs] of Object.entries(cellules[no])) {
      const dest = (out[page] = out[page] || {});
      for (const [k, v] of Object.entries(cs)) {
        const c = (dest[k] = dest[k] || { v: 0, ambigu: false, n: 0 });
        c.n++;
        if (v === null) c.ambigu = true;
        else c.v += v;
        const k2 = corr[`${page}:${k}`];
        if (k2) (c.corrections = c.corrections || []).push(k2);
      }
    }
  }
  return out;
}
/* Moyennes et médianes d'un territoire : une somme n'a pas de sens. Moyenne pondérée par le nombre de
   personnes (ou de départs) de chaque établissement ; médiane : médiane pondérée des médianes des
   établissements (approximation). La pondération vient de gabarit.poids (explorer/build_site.py). */
function combinerMoyennes(agrege, cellules, etabs, g) {
  const alias = g.alias || {};
  for (const [page, cells] of Object.entries(agrege)) {
    const pg = alias[page] || page;
    const poids = (g.poids || {})[pg];
    if (!poids) continue;
    const libelles = {};
    for (const b of (g.pages[pg] || {}).blocs || []) for (const [l, i] of Object.entries(b.lignes)) libelles[l] = i.libelle || "";
    for (const [k, c] of Object.entries(cells)) {
      if (c.ambigu) continue;
      const [l, col] = k.split(".");
      const p = poids[l];
      if (!p) continue;
      const cle = `${p[0]}.${p[1] || col}`;
      const pts = etabs.map((no) => ((cellules[no] || {})[page]) || {})
        .filter((cs) => typeof cs[k] === "number")
        .map((cs) => ({ v: cs[k], w: cs[cle] }));
      const ok = pts.filter((x) => typeof x.w === "number" && x.w > 0);
      const mediane = /médian|median/i.test(libelles[l]);
      if (!ok.length) {
        if (pts.length && pts.every((x) => x.v === 0)) c.v = 0;
        else c.nonAdditif = true;
        continue;
      }
      const W = ok.reduce((s, x) => s + x.w, 0);
      if (!mediane) {
        c.v = Math.round((ok.reduce((s, x) => s + x.v * x.w, 0) / W) * 100) / 100;
      } else {
        ok.sort((a, b) => a.v - b.v);
        let cumul = 0;
        c.v = ok.find((x) => (cumul += x.w) >= W / 2).v;
      }
      c.estime = mediane ? "médiane approximative" : "moyenne pondérée";
      c.nEtabs = ok.length;
    }
  }
}
function nomEntite() {
  if (etat.portee === "etab") return nomEtab(etat.id, etat.annee) + ` (${etat.id})`;
  if (etat.portee === "region") return `Région ${String(etat.id).padStart(2, "0")} – ${META.regions[etat.id]}`;
  return "Ensemble du Québec";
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
  remplirSelect($("annee"), ANNEES.slice().reverse().map((a) => ({ label: a, value: a })), etat.annee);
  $("portee").value = etat.portee;
  remplirSelect($("region"), Object.entries(META.regions).map(([r, n]) =>
    ({ label: `${String(r).padStart(2, "0")} – ${n}`, value: r })), etat.portee === "region" ? etat.id : "");
  const ann = META.annees[etat.annee].etablissements;
  const groupes = {};
  for (const no of Object.keys(ann)) {
    const t = (META.etablissements[no] || {}).type || "Autre";
    (groupes[t] = groupes[t] || []).push({ label: ann[no], value: no });
  }
  const ordre = ["CISSS/CIUSSS", "Avant la réforme", "Autre établissement"];
  remplirSelect($("etab"), Object.keys(groupes).sort((a, b) => ordre.indexOf(a) - ordre.indexOf(b)).map((g) => ({
    groupe: g === "Avant la réforme" ? "CRDITED et CR (avant la réforme de 2015)" : g,
    options: groupes[g].sort((a, b) => a.label.localeCompare(b.label, "fr")),
  })), etat.portee === "etab" ? etat.id : "");
  $("lab-region").hidden = etat.portee !== "region";
  $("lab-etab").hidden = etat.portee !== "etab";
}
function libellePage(code) {
  const g = courant.gabarit;
  const p = g.pages[(g.alias || {})[code] || code];
  const t = p && p.titre ? " – " + p.titre : "";
  return `Page ${code}${t}`.slice(0, 110);
}

/* ---------- rendu ---------- */
function colonnesDuBloc(bloc, cells) {
  const cols = new Set(Object.keys(bloc.colonnes).filter((c) => bloc.colonnes[c] !== undefined).map(Number));
  for (const k of Object.keys(cells)) {
    const [l, c] = k.split(".");
    if (bloc.lignes[l]) cols.add(+c);
  }
  return [...cols].sort((a, b) => a - b);
}
function valeurHTML(c, k, unite, suffixe) {
  if (!c) return `<td class="v vide"></td>`;
  const fin = suffixe && unite ? ` <span class="u">${esc(unite)}</span>` : "";
  if (c.ambigu) return `<td class="v ambigu" title="Valeur ambiguë dans le CSV source (lignes fusionnées)">?</td>`;
  if (c.nonAdditif) return `<td class="v vide" title="Moyenne ou médiane sans nombre de référence : consulter un établissement">n.a.</td>`;
  if (c.estime) {
    const t = c.estime === "moyenne pondérée"
      ? `Moyenne pondérée par le nombre de personnes de ${c.nEtabs} établissement(s).`
      : `Approximation : médiane des médianes de ${c.nEtabs} établissement(s), pondérée par leur nombre de personnes.`;
    return `<td class="v estime lien-serie" data-k="${k}" title="${esc(t + (unite ? " Unité : " + unite + "." : ""))}">` +
      `${c.estime === "moyenne pondérée" ? "" : "≈ "}${NF.format(c.v)}${suffixe && unite ? ` <span class="u">${esc(unite)}</span>` : ""}</td>`;
  }
  const evo = (unite ? `Unité : ${unite}. ` : "") + "Cliquer pour voir l'évolution de cette cellule dans le temps.";
  if (c.corrections) {
    const t = c.corrections.map((x) => `${x.note} Valeur publiée : ${NF.format(x.publiee)}.`).join(" ");
    return `<td class="v corrige lien-serie" data-k="${k}" title="${esc(t + " " + evo)}">${NF.format(c.v)}*${fin}</td>`;
  }
  return `<td class="v lien-serie" data-k="${k}" title="${esc(evo)}">${NF.format(c.v)}${fin}</td>`;
}

/* Unités : déduites des libellés par explorer/unites.py (notes explicatives du MSSS) */
function uniteCellule(code, l, c) {
  const g = courant.gabarit;
  return ((g.unites || {})[(g.alias || {})[code] || code] || {})[`${l}.${c}`] || "";
}
/* Où afficher l'unité d'un bloc : une seule pour tout le bloc, par colonne, par ligne ou par cellule */
function modeUnites(code, b) {
  const u = (l, c) => uniteCellule(code, l.no, c);
  const toutes = new Set(b.lignes.flatMap((l) => b.colonnes.map((c) => u(l, c))));
  if (toutes.size <= 1) return { mode: "bloc", unite: [...toutes][0] || "" };
  if (b.colonnes.every((c) => new Set(b.lignes.map((l) => u(l, c))).size === 1)) return { mode: "col" };
  if (b.lignes.every((l) => new Set(b.colonnes.map((c) => u(l, c))).size === 1)) return { mode: "ligne" };
  return { mode: "cellule" };
}

/* Lignes à exporter et à afficher : [{bloc, ligne, libelle, colonne, entete, cellule}] */
function structurePage(code, cells) {
  const g = courant.gabarit;
  const p = g.pages[(g.alias || {})[code] || code];
  const blocs = [];
  const vues = new Set();
  if (p) {
    for (const b of p.blocs) {
      const cols = colonnesDuBloc(b, cells);
      const lignes = Object.keys(b.lignes).map(Number).sort((a, b2) => a - b2);
      lignes.forEach((l) => cols.forEach((c) => vues.add(`${l}.${c}`)));
      blocs.push({ titre: b.titre, colonnes: cols, entetes: b.colonnes, lignes: lignes.map((l) => ({ no: l, ...b.lignes[l] })) });
    }
  }
  // cellules présentes dans les données mais absentes du gabarit
  const hors = {};
  for (const k of Object.keys(cells)) {
    if (vues.has(k)) continue;
    const [l, c] = k.split(".").map(Number);
    (hors[l] = hors[l] || new Set()).add(c);
  }
  if (Object.keys(hors).length) {
    const cols = [...new Set(Object.values(hors).flatMap((s) => [...s]))].sort((a, b) => a - b);
    blocs.push({
      hors: true,
      titre: p ? "Cellules sans libellé dans le gabarit" : "Page absente du gabarit : cellules par numéro",
      colonnes: cols, entetes: {},
      lignes: Object.keys(hors).map(Number).sort((a, b) => a - b).map((l) => ({ no: l, libelle: `Ligne ${l}` })),
    });
  }
  return { titre: p ? p.titre : "", blocs };
}

function rendre() {
  const f = $("feuille");
  const ann = META.annees[etat.annee];
  const cells = (courant.agrege[etat.page]) || {};
  const s = structurePage(etat.page, cells);
  let h = `<div class="entete">
    <div><span class="etiq">Établissement / territoire :</span> <strong>${esc(nomEntite())}</strong></div>
    <div class="code">${esc(DS.titre)} · Page ${esc(etat.page)}</div>
    <div><span class="etiq">Exercice financier :</span> ${esc(etat.annee)}
      ${etat.portee !== "etab" ? `<span class="etiq"> · établissements agrégés :</span> ${courant.etabs.length}` : ""}</div>
    <div class="code etiq">Famille de formulaire ${esc(ann.famille)}</div>
  </div>`;
  h += `<h2 class="titre-page">${esc(s.titre || "")}</h2>`;
  if (!s.blocs.length) h += `<p class="charge">Aucune donnée pour cette page.</p>`;
  for (const b of s.blocs) {
    const mu = b.hors ? { mode: "bloc", unite: "" } : modeUnites(etat.page, b);
    const uniteBloc = mu.mode === "bloc" && mu.unite ? ` <span class="u">Unité : ${esc(mu.unite)}</span>` : "";
    h += `<section class="bloc${b.hors ? " hors" : ""}">`;
    if (b.titre || uniteBloc) h += `<h3>${esc(b.titre || "")}${uniteBloc}</h3>`;
    h += `<table class="form"><thead><tr><th>Description</th><th class="no">Ligne</th>`;
    if (mu.mode === "ligne") h += `<th class="unite">Unité</th>`;
    for (const c of b.colonnes) h += `<th>${esc(b.entetes[c] || "")}</th>`;
    h += `</tr><tr class="nums"><th></th><th class="no"></th>`;
    if (mu.mode === "ligne") h += `<th></th>`;
    for (const c of b.colonnes)
      h += `<th>${c}${mu.mode === "col" ? `<br><span class="u">${esc(uniteCellule(etat.page, b.lignes[0].no, c))}</span>` : ""}</th>`;
    h += `</tr></thead><tbody>`;
    let groupe = null;
    for (const l of b.lignes) {
      if (l.groupe && l.groupe !== groupe) {
        h += `<tr class="groupe"><td colspan="${b.colonnes.length + 2 + (mu.mode === "ligne")}">${esc(l.groupe)}</td></tr>`;
      }
      groupe = l.groupe;
      h += `<tr><td class="lib">${esc(l.libelle || `Ligne ${l.no}`)}</td><td class="no">${String(l.no).padStart(2, "0")}</td>`;
      if (mu.mode === "ligne") h += `<td class="unite">${esc(uniteCellule(etat.page, l.no, b.colonnes[0]))}</td>`;
      for (const c of b.colonnes)
        h += valeurHTML(cells[`${l.no}.${c}`], `${l.no}.${c}`, b.hors ? "" : uniteCellule(etat.page, l.no, c), mu.mode === "cellule");
      h += `</tr>`;
    }
    h += `</tbody></table></section>`;
  }
  const notes = [];
  const corr = Object.values(cells).filter((c) => c.corrections).flatMap((c) => c.corrections);
  if (corr.length)
    notes.push("* Valeur corrigée : " + corr.map((k) => `${esc(k.note)} Valeur publiée : ${NF.format(k.publiee)}.`).join(" "));
  if ((ann.pages_pdf || []).includes(etat.page))
    notes.push("Valeurs de cette page lues dans les rapports PDF de chaque établissement : le CSV publié pour " +
      "cet exercice " + ((ann.pages_absentes_csv || []).includes(etat.page) ? "ne contient pas cette page." : "a perdu les numéros de ligne de cette page."));
  if (ann.zeros_omis) notes.push("Le fichier de cet exercice omet les zéros : une case vide vaut 0.");
  if (Object.values(cells).some((c) => c.ambigu))
    notes.push("« ? » : dans le CSV publié de cet exercice, plusieurs valeurs portent le même numéro de ligne et de " +
      "colonne (lignes du formulaire fusionnées, ou plusieurs installations). La valeur n'est pas attribuable.");
  if (etat.portee !== "etab")
    notes.push("Les valeurs régionales et québécoises sont des sommes des établissements, sauf les délais et durées " +
      "moyens (moyenne des établissements pondérée par leur nombre de personnes ou de départs) et les délais médians " +
      "(« ≈ » : médiane pondérée des médianes des établissements, une approximation). Pour les taux, la somme n'a " +
      "pas de sens : consulter les établissements.");
  notes.push("Unités : les notes explicatives du MSSS précisent que les délais d'attente et la durée de séjour " +
    "sont en jours, que les HPS sont des heures de prestation de services, que les taux sont en pourcentage et qu'une " +
    "présence correspond à une demi-journée. Les autres unités (usagers, places, dossiers, demandes) sont déduites " +
    "des libellés du formulaire.");
  notes.push(`Source : ${esc(ann.source)}. Libellés : ${esc(META.familles[ann.famille].note)}`);
  h += `<div class="notes">${notes.map((n) => `<p>${n}</p>`).join("")}</div>`;
  f.innerHTML = h;
  document.title = `${DS.titre} ${etat.annee} p. ${etat.page} – ${nomEntite()}`;
  const fil = $("ariane-detail");
  if (fil) fil.textContent = `${etat.annee} · page ${etat.page} · ${nomEntite()}`;
}

function avis(html) {
  $("avis").innerHTML = html || "";
  $("avis").hidden = !html;
}

async function actualiser(pousser = true) {
  // valider la portée
  const ann = META.annees[etat.annee];
  if (etat.portee === "region" && !META.regions[etat.id]) etat.id = Object.keys(META.regions)[0];
  avis("");
  if (etat.portee === "etab" && !ann.etablissements[etat.id]) {
    const e = META.etablissements[etat.id];
    if (e) {
      const succ = e.successeur && ann.etablissements[e.successeur] ? e.successeur : null;
      avis(`<strong>${esc(e.nom)}</strong> n'a pas de données en ${esc(etat.annee)} (exercices ${esc(e.premiere)} à ${esc(e.derniere)}).` +
        (succ ? ` Affichage de son successeur, <strong>${esc(nomEtab(succ, etat.annee))}</strong>.` :
          ` <button type="button" data-annee="${esc(e.derniere)}">Voir ${esc(e.derniere)}</button>`));
    }
    // prédécesseur (CRDITED avant 2015) d'un CISSS/CIUSSS choisi pour une année antérieure
    const pred = Object.keys(ann.etablissements).filter((no) => (META.etablissements[no] || {}).successeur === etat.id);
    if (e && !e.successeur && pred.length) {
      avis(`<strong>${esc(e.nom)}</strong> n'existait pas en ${esc(etat.annee)}. Affichage de son prédécesseur, ` +
        `<strong>${esc(nomEtab(pred[0], etat.annee))}</strong>` +
        (pred.length > 1 ? ` (${pred.length} prédécesseurs : choisir la portée Région pour les additionner).` : "."));
    }
    etat.id = e && e.successeur && ann.etablissements[e.successeur] ? e.successeur : pred.length ? pred[0] :
      Object.keys(ann.etablissements).sort((a, b) => nomEtab(a, etat.annee).localeCompare(nomEtab(b, etat.annee), "fr"))[0];
  }
  remplirSelecteurs();
  $("feuille").innerHTML = `<p class="charge">Chargement…</p>`;
  const d = await donnees(etat.annee);
  const etabs = etabsDeLaPortee(d.cellules);
  courant = { ...d, etabs, agrege: agreger(d.cellules, etabs, d.corrections) };
  if (etabs.length > 1) combinerMoyennes(courant.agrege, d.cellules, etabs, d.gabarit);
  const g = d.gabarit;
  const alias = g.alias || {};
  const cibles = new Set(Object.values(alias));
  const pages = new Set(Object.keys(courant.agrege));
  for (const no of Object.keys(d.cellules)) Object.keys(d.cellules[no]).forEach((p) => pages.add(p));
  for (const p of Object.keys(g.pages)) if (!cibles.has(p) || pages.has(p)) pages.add(p);
  courant.pages = [...pages].sort(triPages);
  if (!courant.pages.includes(etat.page)) {
    const vise = Object.keys(alias).find((k) => alias[k] === etat.page);
    etat.page = vise && courant.pages.includes(vise) ? vise : courant.pages.find((p) => courant.agrege[p]) || courant.pages[0];
  }
  remplirSelect($("page"), courant.pages.map((p) => ({ label: libellePage(p), value: p })), etat.page);
  rendre();
  const url = urlEtat();
  if (pousser && url !== location.href) history.pushState(null, "", url);
  else history.replaceState(null, "", url);
}

/* ---------- export CSV ---------- */
function csv(lignes) {
  const q = (v) => {
    const s = texte(v);
    return /[;"\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return "﻿" + lignes.map((l) => l.map(q).join(";")).join("\r\n") + "\r\n";
}
function lignesExport(pages) {
  const out = [["exercice", "portee", "code_entite", "entite", "page", "titre_page", "bloc", "ligne", "libelle_ligne",
    "colonne", "entete_colonne", "valeur", "unite", "remarque"]];
  const ann = META.annees[etat.annee];
  for (const p of pages) {
    const cells = courant.agrege[p] || {};
    const s = structurePage(p, cells);
    for (const b of s.blocs) {
      for (const l of b.lignes) {
        for (const c of b.colonnes) {
          const cell = cells[`${l.no}.${c}`];
          let v = "", rem = "";
          if (cell && cell.ambigu) rem = "ambigu";
          else if (cell && cell.nonAdditif) rem = "non additif";
          else if (cell) {
            v = String(cell.v).replace(".", ",");
            if (cell.estime) rem = `${cell.estime} de ${cell.nEtabs} établissement(s)`;
            if (cell.corrections) rem = "corrigé : " + cell.corrections.map((k) => `${k.note} Valeur publiée : ${k.publiee}`).join(" ");
          }
          else if (ann.zeros_omis) rem = "absent (zéro omis)";
          else continue;
          out.push([etat.annee, etat.portee, etat.portee === "quebec" ? "" : etat.id, nomEntite(), p, s.titre,
            b.titre, l.no, l.libelle || "", c, b.entetes[c] || "", v, b.hors ? "" : uniteCellule(p, l.no, c), rem]);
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
function nomFichier(suffixe) {
  const ent = etat.portee === "quebec" ? "quebec" : `${etat.portee}-${etat.id}`;
  return `${DS.prefixe_export}_${etat.annee}_${ent}_${suffixe}.csv`;
}

/* ---------- citation ---------- */
function citations() {
  const auj = new Date();
  const date = auj.toLocaleDateString("fr-CA", { day: "numeric", month: "long", year: "numeric" });
  const url = urlEtat();
  const ver = META.commit ? ` (version ${META.commit})` : "";
  const titre = `${FORM_NOM}, exercice ${etat.annee}, page ${etat.page}, ${nomEntite()}`;
  const apa = `Ministère de la Santé et des Services sociaux du Québec. (${etat.annee}). ${titre} [Données]. ` +
    `Transformation : S. Ragot, ${DS.nom_explorateur}, msss-stats-history${ver}, licence CC BY 4.0. ${url} (consulté le ${date})`;
  const cle = `${DS.cle_citation}_${etat.annee.replace("-", "_")}_p${etat.page.replace("-", "_")}`;
  const bib = `@misc{${cle},
  author       = {{Ministère de la Santé et des Services sociaux du Québec}},
  title        = {{${titre}}},
  year         = {${etat.annee.slice(5)}},
  howpublished = {Transformation : Samuel Ragot, ${DS.nom_explorateur}, msss-stats-history${ver}},
  url          = {${url}},
  urldate      = {${auj.toISOString().slice(0, 10)}},
  note         = {Exercice financier ${etat.annee}. Données transformées sous licence CC BY 4.0}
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
  etat.id = etat.portee === "region" ? Object.keys(META.regions)[0] : etat.portee === "etab" ? "" : "";
  actualiser();
});
$("region").addEventListener("change", (e) => { etat.id = e.target.value; actualiser(); });
$("etab").addEventListener("change", (e) => { etat.id = e.target.value; actualiser(); });
$("page").addEventListener("change", (e) => { etat.page = e.target.value; actualiser(); });
function decaler(n) {
  const i = courant.pages.indexOf(etat.page) + n;
  if (i >= 0 && i < courant.pages.length) { etat.page = courant.pages[i]; actualiser(); }
}
$("prec").addEventListener("click", () => decaler(-1));
$("suiv").addEventListener("click", () => decaler(1));
$("export-page").addEventListener("click", () =>
  telecharger(nomFichier(`page-${etat.page}`), csv(lignesExport([etat.page]))));
$("export-tout").addEventListener("click", () =>
  telecharger(nomFichier("toutes-pages"), csv(lignesExport(courant.pages))));
$("lien").addEventListener("click", (e) => copier(urlEtat(), e.target));
$("citer").addEventListener("click", () => {
  const c = citations();
  $("cit-apa").textContent = c.apa;
  $("cit-bib").textContent = c.bib;
  $("dlg-citer").showModal();
});
document.querySelectorAll("[data-copie]").forEach((b) =>
  b.addEventListener("click", () => copier($(b.dataset.copie).textContent, b)));
$("avis").addEventListener("click", (e) => {
  const a = e.target.dataset && e.target.dataset.annee;
  if (a && META.annees[a]) { etat.annee = a; actualiser(); }
});
window.addEventListener("popstate", () => { lireURL(); actualiser(false); });
function urlTemps(extra) {
  const p = new URLSearchParams({ ...extra, portee: etat.portee });
  if (etat.portee !== "quebec") p.set("id", etat.id);
  return "temps.html?" + p.toString();
}
/* clic sur une valeur : évolution de la cellule dans le temps (temps.html) */
$("feuille").addEventListener("click", async (e) => {
  const td = e.target.closest("td.lien-serie");
  if (!td) return;
  await charger("data/series.js");
  const ser = NS.series;
  const fam = META.annees[etat.annee].famille;
  const pg = (courant.gabarit.alias || {})[etat.page] || etat.page;
  const i = (ser.familles[fam] || {})[`${pg}:${td.dataset.k}`];
  if (i === undefined) { avis("Cette cellule n'a pas de libellé dans le gabarit : pas de suivi dans le temps."); return; }
  location.href = urlTemps({ vue: "serie", serie: ser.ids[i] });
});
$("vers-temps").addEventListener("click", (e) => { e.preventDefault(); location.href = urlTemps({ vue: "theme" }); });
document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "SELECT" || e.target.tagName === "INPUT") return;
  if (e.key === "ArrowLeft") decaler(-1);
  if (e.key === "ArrowRight") decaler(1);
});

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
actualiser(false).catch((err) => { $("feuille").innerHTML = `<p class="charge">${esc(err.message)}</p>`; });
