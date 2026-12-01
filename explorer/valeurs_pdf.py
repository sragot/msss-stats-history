#!/usr/bin/env python3
"""Lit les valeurs des rapports PDF remplis (un PDF par établissement) pour les comparer à la base.

Deux mises en page :
  - GESTRED 2020-2022 et rapports 2023+ : rangée de numéros de colonnes « 1 2 … N », numéro de
    ligne à gauche des valeurs ; valeurs alignées à droite dans leur case.
  - Rapports GESTRED 2014-2015 : repères « C 01 » au-dessus des colonnes et « L 01 » devant les lignes.

Renvoie, par PDF, {(page_code, ligne, colonne): valeur}.

Usage :
    python3 explorer/valeurs_pdf.py AS485/2021-2022/AS-485_2021-2022_02_11045127.pdf
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_gabarits import find_page, group_lines, number_row, split_words  # noqa: E402

VAL = re.compile(r"^-?\d+(?:[.,]\d+)?$")
INT2 = re.compile(r"^\d{1,2}$")


def etab_du_fichier(path: Path) -> str | None:
    m = re.findall(r"(\d{8})", path.name)
    return m[-1] if m else None


def marqueurs_c(ln):
    """Repères « C 01 C 02 … » (rapports 2014-2015) : {colonne: x gauche de la case}."""
    ws = ln["words"]
    out = {}
    for a, b in zip(ws, ws[1:]):
        if a["text"] in ("C", "c") and INT2.match(b["text"]) and b["x0"] - a["x1"] < 3:
            out[int(b["text"])] = a["x0"] - 2
    return out if len(out) >= 1 and len(out) * 2 >= len(ws) else None


def bornes_depuis_centres(centres: dict[int, float]):
    cols = sorted(centres)
    xs = [centres[c] for c in cols]
    gauche = {}
    for i, c in enumerate(cols):
        gauche[c] = (xs[i - 1] + xs[i]) / 2 if i else xs[0] - (xs[1] - xs[0]) / 2 if len(xs) > 1 else xs[0] - 25
    return gauche


def colonne(x, gauche):
    best = None
    for c in sorted(gauche, key=lambda c: gauche[c]):
        if x >= gauche[c]:
            best = c
    return best


def fusion_milliers(ws):
    """« 1 » « 537 » collés -> « 1537 »."""
    out = []
    for w in ws:
        if out and re.fullmatch(r"\d{3}(?:[.,]\d+)?", w["text"]) and re.fullmatch(r"-?\d{1,3}", out[-1]["text"]) \
                and w["x0"] - out[-1]["x1"] < 4:
            p = out[-1]
            out[-1] = {**p, "text": p["text"] + w["text"], "x1": w["x1"]}
        else:
            out.append(dict(w))
    return out


def decalage(centres, mots):
    """Décalage d qui aligne le plus de bords droits (x1 - d) sur un centre de colonne.
    Limité à 0,6 pas de colonne, car un pas entier alignerait aussi tout, une colonne plus loin."""
    xs = sorted(centres.values())
    pas = min(b - a for a, b in zip(xs, xs[1:])) if len(xs) > 1 else 40
    best, score_best = 0.0, -1
    d = -3.0
    while d <= pas * 0.6:
        score = sum(1 for w in mots if min(abs(w["x1"] - d - x) for x in xs) < 3)
        if score > score_best:
            best, score_best = d, score
        d += 0.5
    return best


def lire_page(lines, start, suite=None):
    """Valeurs d'une page. Avec une rangée de numéros, les valeurs sont alignées à droite : on
    estime, pour chaque tableau, le décalage entre le bord droit des valeurs et le centre du numéro
    de colonne (à partir de la colonne la plus à droite), puis chaque valeur va à la colonne la plus
    proche de « bord droit - décalage »."""
    vals = {}
    tableaux = []          # [(mode, repères, [(ligne, [mots])])]
    cur = None
    if suite:              # page sans en-tête : suite du tableau de la page précédente
        cur = (suite[0], suite[1], [])
        tableaux.append(cur)
    for ln in lines[start:]:
        ws = [w for w in ln["words"] if w["x1"] - w["x0"] > 0.5]   # texte caché de largeur nulle
        nr = number_row({"words": ws})
        mc = marqueurs_c({"words": ws}) if not nr else None
        if nr or mc:
            cur = ("centres", nr, []) if nr else ("gauche", mc, [])
            tableaux.append(cur)
            continue
        if cur is None:
            continue
        mode, rep, rows = cur
        debut = min(rep.values()) - (5 if mode == "centres" else 0)
        ligne = reste = None
        for i, (a, b) in enumerate(zip(ws, ws[1:])):     # repère « L 01 »
            if a["text"] == "L" and INT2.match(b["text"]) and b["x0"] - a["x1"] < 3:
                ligne, reste = int(b["text"]), ws[i + 2:]
                break
        if ligne is None:
            avant = [w for w in ws if w["x1"] <= debut]
            if avant and INT2.match(avant[-1]["text"]) and avant[-1]["x0"] > 60:
                ligne, reste = int(avant[-1]["text"]), [w for w in ws if w["x0"] > avant[-1]["x1"]]
        if not ligne or any(w["text"] in ("à", "ans") for w in reste):
            continue          # en-têtes (« 0 à 4 ans »)
        rows.append((ligne, fusion_milliers([w for w in reste if VAL.match(w["text"])])))
    for mode, rep, rows in tableaux:
        if mode == "centres":
            derniere = max(rep)
            dec = decalage(rep, [w for _, r in rows for w in r])
        for ligne, mots in rows:
            for w in mots:
                if mode == "centres":
                    x = w["x1"] - dec
                    c = min(rep, key=lambda n: abs(rep[n] - x))
                else:
                    c = colonne((w["x0"] + w["x1"]) / 2, rep)
                if c is None or (ligne, c) in vals:
                    continue
                vals[(ligne, c)] = (float(w["text"].replace(",", ".")), w["text"])
    return vals, (cur[0], cur[1]) if cur else None


CODE_SEUL = re.compile(r"\((\d{1,2}[A-Z])\)\s*$")


def code_sans_page(lines):
    """Titre terminé par « (13A) » sans le mot PAGE (page 13A des rapports 2014-2015)."""
    for i, ln in enumerate(lines[:3]):
        m = CODE_SEUL.search(" ".join(w["text"] for w in ln["words"]))
        if m:
            return m.group(1), i
    return None, None


def lire_pages(pages_lines) -> dict:
    """Parcourt les pages d'un PDF ; une page sans en-tête AS-485 continue la page précédente."""
    out = {}
    code, suite = None, None
    for lines in pages_lines:
        c, idx, _ = find_page(lines)
        if c is None:
            c, idx = code_sans_page(lines)
        if c is not None:
            code, start, init = c, idx + 1, None
        elif code is not None and suite is not None and not any(
                number_row(ln) or marqueurs_c(ln) for ln in lines):
            start, init = 0, suite    # pas de nouvel en-tête de colonnes : vraie suite
        elif code is not None:
            code, suite = None, None  # page non reconnue avec son propre tableau : on l'ignore
            continue
        else:
            continue
        vals, dernier = lire_page(lines, start, init)
        suite = dernier or suite
        for (l, col), v in vals.items():
            out.setdefault((code, l, col), v)
    return out


def _ocr_tsv(png: Path, dpi: int, x0_px: int, args: list[str], conf_min: float) -> list[dict]:
    import subprocess
    tsv = subprocess.run(["tesseract", str(png), "-", *args, "tsv"],
                         capture_output=True, text=True, check=True).stdout
    k = 72 / dpi
    out = []
    for row in tsv.splitlines()[1:]:
        f = row.split("\t")
        if len(f) < 12 or not f[11].strip() or float(f[10]) < conf_min:
            continue
        x, y, w, h = (int(v) for v in f[6:10])
        out.append({"text": f[11].strip(), "x0": (x + x0_px) * k, "x1": (x + x0_px + w) * k,
                    "top": y * k, "bottom": (y + h) * k})
    return out


def _zone_chiffres(png: Path, dpi: int, xmin_pt: float, tmp: Path, xmax_pt: float | None = None) -> list[dict]:
    """OCR des seuls chiffres à droite de xmin_pt, après effacement des traits du tableau :
    Tesseract lit mal les petits nombres encadrés (numéros de ligne 1 à 9 surtout)."""
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view
    from PIL import Image
    im = Image.open(png).convert("L")
    x0 = max(0, int(xmin_pt * dpi / 72))
    x1 = im.width if xmax_pt is None else int(xmax_pt * dpi / 72)
    a = np.array(im.crop((x0, 0, x1, im.height))).copy()
    d = a < 128
    a[:, d.mean(0) > 0.25] = 255                 # traits verticaux
    d = a < 128
    run = 60                                     # traits horizontaux : >= 60 px foncés d'affilée
    h = sliding_window_view(d, run, axis=1).all(axis=2)
    m = np.zeros_like(d)
    for j in range(run):
        m[:, j:j + h.shape[1]] |= h
    m[1:] |= m[:-1].copy()
    m[:-1] |= m[1:].copy()
    a[m] = 255
    zone = tmp / (png.stem + f"-zone{x0}.png")
    Image.fromarray(a).save(zone)
    return _ocr_tsv(zone, dpi, x0, ["--psm", "6", "-c", "tessedit_char_whitelist=0123456789.,"], 50)


def lire_pdf_ocr(path: Path, dpi: int = 300) -> dict:
    """Même lecture que lire_pdf, pour les PDF numérisés (2022-2023), via Tesseract : une passe
    sur la page entière (titres, en-têtes, libellés), puis une passe « chiffres seulement » sur la
    zone des numéros de ligne et des valeurs, qui remplace les nombres de la première passe."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-png", str(path), f"{tmp}/p"], check=True)
        pages = []
        c1_prec = None
        for png in sorted(tmp.glob("p-*.png")):
            base = _ocr_tsv(png, dpi, 0, ["--psm", "11", "-l", "eng"], 0)
            lines = group_lines(split_words(base))
            nrs = [n for n in (number_row(ln) for ln in lines) if n]
            c1 = min(min(n.values()) for n in nrs) if nrs else c1_prec
            if c1 is None:
                pages.append(lines)
                continue
            c1_prec = c1
            xmin = c1 - 40
            _, idx, _ = find_page(lines)
            haut = lines[idx]["top"] + 3 if idx is not None else -1   # garder l'en-tête « PAGE 17 »
            z = [w for w in _zone_chiffres(png, dpi, xmin, tmp) if w["top"] > haut]
            # 3e passe : colonne étroite des numéros de ligne, souvent manqués sur la zone large
            for w in _zone_chiffres(png, dpi, xmin, tmp, xmax_pt=c1 - 8):
                if w["top"] > haut and INT2.match(w["text"]) and not any(
                        min(w["x1"], u["x1"]) - max(w["x0"], u["x0"]) > 0 and
                        min(w["bottom"], u["bottom"]) - max(w["top"], u["top"]) > 0 for u in z):
                    z.append(w)

            def couvert(w):   # un nombre de la 1re passe recouvert par un nombre de la 2e
                return any(min(w["x1"], u["x1"]) - max(w["x0"], u["x0"]) > 0 and
                           min(w["bottom"], u["bottom"]) - max(w["top"], u["top"]) > 0 for u in z)
            garde = [w for w in base if w["top"] <= haut or w["x0"] < xmin
                     or not (INT2.match(w["text"]) or VAL.match(w["text"])) or not couvert(w)]
            pages.append(group_lines(split_words(garde + z)))
        return lire_pages(pages)


def lire_pdf(path: Path) -> dict:
    with pdfplumber.open(path) as pdf:
        return lire_pages([group_lines(split_words(p.extract_words(y_tolerance=1))) for p in pdf.pages])


if __name__ == "__main__":
    for f in sys.argv[1:]:
        v = lire_pdf(Path(f))
        print(f, etab_du_fichier(Path(f)), len(v))
        for k in sorted(v)[:40]:
            print("  ", k, v[k])
