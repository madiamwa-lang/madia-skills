#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DOCX -> PDF via LibreOffice headless (polices intégrées).

Usage :
  python3 convertir_pdf.py sortie/....docx [-d DOSSIER_SORTIE] [--individuels]

--individuels convertit aussi chaque DOCX du dossier `individuels/` voisin.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

BINAIRE_CHOICES = ["soffice", "libreoffice"]


def trouver_binaire() -> str:
    import shutil
    for b in BINAIRE_CHOICES:
        p = shutil.which(b)
        if p:
            return p
    sys.exit("LibreOffice introuvable (soffice/libreoffice). Installez-le : "
             "sudo apt install libreoffice")


def convertir(docx: Path, dossier_cible: Path) -> Path:
    binaire = trouver_binaire()
    cmd = [
        binaire, "--headless", "--convert-to", "pdf:writer_pdf_Export",
        "--outdir", str(dossier_cible), str(docx),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    pdf = dossier_cible / (docx.stem + ".pdf")
    if not pdf.exists():
        sys.exit(f"Conversion échouée pour {docx} :\n{res.stdout}\n{res.stderr}")
    return pdf


def main():
    ap = argparse.ArgumentParser(description="Convertit les ordres DOCX en PDF.")
    ap.add_argument("docx", type=Path)
    ap.add_argument("-d", "--outdir", type=Path, default=None,
                    help="Dossier de sortie (défaut : celui du DOCX)")
    ap.add_argument("--individuels", action="store_true",
                    help="Convertit aussi individuels/*.docx")
    args = ap.parse_args()

    dossier = args.outdir or args.docx.parent
    pdf = convertir(args.docx, dossier)
    print(f"PDF écrit : {pdf}")

    if args.individuels:
        dossier_ind = args.docx.parent / "individuels"
        for doc in sorted(dossier_ind.glob("*.docx")):
            if doc.stem.endswith("_Fiches-decharge"):
                continue
            print(f"PDF écrit : {convertir(doc, dossier_ind)}")


if __name__ == "__main__":
    main()
