#!/usr/bin/env python3
"""Extrait les gabarits (titres, en-têtes de colonnes, libellés de lignes) des PDF AS-485.

Fonctionne sur les trois mises en page rencontrées :
- formulaires vierges 2010-2015 (« Page 05T (GESTRED page 50) », « (page 10) ») ;
- rapports GESTRED 2018-2022 (« PAGE 6-1 – TITRE ») ;
- rapports 2023 et suivants (en-tête « Rapport Page Sous-Page / AS-485 09 00 »).

Sortie JSON :
{
  "source": [...],
  "pages": {
    "9": {"titre": "...", "pdf_pages": [11],
          "blocs": [{"titre": "...", "colonnes": {"1": "0 à 4 ans", ...},
                     "lignes": {"1": {"libelle": "...", "groupe": null}, ...}}]}
  }
}

Les valeurs d'un rapport rempli sont ignorées : seuls les libellés sont gardés.

Usage :
    python3 explorer/extract_gabarits.py PDF [PDF ...] --out explorer/gabarits/X.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parent.parent

NUM = re.compile(r"^[\d\s.,%()$-]+$")
INT = re.compile(r"^\d{1,2}$")
PAGE_RE = re.compile(r"(?<![Nn]o )(?<!GESTRED )\b[Pp](?:AGE|age)\s+(\d{1,2}[A-Z]?(?:-\d)?)\b")


def is_numeric(t: str) -> bool:
    return bool(NUM.match(t)) and any(c.isdigit() for c in t)


SPLIT_RE = re.compile(r"(?<=[A-Za-zÀ-ÿ)])(?=\d)|(?<=[a-zà-ÿ])(?=\()")


def split_words(words):
    """Sépare les mots collés par l'extraction (« ans12 », « (TSA)2 », « plus(C.1 »)."""
    out = []
    for w in words:
        parts = [p for p in SPLIT_RE.split(w["text"]) if p]
        if len(parts) == 1:
            out.append(w)
            continue
        width = (w["x1"] - w["x0"]) / max(1, len(w["text"]))
        x = w["x0"]
        for part in parts:
            nw = dict(w, text=part, x0=x, x1=x + width * len(part))
            x = nw["x1"]
            out.append(nw)
    return out


def group_lines(words, tol=4.5):
    words = sorted(words, key=lambda w: (w["top"], w["x0"]))
    lines = []
    for w in words:
        if lines and w["top"] - lines[-1]["top"] <= tol:
            lines[-1]["words"].append(w)
        else:
            lines.append({"top": w["top"], "words": [w]})
    for ln in lines:
        ln["words"].sort(key=lambda w: w["x0"])
    return lines


def text(ws):
    ws = sorted(ws, key=lambda w: (round(w["top"]), w["x0"]))
    return " ".join(w["text"] for w in ws).strip()


def norm_code(raw: str) -> str:
    raw = raw.strip()
    m = re.match(r"^0*(\d+)([A-Z]?)(?:-0*(\d+))?$", raw)
    if not m:
        return raw
    page = m.group(1) + m.group(2)
    sous = m.group(3)
    return f"{page}-{sous}" if sous and sous != "0" else page


def find_page(lines):
    """Retourne (code de page, index de la dernière ligne d'en-tête, titre éventuel)."""
    for i, ln in enumerate(lines[:14]):
        toks = [w["text"] for w in ln["words"]]
        if "AS-485" in toks:
            k = toks.index("AS-485")
            rest = [t for t in toks[k + 1:] if re.match(r"^\d{1,2}[A-Z]?$", t)]
            if rest:
                code = norm_code(rest[0] + ("-" + rest[1] if len(rest) > 1 else ""))
                # rapports 2023+ : le titre est la ligne qui suit « AS-485 09 00 »
                titre = None
                for ln2 in lines[i + 1: i + 4]:
                    t2 = re.sub(r"^(?:er\s+)?(?:\(\d\)\s*)?", "", text(ln2["words"]))
                    if len(t2) >= 12 and t2[0].isupper():
                        titre = t2
                        break
                return code, i, titre
    for i, ln in enumerate(lines[:14]):
        t = text(ln["words"])
        m = PAGE_RE.search(t)
        if m and "GESTRED page" not in t[: m.start()] and "Détails" not in t:
            code = norm_code(m.group(1))
            after = t[m.end():].strip(" –-)")
            before = t[: m.start()].strip(" (")
            titre = after if after and not after.startswith("(") else before
            if titre == before:
                # titre sur plusieurs lignes au-dessus du numéro de page (formulaires 2010-2013)
                for j in range(i - 1, max(i - 4, -1), -1):
                    prev = text(lines[j]["words"])
                    if ":" in prev or prev.startswith("Détails") or len(prev) < 4:
                        break
                    titre = f"{prev} {titre}"
            if "établissement" in titre.lower() or "Année" in titre:
                titre = None
            if titre:
                titre = re.sub(r"\(no page.*$|\(GESTRED.*$|\(?SUITE\)?", "", titre, flags=re.I).strip(" ()")
                if titre.count("(") > titre.count(")"):
                    titre += ")"
            return code, i, titre or None
    return None, None, None


def number_row(ln):
    """Rangée de numéros de colonnes « 1 2 … N » (ou « (1) (2) … 07 »), éventuellement
    précédée d'un mot comme DESCRIPTION à gauche."""
    ws = ln["words"]
    toks = [w["text"].strip("()") for w in ws]
    k = 0
    while k < len(toks) and not INT.match(toks[k]):
        k += 1
    nums_t = toks[k:]
    single = len(nums_t) == 1 and ws[k]["text"] == "(1)" and k > 0
    if (len(nums_t) >= 2 or single) and all(INT.match(t) for t in nums_t):
        nums = [int(t) for t in nums_t]
        if nums == list(range(1, len(nums) + 1)):
            return {n: (w["x0"] + w["x1"]) / 2 for n, w in zip(nums, ws[k:])}
    return None


def nearest_col(x, cols):
    return min(cols, key=lambda n: abs(cols[n] - x))


def clean(s):
    if s is None:
        return None
    s = re.sub(r"\s+", " ", s).strip()
    # repères « L » et « C 01 » imprimés dans les rapports GESTRED 2014-2015
    s = re.sub(r"(?:\s+C\s+\d{1,2})+$", "", s)
    s = re.sub(r"\s+L(?=\s|$)", "", s)
    s = re.sub(r"(?<=[a-zé])(?=\d)", " ", s)        # « ans12 » -> « ans 12 »
    return s


def clean_titre(t):
    t = clean(t)
    if not t:
        return t
    # l'exposant de « 1er » est imprimé sur une autre ligne
    t = re.sub(r"^ER (?=.*\b1 AVRIL)", "", t, flags=re.I)
    t = re.sub(r"\b1 (AVRIL|avril)", lambda m: "1ER AVRIL" if m.group(1).isupper() else "1er avril", t)
    if len(t) < 4 or t[0].islower():
        return None
    if t.count("(") > t.count(")"):
        t += ")"
    return t


def parse_page(lines, start):
    """Découpe une page en blocs. Un bloc commence à chaque rangée « 1 2 3 … N »."""
    blocs = []
    cur = None
    cols = None
    col_zone = None
    buf = []          # lignes sans numéro depuis la dernière ligne numérotée
    for ln in lines[start:]:
        nr = number_row(ln)
        if nr:
            cols = nr
            first = min(cols.values())
            step = (max(cols.values()) - first) / max(1, len(cols) - 1) if len(cols) > 1 else 40
            col_zone = first - max(12, step * 0.6)
            ln_limit = first - max(8, step * 0.35)
            cur = {"titre": [], "_hdr": {}, "lignes": {}}
            blocs.append(cur)
            # les lignes en attente au-dessus de la rangée de numéros sont des en-têtes
            for b in buf:
                absorb_header(cur, b, cols, col_zone)
            buf = []
            continue
        if cols is None:
            buf.append(ln)
            continue
        ws = ln["words"]
        label_ws = [w for w in ws if w["x0"] < col_zone]
        zone_ws = [w for w in ws if w["x0"] >= col_zone]
        ln_no = None
        pre = [w for w in ws if (w["x0"] + w["x1"]) / 2 < ln_limit]
        if pre and INT.match(pre[-1]["text"]) and pre[-1]["x0"] > 60:
            ln_no = int(pre[-1]["text"])
            label_ws = pre[:-1]
            zone_ws = [w for w in ws if w not in pre]
        if ln_no is None:
            buf.append(ln)
            continue
        # ligne numérotée
        if cur["lignes"] and any(not is_numeric(w["text"]) for b in buf for w in b["words"]
                                 if w["x0"] >= col_zone):
            # nouvelles en-têtes de colonnes sans nouvelle rangée de numéros : nouveau bloc
            cur = {"titre": [], "_hdr": {}, "lignes": {}}
            blocs.append(cur)
        own = text(label_ws)
        groupe = None
        label_lines = []
        for b in buf:
            lw = [w for w in b["words"] if w["x0"] < col_zone]
            zw = [w for w in b["words"] if w["x0"] >= col_zone]
            if any(not is_numeric(w["text"]) for w in zw):
                absorb_header(cur, b, cols, col_zone)
            elif lw:
                label_lines.append((b["top"], text(lw)))
        # suite du libellé de la ligne précédente (texte centré sur deux lignes)
        while label_lines and cur["lignes"] and label_lines[0][1][:1] and \
                (label_lines[0][1][:1].islower() or label_lines[0][1][:1] == "(") and \
                label_lines[0][0] - cur.get("_last", -99) < 10:
            last = cur["lignes"][next(reversed(cur["lignes"]))]
            last["libelle"] = clean((last["libelle"] or "") + " " + label_lines.pop(0)[1])
        if label_lines:
            prev = " ".join(t for _, t in label_lines)
            gap = ln["top"] - label_lines[-1][0]
            if not own:
                own = prev
            elif gap < 9 and (own[:1].islower() or own[:1] == "("):
                own = prev + " " + own
            elif not cur["lignes"]:
                cur["titre"].append(prev)
            else:
                groupe = prev
        if not own:
            # libellé placé sous le numéro (formulaires 2010-2013) : rempli plus tard
            own = None
        buf = []
        cur["lignes"][str(ln_no)] = {"libelle": clean(own), "groupe": clean(groupe), "_top": ln["top"]}
        cur["_last"] = ln["top"]
    # libellés orphelins juste sous une ligne numérotée (mise en page 2010-2013)
    for b in blocs:
        for no, row in b["lignes"].items():
            if row["libelle"] is None:
                row["libelle"] = ""
        b["colonnes"] = {str(n): clean(" ".join(w["text"] for w in sorted(ws, key=lambda w: (round(w["top"]), w["x0"]))))
                         for n, ws in sorted(b.pop("_hdr").items())}
        b["titre"] = clean(" ".join(b["titre"]))
        b.pop("_last", None)
    return [b for b in blocs if b["lignes"]]


def absorb_header(bloc, ln, cols, col_zone):
    for w in ln["words"]:
        if w["x0"] >= col_zone:
            n = nearest_col((w["x0"] + w["x1"]) / 2, cols)
            bloc["_hdr"].setdefault(n, []).append(w)
        else:
            bloc["titre"].append(w["text"])


def attach_labels_below(lines, start, blocs):
    """Formulaires 2010-2013 : le numéro de ligne est seul, le libellé est juste dessous."""
    for b in blocs:
        for no, row in b["lignes"].items():
            if row["libelle"]:
                continue
            top = row["_top"]
            below = [ln for ln in lines[start:] if 0 < ln["top"] - top <= 7]
            if below:
                row["libelle"] = clean(" ".join(w["text"] for w in below[0]["words"] if w["x1"] < 200))


def extract(pdf_path: Path) -> dict:
    out = {"source": pdf_path.relative_to(ROOT).as_posix(), "pages": {}}
    with pdfplumber.open(pdf_path) as pdf:
        for pno, p in enumerate(pdf.pages, 1):
            lines = group_lines(split_words(p.extract_words(y_tolerance=1)))
            code, idx, titre = find_page(lines)
            if code is None:
                continue
            if titre is None:
                # titre : première ligne en majuscules sous l'en-tête
                for ln in lines[idx + 1: idx + 6]:
                    t = text(ln["words"])
                    upper = sum(1 for w in t.split() if len(w) > 2 and w.isupper())
                    if len(t) > 15 and upper >= 2 and not t.startswith(("Code de", "Nom de", "Total")):
                        titre = t
                        break
            blocs = parse_page(lines, idx + 1)
            attach_labels_below(lines, idx + 1, blocs)
            for b in blocs:
                for row in b["lignes"].values():
                    row.pop("_top", None)
            page = out["pages"].setdefault(code, {"titre": clean_titre(titre), "pdf_pages": [], "blocs": []})
            page["titre"] = page["titre"] or clean_titre(titre)
            page["pdf_pages"].append(pno)
            page["blocs"].extend(blocs)
    # pages de notes ou sommaires repérées par erreur : ni titre ni tableau
    out["pages"] = {c: p for c, p in out["pages"].items() if p["titre"] or p["blocs"]}
    return out


def merge(gabarits):
    merged = {"source": [], "pages": {}}
    for g in gabarits:
        merged["source"].append(g["source"])
        for code, page in g["pages"].items():
            merged["pages"].setdefault(code, page)
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    merged = merge(extract(Path(p).resolve()) for p in a.pdf)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{a.out}: {len(merged['pages'])} pages", file=sys.stderr)


if __name__ == "__main__":
    main()
