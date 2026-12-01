#!/usr/bin/env python3
"""Corrige les titres de tableaux et en-têtes de colonnes du gabarit 2023-2025 d'après l'OCR des PDF.

L'extraction des PDF (build_gabarits.py) a mêlé au titre du premier tableau, ou au début des en-têtes de
colonnes, des morceaux du titre de la page imprimé sur plusieurs colonnes (« Répartition des usagers
desservis Lieu de résidence… », « travail selon la Atelier de travail- DITSA… »). Les bons libellés sont
repris de AS485/OCR_Formulaires/2024-2025-example.md (OCR Mistral, signalé par Samuel le 2026-12-01).

Modifie explorer/gabarits/2023-2025.json en place (comme les corrections OCR de la PR #10) : relancer
build_gabarits.py écraserait ces corrections. Relancer ensuite build_equivalences.py et build_site.py.

Usage :
    python3 explorer/corriger_gabarits_2023_2025.py
"""
from __future__ import annotations

import json
from pathlib import Path

FICHIER = Path(__file__).resolve().parent / "gabarits" / "2023-2025.json"

# (page, indice du bloc) : titre du tableau, tel qu'imprimé dans le formulaire (OCR)
TITRES = {
    ("9", 0): "Services d'adaptation et de réadaptation à la personne-DITSA (s-c/a 8050)",
    ("10", 0): "Lieu de résidence des usagers DITSA desservis",
    ("11", 0): "Ressources résidentielles - Assistance résidentielle continue-DI (s-c/a 7041)",
    ("11", 3): "Ressources résidentielles avec allocations pour assistance résidentielle continue-TSA (s-c/a 7051)",
    ("11", 4): "Ressources résidentielles - Assistance résidentielle continue-DITSA (s-c/a 7041)",
    ("11", 5): "Ressources résidentielles avec allocations pour assistance résidentielle continue-DITSA (s-c/a 7051)",
    ("12", 0): "Déficience intellectuelle",
    ("13", 0): "Atelier de travail - DITSA (s-c/a 7011)",
    ("13", 1): "Support des stages individuels - DITSA (s-c/a 7024)",
    ("13", 2): "Support des plateaux de travail - DITSA (s-c/a 7025)",
    ("13-1", 0): "Atelier de travail - DI (s-c/a 7011)",
    ("13-2", 0): "Atelier de travail - TSA (s-c/a 7011)",
    ("13-2", 1): "Support des stages individuels - TSA (s-c/a 7024)",
    ("14", 0): "Région sociosanitaire de provenance",
    ("15", 0): "Région sociosanitaire de provenance",
    ("16", 0): "Par type de déficience : reçues",
    ("16", 1): "Par type de déficience : reçues dont les services ont débuté",
    ("16", 2): "Par type de déficience : fermées",
    ("17", 0): "Déficience intellectuelle (DI)",
    ("18", 0): "Services d'adaptation et de réadaptation en contexte d'intégration communautaire (s-c/a 7001)",
    ("19", 0): "Services d'adaptation et de réadaptation en contexte d'intégration communautaire (s-c/a 7001)",
    ("23", 0): "Déficience (usagers différents)",
    ("23", 1): "Clientèle historique : type de résidence (nombre de clients)",
}

# en-têtes de colonnes : morceau du titre de la page à retirer au début
PREFIXES = {
    ("12", 0): ["- DITSA ", "(s-c/a 7001) "],
    ("14", 0): ["des services ", "d'intégration au ", "travail selon la ", "provenance régionale ", "et le s-c/a "],
    ("15", 0): ["en ", "adaptation/réadaptation ", "à la personne ", "selon la provenance ", "régionale ", "et le s-c/a "],
}


def main():
    g = json.loads(FICHIER.read_text(encoding="utf-8"))
    n = 0
    for (page, i), titre in TITRES.items():
        b = g["pages"][page]["blocs"][i]
        if b.get("titre") != titre:
            b["titre"] = titre
            n += 1
    for (page, i), prefixes in PREFIXES.items():
        b = g["pages"][page]["blocs"][i]
        for c, lab in b["colonnes"].items():
            for p in prefixes:
                if lab and lab.startswith(p):
                    b["colonnes"][c] = lab[len(p):]
                    n += 1
                    break
    for c, lab in g["pages"]["14"]["blocs"][0]["colonnes"].items():   # « travail- DITSA » -> « travail-DITSA »
        if lab and "- DITSA" in lab:
            g["pages"]["14"]["blocs"][0]["colonnes"][c] = lab.replace("- DITSA", "-DITSA")
            n += 1
    FICHIER.write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{n} libellés corrigés dans {FICHIER.name}")


if __name__ == "__main__":
    main()
