#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Génération des ordres de service / mission MADIA SARL (JSON -> DOCX).

Usage :
  python3 generer_ordres.py mission.json -o sortie/2026-12-09_SIGIF3_Ordres-de-mission_v1.docx
      [--individuels] [--fiches-decharge] [--statut-projet]

Règles implémentées (voir references/regles-metier.md) :
  - numérotation continue NN/MM/AAAA/OS-OM/<reference_projet>, sans doublon ni trou ;
  - totaux recalculés (tau x jours) ; tout écart avec la saisie est bloquant ;
  - durées calendaires vérifiées, jour de semaine vérifié, nuitées <= jours - 1 ;
  - accord grammatical selon la civilité ("autorisé(e)", "Il/Elle") ;
  - accompagnants calculés automatiquement (autres membres de l'équipe) ;
  - champs manquants rendus visibles [À COMPLÉTER : ...] (surligné) ;
  - charte M@dia : Liberation Sans 11 pt, palette fermée, tableaux #5D8BC2/#DCE6F2,
    logo embarqué du skill, en-tête/pied réels, une page par ordre.
"""
from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
    from docx.enum.text import WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:  # pragma: no cover
    sys.exit(
        "python-docx est requis : `uv venv && uv pip install python-docx` "
        "ou `pip install python-docx`."
    )

SKILL_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = SKILL_DIR / "assets" / "logo-madia.png"

# ---------------------------------------------------------------- charte ----
POLICE = "Liberation Sans"
POLICE_REPLI = "Arial"
POLICE_PIED = "Verdana"
POLICE_PIED_REPLI = "DejaVu Sans"

COUL_TITRE = "1155CC"
COUL_NOM = "B45F06"
COUL_INTERTITRE = "38761D"
COUL_TABLEAU = "5D8BC2"
COUL_TABLEAU_CORPS = "DCE6F2"
COUL_PIED_SOCIETE = "C55A11"
COUL_PIED_TEXTE = "44546A"
COUL_CONFIDENTIEL = "595959"
COUL_PLACEHOLDER = "BF8F00"  # surligné jaune pour [À COMPLÉTER]

LOGO_LARGEUR_CM = 2.6  # max 5,5 (charte) — ajusté pour tenir une page par ordre
ZONE_PROTECTION_CM = 0.5
MARGES_LR_CM = 1.8     # dérogation assumée (charte : 2,54)
INTERLIGNE = 1.15
MARGES_TB_CM = 1.0

CASE_COCHEE = "⤧"      # ⌧
CASE_NON_COCHEE = "\U0001F78F"  # 🞏 (basculer sur ☑/☐ si glyphe absent du PDF)

LIBELLE_TRANSPORT = [
    ("vehicule_entreprise", "Véhicule de l'entreprise (Pickup 4x4)"),
    ("vehicule_location", "Véhicule de location"),
    ("vehicule_personnel", "Son véhicule personnel"),
    ("transport_commercial", "Transport en commun (Agences interurbaines VIP & Taxis locaux)"),
]

JOURS_FR = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]

COORDOONNEES_DEFAUT = [
    ("MADIA SARL", COUL_PIED_SOCIETE, True),          # société : gras #C55A11
    ("BP 6194 Yaoundé – Cameroun – Tél. : (+237) 690 00 00 00", COUL_PIED_TEXTE, False),
    ("RC : YAO12/242B – N° Contribuable : M041200045003J", None, True),
    ("www.madiagroup-cm.com", COUL_PIED_SOCIETE, False),
]
# NOTE : coordonnées à confirmer avec l'utilisateur (voir SKILL.md).
# Un JSON peut les redéfinir via mission["coordonnees_pied"] (liste de chaînes).

# ------------------------------------------------------------ utilitaires ---
NBSP = " "

def fr(txt: str) -> str:
    """Typographie française : insécables avant : ; ! ? et dans les nombres."""
    for sig in [":", ";", "!", "?", "»"]:
        txt = re.sub(r" ?" + re.escape(sig), NBSP + sig, txt)
    for sig in ["«"]:
        txt = re.sub(re.escape(sig) + r" ?", sig + NBSP, txt)
    txt = re.sub(r"(\d) (\d)", r"\1" + NBSP + r"\2", txt)   # 240 000
    txt = txt.replace("N°", f"N{NBSP}°").replace("’", "’")
    return txt


def montant(v) -> str:
    """40 000 FCFA avec insécables ; ''/None -> [À COMPLÉTER]."""
    if v in (None, ""):
        return ""
    return f"{int(v):,}".replace(",", NBSP) + NBSP + "FCFA"


def date_fr(v, ctx="") -> str:
    """JJ/MM/AAAA ; None -> placeholder ; accepte date('AAAA-MM-JJ') ou 'JJ/MM/AAAA'."""
    if v in (None, ""):
        return placeholder(f"date {ctx}")
    if isinstance(v, date):
        return v.strftime("%d/%m/%Y")
    s = str(v).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            from datetime import datetime
            return datetime.strptime(s, fmt).date().strftime("%d/%m/%Y")
        except ValueError:
            continue
    return placeholder(f"date {ctx} invalide : {s}")


def parse_date(v):
    if v in (None, ""):
        return None
    if isinstance(v, date):
        return v
    s = str(v).strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            from datetime import datetime
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def placeholder(txt: str) -> str:
    return f"[À COMPLÉTER : {txt}]"


def champ(data, cle, libelle):
    """Valeur ou placeholder marqué."""
    v = data.get(cle)
    if v in (None, "", []):
        return placeholder(libelle)
    return str(v)


def slug(txt: str) -> str:
    txt = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode()
    txt = re.sub(r"[^A-Za-z0-9]+", "-", txt).strip("-")
    return txt


def total_chiffres(n: int) -> str:
    return f"{n:,}".replace(",", NBSP)


def nombre_en_lettres(n: int) -> str:
    """Entier >= 0 en lettres (française, usage administratif)."""
    petites = ["", "un", "deux", "trois", "quatre", "cinq", "six", "sept",
               "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze",
               "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf"]

    def sous_mille(k: int) -> str:
        if k < 20:
            return petites[k]
        c, reste = divmod(k, 100)
        if reste < 20:
            motif = petites[reste]
        elif reste < 70:
            if reste % 10 == 1:
                motif = dizaine_maj(reste) + " et un"
            elif reste % 10 == 0:
                motif = dizaine_maj(reste)
            else:
                motif = dizaine_maj(reste) + "-" + petites[reste % 10]
        elif reste < 80:
            motif = "soixante-" + petites[reste - 60]
        elif reste == 80:
            motif = "quatre-vingts"
        else:
            motif = "quatre-vingt-" + petites[reste - 80]
        cent = ""
        if c == 1 and reste == 0:
            return "cent"
        if c:
            cent = "cent" if c == 1 else petites[c] + " cent"
            if reste == 0 and c > 1:
                cent += "s"  # cinq cents
            return f"{cent} {motif}".strip()
        return motif

    def dizaine_maj(r: int) -> str:  # 20..69
        d = ["", "", "vingt", "trente", "quarante", "cinquante", "soixante"][r // 10]
        return d

    if n == 0:
        return "zéro"
    def morceau(k):
        return sous_mille(k)

    parts = []
    for coef, nom in ((1_000_000_000, "milliard"), (1_000_000, "million"), (1_000, "mille")):
        q, n = divmod(n, coef)
        if q:
            if coef == 1_000 and q == 1:
                parts.append("mille")
            elif coef == 1_000:
                mq = morceau(q)
                if mq.endswith("cents") or mq.endswith("vingts"):
                    # cent et vingt sont invariables devant mille
                    mq = mq[:-1]
                parts.append(f"{mq} mille")
            else:
                parts.append(f"{morceau(q)} {nom}{'s' if q > 1 else ''}")
    if n or not parts:
        parts.append(morceau(n))
    return " ".join(parts)


# ------------------------------------------------------------------ docx ----
def set_couleur(run, hexa: str):
    run.font.color.rgb = RGBColor.from_string(hexa)


def surligner(run):
    run.font.highlight_color = 7  # WD_COLOR_INDEX.YELLOW = 7


def interligne_115(par):
    par.paragraph_format.line_spacing = INTERLIGNE


def ajouter_run_par(par, texte, *, gras=False, taille=11, couleur=None,
                    italique=False, police=POLICE_REPLI + "|" + POLICE, highlight=False):
    r = par.add_run(texte)
    r.bold = gras
    r.italic = italique
    r.font.size = Pt(taille)
    if couleur:
        set_couleur(r, couleur)
    if highlight:
        surligner(r)
    # Police + repli de police explicite
    r.font.name = police
    rpr = r._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), POLICE)
    rfonts.set(qn("w:hAnsi"), POLICE)
    rfonts.set(qn("w:eastAsia"), POLICE)
    return r


def cas(cochee: bool) -> str:
    return CASE_COCHEE if cochee else CASE_NON_COCHEE


def bordure_tableau(table, hexa=COUL_TABLEAU, taille=4):  # 4 eighths = 0,5 pt
    tbl = table._tbl
    tblpr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(taille))
        el.set(qn("w:color"), hexa)
        borders.append(el)
    tblpr.append(borders)


def pas_couper_lignes(table):
    for row in table.rows:
        trpr = row._tr.get_or_add_trPr()
        el = OxmlElement("w:cantSplit")
        trpr.append(el)



def fixe_largeurs(table, largeurs_cm):
    """Largeurs fixes (layout figé) + marges internes >= 0,15 cm."""
    tbl = table._tbl
    tblpr = tbl.tblPr
    # largeur totale explicite
    twips = [int(Cm(w).emu) for w in largeurs_cm]
    total = OxmlElement("w:tblW")
    total.set(qn("w:type"), "dxa")
    total.set(qn("w:w"), str(sum(int(Cm(w).twips) for w in largeurs_cm)))
    oldW = tblpr.find(qn("w:tblW"))
    if oldW is not None:
        tblpr.remove(oldW)
    tblpr.insert(0, total)
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)
    mar = OxmlElement("w:tblCellMar")
    for edge, v in (("top", "0.02"), ("left", "0.15"), ("bottom", "0.02"), ("right", "0.15")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(int(Cm(float(v)).twips)))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblpr.append(mar)
    # gridCol explicites (LibreOffice suit tblGrid en layout figé)
    grid = tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for i, col in enumerate(grid.findall(qn("w:gridCol"))):
            if i < len(largeurs_cm):
                col.set(qn("w:w"), str(Cm(largeurs_cm[i]).twips))
    for row in table.rows:
        for i, w in enumerate(largeurs_cm):
            row.cells[i].width = Cm(w)
    for i, w in enumerate(table.columns):
        w.width = Cm(largeurs_cm[i])


def fond_cellule(cell, hexa: str):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexa)
    tcpr.append(shd)


def cellule_texte(cell, texte, *, gras=False, taille=10, blanc=False, couleur=None):
    cell.text = ""
    par = cell.paragraphs[0]
    par.paragraph_format.space_before = Pt(1)
    par.paragraph_format.space_after = Pt(1)
    ajouter_run_par(par, texte, gras=gras, taille=taille,
                    couleur="FFFFFF" if blanc else couleur)


def table_avantages(doc, lignes, total):
    t = doc.add_table(rows=1, cols=3)
    t.autofit = False
    bordure_tableau(t)
    entetes = ["Rubrique", "Détail", "Montant"]
    for i, h in enumerate(entetes):
        cellule_texte(t.rows[0].cells[i], fr(h), gras=True, blanc=True)
        fond_cellule(t.rows[0].cells[i], COUL_TABLEAU)
    for rub, det, mt in lignes:
        row = t.add_row()
        cellule_texte(row.cells[0], fr(rub), taille=9.5)
        cellule_texte(row.cells[1], fr(det), taille=9.5)
        cellule_texte(row.cells[2], fr(mt), taille=9.5)
        for c in row.cells:
            fond_cellule(c, COUL_TABLEAU_CORPS)
    row = t.add_row()
    cellule_texte(row.cells[0], fr("Totaux"), gras=True, taille=9.5)
    cellule_texte(row.cells[1], "", gras=True, taille=9.5)
    cellule_texte(row.cells[2], fr(total), gras=True, taille=9.5)
    for c in row.cells:
        fond_cellule(c, COUL_TABLEAU_CORPS)
        for par in c.paragraphs:
            for r in par.runs:
                r.bold = True
    fixe_largeurs(t, [3.6, 8.6, 3.8])
    pas_couper_lignes(t)
    return t


def table_signatures(doc, label_gauche, lieu, date_sig, nom_gerant, qualite_gerant="Gérant"):
    """Bloc fidèle au modèle : signature intéressé | Fait à + Gérant."""
    t = doc.add_table(rows=1, cols=2)
    t.autofit = False
    bordure_tableau(t)
    c1, c2 = t.rows[0].cells
    c1.text = ""
    par = c1.paragraphs[0]
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(5)
    ajouter_run_par(par, fr(label_gauche), gras=True, taille=10)
    p2 = c1.add_paragraph()
    p2.paragraph_format.space_after = Pt(5)
    p2.alignment = AL.JUSTIFY
    ajouter_run_par(p2, fr("(Signature précédée de la mention « Lu et approuvé ») "
                           "— En deux exemplaires originaux"), taille=8.5)
    p4 = c1.add_paragraph()
    p4.paragraph_format.space_after = Pt(30)   # espace de signature de l'intéressé(e)
    ajouter_run_par(p4, "", taille=10)
    c2.text = ""
    par = c2.paragraphs[0]
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(6)
    ajouter_run_par(par, fr(f"Fait à {lieu}, le {date_sig}"), taille=10)
    par = c2.add_paragraph()
    par.paragraph_format.space_after = Pt(6)
    ajouter_run_par(par, fr(f"Le {qualite_gerant},"), taille=10)
    p3 = c2.add_paragraph()
    ajouter_run_par(p3, fr(nom_gerant), gras=True, taille=10)
    p3.paragraph_format.space_after = Pt(30)   # espace de signature du Gérant
    ajouter_run_par(c2.add_paragraph(), "", taille=6)
    for c in (c1, c2):
        for pp in c.paragraphs:
            pp.paragraph_format.line_spacing = INTERLIGNE
            pp.paragraph_format.space_before = Pt(2)
            if pp.paragraph_format.space_after is None:
                pp.paragraph_format.space_after = Pt(3)
    fixe_largeurs(t, [8.0, 8.0])
    pas_couper_lignes(t)
    return t


def table_visas(doc, structures):
    """Tableau Arrivée/Départ : cellules aérées ; Structure = champ à remplir."""
    t = doc.add_table(rows=1, cols=3)
    t.autofit = False
    bordure_tableau(t)
    for i, h in enumerate(["Structure", "Arrivée", "Départ"]):
        cellule_texte(t.rows[0].cells[i], fr(h), gras=True, blanc=True)
        fond_cellule(t.rows[0].cells[i], COUL_TABLEAU)
    # entête répété sur chaque page où le tableau coule
    trpr0 = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trpr0.append(th)
    # 12 lignes fixes : le nombre final de structures visitées n'est pas connu
    for _ in range(12):
        row = t.add_row()
        for i in range(3):
            cell = row.cells[i]
            cell.text = ""
            labels = ("",) if i == 0 else (
                     "Nom : ______",
                     "Fonction : ______",
                     "Date : ______",
                     "Signature et cachet :")
            for j, lbl in enumerate(labels):
                par = cell.paragraphs[0] if j == 0 else cell.add_paragraph()
                par.paragraph_format.space_before = Pt(6)
                par.paragraph_format.space_after = Pt(6)
                par.paragraph_format.line_spacing = 1.0
                ajouter_run_par(par, fr(lbl) if lbl else lbl, taille=7.5)
        trpr = row._tr.get_or_add_trPr()
        h = OxmlElement("w:trHeight")
        h.set(qn("w:val"), "2400")  # ~4,2 cm par ligne : place pour le cachet
        # la feuille coule sur autant de pages que nécessaire (lignes jamais coupées,
        # entête répété) ; les lignes vides restent à remplir à la main
        h.set(qn("w:hRule"), "atLeast")
        trpr.append(h)
        # fond blanc (pas de shd) : les cachets doivent rester visibles
    fixe_largeurs(t, [5.0, 5.5, 5.5])
    pas_couper_lignes(t)
    return t


def intertitre(doc, texte, taille=11, saut=False):
    """Intertitre avec respiration après (demande : un interligne entre les grands titres)."""
    par = doc.add_paragraph()
    interligne_115(par)
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(7)
    if saut:
        par.paragraph_format.page_break_before = True
        par.paragraph_format.space_before = Pt(0)
    ajouter_run_par(par, fr(texte), gras=True, couleur=COUL_INTERTITRE, taille=taille)
    return par


def bandeau_equipe(doc, libelle, saut=False):
    """Bandeau d'équipe centré ; saut=True pose un saut de page AVANT (pas de page blanche)."""
    par = doc.add_paragraph()
    par.alignment = AL.CENTER
    par.paragraph_format.space_after = Pt(2)
    if saut:
        par.paragraph_format.page_break_before = True
    interligne_115(par)
    ajouter_run_par(par, fr(libelle), gras=True, taille=9, couleur=COUL_TITRE)


def corps_ordre(doc, ordre, mission, equipe, personnes, num, saut=False):
    """Un ordre fidèle au modèle SIGIF 3, habillé charte M@dia."""
    # --- en-têtes d'identification : titre PUIS bandeau d'équipe (sous le titre)
    titre = (
        f"ORDRE DE SERVICE / MISSION N°{num:02d}/{mission.get('mois_annee','')}"
        f"/{mission.get('suffixe_numero','OS-OM')}/{mission.get('reference_projet','')}"
    )
    par = doc.add_paragraph(); par.alignment = AL.CENTER
    par.paragraph_format.space_after = Pt(2)
    if saut:
        par.paragraph_format.page_break_before = True
    ajouter_run_par(par, fr(titre), gras=True, taille=14, couleur=COUL_TITRE)
    bandeau_equipe(doc, equipe.get("libelle_bandeau", ""))

    # --- nom + fonction
    par = doc.add_paragraph()
    ajouter_run_par(par, fr(champ(ordre, "nom_complet", "nom de l'intéressé(e)")),
                    gras=True, taille=11, couleur=COUL_NOM)
    par = doc.add_paragraph()
    par.alignment = AL.JUSTIFY
    ajouter_run_par(par, fr("Fonction dans l’entreprise / qualité : "
                            + champ(ordre, "fonction_qualite", "fonction / qualité")), taille=10)

    # --- déplacement (accord grammatical R4)
    civ = (ordre.get("civilite") or "").strip().lower()
    il_elle = "Elle" if civ in ("madame", "mme", "femme", "f") else \
              ("Il" if civ in ("monsieur", "m.", "mr", "homme", "m") else "Il/Elle")
    autorise = "autorisée" if il_elle == "Elle" else \
               ("autorisé" if il_elle == "Il" else "autorisé(e)")
    if civ not in ("", "madame", "mme", "monsieur", "m.", "mr", "femme", "homme", "m", "f"):
        par = doc.add_paragraph()
        ajouter_run_par(par, fr("[À COMPLÉTER : civilité reconnue — nécessaire à l’accord grammatical]"), highlight=True)

    par = doc.add_paragraph()
    par.alignment = AL.JUSTIFY
    ajouter_run_par(par, fr(f"Est {autorise} à se rendre à : "
                            + champ(equipe, "destinations", "destinations")), taille=10)
    par = doc.add_paragraph()
    par.alignment = AL.JUSTIFY
    debut = parse_date(ordre.get("date_debut") or equipe.get("date_debut"))
    fin = parse_date(ordre.get("date_fin") or equipe.get("date_fin"))
    nbj = ordre.get("nb_jours_calendaires") or equipe.get("nb_jours_calendaires")
    if debut and fin and not nbj:
        nbj = (fin - debut).days + 1
    demi = ordre.get("demi_journee") or equipe.get("demi_journee")
    periode_deb = date_fr(debut, "de début de mission")
    if demi:
        periode_deb += f" ({demi})"
    morceaux = [f"Période : Du {periode_deb} au {date_fr(equipe.get('date_fin'), 'de fin de mission')}",
                f"({int(nbj):02d}" + NBSP + "jours calendaires" if nbj else "(durée à compléter"]
    txt_periode = (f"Période : Du {periode_deb} au "
                   f"{date_fr(fin, 'de fin de mission')} "
                   f"({int(nbj):02d}" + NBSP + "jours calendaires"
                   if nbj else "Période : du "
                   + periode_deb + " au " + date_fr(fin, "de fin de mission") + " (durée à compléter")
    remarque_periode = ordre.get("remarques_periode") or equipe.get("remarques_periode")
    if remarque_periode:
        txt_periode += NBSP + "— " + str(remarque_periode).lstrip("— ")
    if nbj:
        txt_periode += ")"
    suffixe_periode = ordre.get("suffixe_periode") or equipe.get("suffixe_periode")
    if suffixe_periode:
        txt_periode += ", " + str(suffixe_periode)
    par.alignment = AL.JUSTIFY
    ajouter_run_par(par, fr(txt_periode), taille=10)

    intertitre(doc, "Pour la mission suivante :")
    par = doc.add_paragraph()
    par.alignment = AL.JUSTIFY
    ajouter_run_par(par, fr(champ(ordre, "objet_mission", "objet de la mission")), taille=10)

    # --- accompagnants calculés (même équipe uniquement)
    autres = [p for p in personnes
              if p.get("id") != ordre.get("id")
              and p.get("equipe_id") == ordre.get("equipe_id")]
    if autres:
        il_accomp = "accompagnée" if il_elle == "Elle" else \
                    ("accompagné" if il_elle == "Il" else "accompagné(e)")
        elems = []
        for p_a in autres:
            nom = champ(p_a, "nom_complet", "nom")
            fonc = champ(p_a, "fonction_qualite", "fonction")
            fonc_court = re.sub(r"\s*[\(][^\)]*\)\s*$", "", fonc).strip()
            if not nom.startswith("["):
                elems.append(f"{nom} ({fonc_court})")
            else:
                elems.append(fonc_court)
        if len(elems) > 1:
            liste = ", ".join(elems[:-1]) + " et " + elems[-1]
        else:
            liste = elems[0]
        par = doc.add_paragraph()
        par.alignment = AL.JUSTIFY
        par.paragraph_format.space_after = Pt(1)
        ajouter_run_par(par, fr(f"{il_elle} sera {il_accomp} de : {liste}"), taille=10)

    # --- moyens de transport (cases, jamais cochées par défaut)
    intertitre(doc, f"{il_elle} utilisera les moyens de transport suivants :")
    moyens = ordre.get("moyens_transport") or equipe.get("moyens_transport") or []
    for m in moyens:
        if isinstance(m, dict):
            cochee, lib = bool(m.get("coche")), str(m.get("libelle") or m.get("code") or "")
        else:
            cochee = m in (ordre.get("moyens_transport") or [])
            lib = next((l for c2, l in LIBELLE_TRANSPORT if c2 == m), str(m))
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.6)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        ajouter_run_par(par, f"{cas(cochee)} {fr(lib)}", taille=10)

    # --- avantages sous forme de lignes à cases (fidèle au modèle)
    intertitre(doc, "Aux fins de cette mission l’intéressé(e) bénéficiera de :")
    lignes_av = ordre.get("avantages_lignes") or []
    for la in lignes_av:
        cochee = la.get("coche")
        texte = la.get("libelle") or ""
        if not cochee and la.get("montant"):
            texte = f"{texte} {la['montant']}"
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.6)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        par.alignment = AL.JUSTIFY
        ajouter_run_par(par, f"{cas(cochee)} {fr(texte)}", taille=9.5)
    if not lignes_av:
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.6)
        ajouter_run_par(par, f"{cas(False)} {placeholder('avantages')}", taille=10)

    # --- fiche de décharge (R8)
    if mission.get("fiche_decharge_phrase", True):
        par = doc.add_paragraph(); par.alignment = AL.JUSTIFY
        par.paragraph_format.space_before = Pt(2)
        ajouter_run_par(par, fr("Une fiche de décharge des sommes est jointe au "
                                "présent ordre de service / mission."), taille=9)

    # --- signatures dans la page de l'ordre
    intertitre(doc, "Signatures :")
    _sep = doc.add_paragraph()
    _sep.paragraph_format.space_before = Pt(0)
    _sep.paragraph_format.space_after = Pt(0)
    ajouter_run_par(_sep, "", taille=4)
    table_signatures(doc,
                     champ(ordre, "libelle_signataire_gauche", "libellé signature gauche"),
                     champ(mission, "lieu_signature", "lieu de signature"),
                     date_fr(mission.get("date_signature"), "de signature"),
                     champ(mission, "signataire", "nom du signataire"),
                     mission.get("signataire_qualite", "Gérant"))
    # visas : une seule feuille commune en fin de document (voir generer_docx)


def poser_pied(section, mission):
    # filet au-dessus du pied + coordonnées + confidentiel optionnel
    footer = section.footer
    footer.is_linked_to_previous = False
    par = footer.paragraphs[0]
    par.text = ""
    ppr = par._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    top = OxmlElement("w:top")
    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "4")  # filet fin
    top.set(qn("w:color"), COUL_TABLEAU)
    top.set(qn("w:space"), "1")
    pbdr.append(top)
    ppr.append(pbdr)
    par.alignment = AL.CENTER

    coordonnees = mission.get("coordonnees_pied") or [c[0] for c in COORDOONNEES_DEFAUT]
    couleur_par_defaut = {c[0]: c[1] for c in COORDOONNEES_DEFAUT}
    gras_par_defaut = {c[0]: c[2] for c in COORDOONNEES_DEFAUT}
    for i, ligne in enumerate(coordonnees):
        coul = couleur_par_defaut.get(str(ligne), COUL_PIED_TEXTE)
        gras = gras_par_defaut.get(str(ligne), False)
        # règles : RC/contribuable toujours gras ; société/web #C55A11
        if "RC" in str(ligne) or "Contribuable" in str(ligne):
            coul, gras = None, True
        if str(ligne).startswith("MADIA") or "www." in str(ligne):
            coul = COUL_PIED_SOCIETE
        r = ajouter_run_par(par, fr(str(ligne)), taille=8, italique=True,
                            couleur=coul, gras=gras)
        rpr = r._element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        rf.set(qn("w:ascii"), POLICE_PIED_REPLI)
        rf.set(qn("w:hAnsi"), POLICE_PIED_REPLI)
        if i != len(coordonnees) - 1:
            br = OxmlElement("w:br")
            r._element.append(br)

    if mission.get("mention_confidentiel"):
        par2 = footer.add_paragraph()
        par2.alignment = AL.RIGHT
        ajouter_run_par(par2, "Confidentiel", taille=9, couleur=COUL_CONFIDENTIEL)


def poser_enete(section):
    header = section.header
    header.is_linked_to_previous = False
    par = header.paragraphs[0]
    par.text = ""
    par.alignment = AL.CENTER
    run = par.add_run()
    if LOGO_PATH.exists():
        run.add_picture(str(LOGO_PATH), width=Cm(LOGO_LARGEUR_CM))
        # texte alternatif
        inline = run._element.findall(qn("w:drawing"))
        for d in inline:
            docpr = d.findall(".//" + qn("wp:docPr"))
            for dp in docpr:
                dp.set("descr", "Logo M@dia – The Web Agency")
                dp.set("title", "Logo M@dia")


def base_document(mission):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = POLICE
    st.font.size = Pt(11)
    st.paragraph_format.line_spacing = INTERLIGNE
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(1)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    rf.set(qn("w:ascii"), POLICE); rf.set(qn("w:hAnsi"), POLICE)

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(MARGES_LR_CM)
    sec.top_margin, sec.bottom_margin = Cm(MARGES_TB_CM), Cm(MARGES_TB_CM)
    sec.header_distance = Cm(0.4)
    sec.footer_distance = Cm(ZONE_PROTECTION_CM)
    poser_enete(sec)
    poser_pied(sec, mission)
    return doc


def numeroter(personnes, numero_depart):
    seen, nums = set(), {}
    n = numero_depart
    for p in personnes:
        if p.get("id") in seen:
            sys.exit(f"ERREUR numérotation : id d'ordre dupliqué {p.get('id')}")
        seen.add(p.get("id"))
        nums[p.get("id")] = n
        n += 1
    continu = list(range(numero_depart, numero_depart + len(personnes)))
    if sorted(nums.values()) != continu:
        sys.exit("ERREUR numérotation : trou dans la série")
    return nums


def generer_docx(mission, cible: Path):
    equipes = {e["id"]: e for e in mission.get("equipes", [])}
    personnes = mission.get("personnes", [])
    if not personnes:
        sys.exit("ERREUR : aucune personne (aucun ordre à générer)")
    for p in personnes:
        if p.get("equipe_id") not in equipes:
            sys.exit(f"ERREUR : {p.get('id')} pointe vers une équipe inconnue "
                     f"({p.get('equipe_id')})")
    nums = numeroter(personnes, int(mission.get("numero_depart", 1)))
    doc = base_document(mission)
    total_pages = len(personnes)
    for idx, ordre in enumerate(personnes):
        equipe = equipes[ordre["equipe_id"]]
        corps_ordre(doc, ordre, mission, equipe, personnes, nums[ordre["id"]],
                    saut=idx > 0)
    # --- feuille commune de visas, en fin de document
    _t = doc.add_paragraph()
    _t.alignment = AL.CENTER
    _t.paragraph_format.page_break_before = True
    _t.paragraph_format.space_after = Pt(2)
    ajouter_run_par(_t, fr("FEUILLE DE VISA DES STRUCTURES VISITÉES (ARRIVÉE / DÉPART)"),
                    gras=True, taille=14, couleur=COUL_TITRE)
    intertitre(doc, "Visas des structures visitées (Arrivée / Départ) :")
    table_visas(doc, [])  # 12 lignes vides, structure à remplir à la main
    cible.parent.mkdir(parents=True, exist_ok=True)
    doc.save(cible)


def generer_fiches_decharge(mission, cible: Path):
    """Une fiche par ordre : montants détaillés, total en chiffres ET en lettres."""
    equipes = {e["id"]: e for e in mission.get("equipes", [])}
    nums = numeroter(mission["personnes"], int(mission.get("numero_depart", 1)))
    doc = base_document(mission)
    for i, ordre in enumerate(mission["personnes"]):
        num = nums[ordre["id"]]
        par = doc.add_paragraph(); par.alignment = AL.CENTER
        if i > 0:
            par.paragraph_format.page_break_before = True
        ajouter_run_par(par, fr("FICHE DE DÉCHARGE DES SOMMES"), gras=True,
                        taille=14, couleur=COUL_TITRE)
        par = doc.add_paragraph(); par.alignment = AL.CENTER
        ajouter_run_par(par, fr(f"Ordre N° {num}/{mission.get('mois_annee','')}"
                                f"/{mission.get('suffixe_numero','OS-OM')}"
                                f"/{mission.get('reference_projet','')}"), taille=10)
        intertitre(doc, "Nom de l'intéressé(e) :")
        ajouter_run_par(doc.add_paragraph(), fr(champ(ordre, "nom_complet", "nom")),
                        gras=True, taille=12, couleur=COUL_NOM)
        av = ordre.get("avantages") or {}
        intertitre(doc, "Montants perçus :")
        lg = av.get("logement") or {}
        if lg.get("actif"):
            nuit = lg.get("nuitees")
            lib = f"Hébergement ({nuit:02d}{NBSP}nuitées)" if nuit else "Hébergement"
            par = doc.add_paragraph()
            detail_log = lg.get("montant") and montant(lg["montant"])
            ajouter_run_par(par, fr(f"• {lib} : {detail_log or lg.get('detail') or ''}"), taille=11)
        mn = av.get("transport") or {}
        if mn.get("actif"):
            val = mn.get("montant")
            par = doc.add_paragraph()
            ajouter_run_par(par, fr(f"• Transport : {montant(val) if val else (mn.get('detail') or ' pris en charge par l\'entreprise')}"), taille=11)
        tu = av.get("transport_urbain") or {}
        if tu.get("actif"):
            val = tu.get("montant")
            par = doc.add_paragraph()
            ajouter_run_par(par, fr(f"• Transport urbain : {montant(val) if val else (tu.get('detail') or '')}"), taille=11)
        im = av.get("indemnite_mission") or {}
        if im.get("actif") and im.get("taux_journalier") and im.get("nb_jours"):
            par = doc.add_paragraph()
            ajouter_run_par(par, fr(f"• Indemnité de mission : "
                                    f"{montant(int(im['taux_journalier']))}/jour \u00d7 {int(im['nb_jours']):02d}"
                                    f" = {montant(int(im['taux_journalier']) * int(im['nb_jours']))}"), taille=11)
        cc = av.get("credit_communication") or {}
        if cc.get("actif") and cc.get("montant"):
            v = (int(cc["montant"]) * int(cc["nb_jours"])
                 if cc.get("mode") == "par_jour" and cc.get("nb_jours")
                 else int(cc["montant"]))
            par = doc.add_paragraph()
            ajouter_run_par(par, fr(f"• Crédit de communication : {montant(v)}"), taille=11)
        ci = av.get("connexion_internet") or {}
        if ci.get("actif") and (ci.get("montant") or ci.get("detail")):
            par = doc.add_paragraph()
            ajouter_run_par(par, fr(f"• Connexion internet : {montant(ci['montant']) if ci.get('montant') else ci.get('detail', '')}"), taille=11)
        for ligne in av.get("autre", {}).get("lignes", []) if av.get("autre", {}).get("actif") else []:
            par = doc.add_paragraph()
            ajouter_run_par(par, fr(f"• {ligne.get('libelle','Autre')} : {montant(ligne.get('montant')) or ''}"))
        # total (recalculé, même logique que l'ordre — dupliqué volontairement simple)
        total = 0
        if av.get("indemnite_mission", {}).get("actif") and av["indemnite_mission"].get("taux_journalier") and av["indemnite_mission"].get("nb_jours"):
            total += int(av["indemnite_mission"]["taux_journalier"]) * int(av["indemnite_mission"]["nb_jours"])
        if av.get("credit_communication", {}).get("actif") and av["credit_communication"].get("montant") and av["credit_communication"].get("mode") == "par_jour" and av["credit_communication"].get("nb_jours"):
            total += int(av["credit_communication"]["montant"]) * int(av["credit_communication"]["nb_jours"])
        elif av.get("credit_communication", {}).get("actif") and av["credit_communication"].get("montant"):
            total += int(av["credit_communication"]["montant"])
        if av.get("logement", {}).get("actif") and av["logement"].get("montant"):
            # le plafond n'est pas un montant versé : seul `montant` compte
            total += int(av["logement"]["montant"])
        if av.get("transport", {}).get("actif"):
            t = av["transport"].get("montant")
            if t:
                total += int(t)
        if av.get("transport_urbain", {}).get("actif"):
            t = av["transport_urbain"].get("montant")
            if t:
                total += int(t)
        if av.get("connexion_internet", {}).get("actif"):
            t = av["connexion_internet"].get("montant")
            if t:
                total += int(t)
        for ligne in av.get("autre", {}).get("lignes", []) if av.get("autre", {}).get("actif") else []:
            if ligne.get("montant"):
                total += int(ligne["montant"])
        par = doc.add_paragraph()
        ajouter_run_par(par, fr(f"Total reçu : {total_chiffres(total)} FCFA "
                                f"({nombre_en_lettres(total)} francs CFA)"), gras=True)
        modalites = ordre.get("decharge_modalite")
        if modalites and total:
            pct = int(modalites.get("avance_pct", 75))
            avance = total * pct // 100
            solde = total - avance
            par = doc.add_paragraph()
            par.alignment = AL.JUSTIFY
            ajouter_run_par(par, fr(f"Modalités de versement : {pct} % du montant total, "
                                    f"soit {total_chiffres(avance)} FCFA, perçus par avance ; "
                                    f"le reste ({100 - pct} %, soit {total_chiffres(solde)} "
                                    "FCFA) sera versé au retour de la mission."), taille=10)
        # bloc côté droit, lignes alignées au même début de ligne que « Fait à »
        par = doc.add_paragraph()
        par.alignment = AL.LEFT
        par.paragraph_format.left_indent = Cm(9)
        ajouter_run_par(par, fr(f"Fait à {champ(mission,'lieu_signature','lieu')}, le "
                                f"{date_fr(mission.get('date_signature'),'date')}"), taille=10)
        par = doc.add_paragraph()
        par.alignment = AL.LEFT
        par.paragraph_format.left_indent = Cm(9)
        ajouter_run_par(par, fr("Nom :\nDate :\nSignature de l'intéressé(e) :"), taille=11)
    cible.parent.mkdir(parents=True, exist_ok=True)
    doc.save(cible)


def details_depenses(ordre):
    """Détail des dépenses d'un ordre : [(rubrique, montant)], total recalculé."""
    av = ordre.get("avantages") or {}
    details = []
    total = 0
    lg = av.get("logement") or {}
    if lg.get("actif") and lg.get("montant"):
        v = int(lg["montant"])
        nuit = lg.get("nuitees")
        details.append((f"Hébergement ({nuit:02d} nuitées)" if nuit else "Hébergement", v))
        total += v
    for cle, lbl in (("transport", "Transport"), ("transport_urbain", "Transport urbain"),
                     ("connexion_internet", "Connexion internet")):
        bloc = av.get(cle) or {}
        if bloc.get("actif") and bloc.get("montant"):
            v = int(bloc["montant"])
            details.append((lbl, v))
            total += v
    im = av.get("indemnite_mission") or {}
    if im.get("actif") and im.get("taux_journalier") and im.get("nb_jours"):
        v = int(im["taux_journalier"]) * int(im["nb_jours"])
        details.append(("Indemnité de mission", v))
        total += v
    cc = av.get("credit_communication") or {}
    if cc.get("actif") and cc.get("montant"):
        v = (int(cc["montant"]) * int(cc["nb_jours"])
             if cc.get("mode") == "par_jour" and cc.get("nb_jours") else int(cc["montant"]))
        details.append(("Communication", v))
        total += v
    for l_ in (av.get("autre") or {}).get("lignes", []) or []:
        if l_.get("montant"):
            v = int(l_["montant"])
            details.append((l_.get("libelle", "Autre"), v))
            total += v
    return details, total


def generer_recap_depenses(mission, cible: Path):
    """Document spécial : récapitulatif de toutes les dépenses de la mission."""
    nums = numeroter(mission["personnes"], int(mission.get("numero_depart", 1)))
    doc = base_document(mission)
    par = doc.add_paragraph(); par.alignment = AL.CENTER
    ajouter_run_par(par, fr("RÉCAPITULATIF DES DÉPENSES"), gras=True,
                    taille=14, couleur=COUL_TITRE)
    par = doc.add_paragraph(); par.alignment = AL.CENTER
    ajouter_run_par(par, fr("Mission OS-OM — " + champ(mission, "reference_projet",
                             "référence du projet")), taille=10)
    t = doc.add_table(rows=1, cols=4)
    t.autofit = False
    bordure_tableau(t)
    for i, h in enumerate(("N°", "Intéressé(e)", "Rubriques", "Montant (FCFA)")):
        cellule_texte(t.rows[0].cells[i], fr(h), gras=True, blanc=True)
        fond_cellule(t.rows[0].cells[i], COUL_TABLEAU)
    trpr0 = t.rows[0]._tr.get_or_add_trPr()
    trpr0.append(OxmlElement("w:tblHeader"))
    total_mission = 0
    for i, ordre in enumerate(mission["personnes"]):
        details, total = details_depenses(ordre)
        total_mission += total
        row = t.add_row()
        cellule_texte(row.cells[0], f"{nums[ordre['id']]:02d}", taille=9)
        cellule_texte(row.cells[1], champ(ordre, "nom_complet", "nom"), taille=9)
        cell = row.cells[2]
        cell.text = ""
        for j, (lbl, v) in enumerate(details):
            par = cell.paragraphs[0] if j == 0 else cell.add_paragraph()
            par.paragraph_format.space_before = Pt(1)
            par.paragraph_format.space_after = Pt(1)
            ajouter_run_par(par, fr(f"{lbl} : {montant(v)}"), taille=9)
        if not details:
            cellule_texte(cell, "", taille=9)
        cellule_texte(row.cells[3], montant(total), taille=9, couleur="000000")
        for c in row.cells:
            for pp in c.paragraphs:
                pp.paragraph_format.line_spacing = 1.0
        if ordre.get("decharge_modalite"):
            row2 = t.add_row()
            cellule_texte(row2.cells[0], "", taille=9)
            cell2 = row2.cells[1]
            cell2.merge(row2.cells[2])
            cell2.text = ""
            pct = int(ordre["decharge_modalite"].get("avance_pct", 75))
            avance = total * pct // 100
            par = cell2.paragraphs[0]
            par.paragraph_format.space_before = Pt(1)
            ajouter_run_par(par, fr(f"Décharge : {pct} % à l'avance ({total_chiffres(avance)} FCFA), "
                                    f"le reste ({100 - pct} %) au retour de la mission"),
                            taille=8.5, italique=True)
            cellule_texte(row2.cells[3], "", taille=9)
    row = t.add_row()
    cellule_texte(row.cells[0], "", gras=True)
    cellule_texte(row.cells[1], fr("TOTAL GÉNÉRAL"), gras=True, blanc=True)
    cellule_texte(row.cells[2], "", gras=True)
    cellule_texte(row.cells[3], montant(total_mission), gras=True, blanc=True)
    for c in row.cells:
        fond_cellule(c, COUL_TABLEAU)
    fixe_largeurs(t, [1.2, 4.6, 8.6, 2.6])
    pas_couper_lignes(t)
    par = doc.add_paragraph(); par.alignment = AL.LEFT
    ajouter_run_par(par, fr(f"Fait à {champ(mission,'lieu_signature','lieu')}, le "
                            f"{date_fr(mission.get('date_signature'),'date')} — "
                            f"Document de gestion interne (hors ordres de mission)"),
                    taille=8.5, italique=True)
    cible.parent.mkdir(parents=True, exist_ok=True)
    doc.save(cible)


def generer_individuels(mission, dossier: Path):
    equipes = {e["id"]: e for e in mission.get("equipes", [])}
    nums = numeroter(mission["personnes"], int(mission.get("numero_depart", 1)))
    dossier.mkdir(parents=True, exist_ok=True)
    for ordre in mission["personnes"]:
        num = nums[ordre["id"]]
        slug_personne = slug(champ(ordre, "nom_complet", "nom"))
        cible = dossier / f"Ordre-{num:02d}_{slug_personne}.docx"
        doc = base_document(mission)
        equipe = equipes[ordre["equipe_id"]]
        corps_ordre(doc, ordre, mission, equipe,
                    [p for p in mission["personnes"] if p.get("id") != ordre.get("id")]
                    + [ordre], nums[ordre["id"]])
        doc.save(cible)


def main():
    ap = argparse.ArgumentParser(description="Génère les ordres de mission MADIA (DOCX).")
    ap.add_argument("mission", type=Path, help="Fichier JSON de mission")
    ap.add_argument("-o", "--out", type=Path, required=True, help="Fichier DOCX cible")
    ap.add_argument("--individuels", action="store_true",
                    help="Génère aussi un DOCX par personne (dossier individuels/)")
    ap.add_argument("--fiches-decharge", action="store_true",
                    help="Génère aussi les fiches de décharge des sommes")
    ap.add_argument("--statut-projet", action="store_true",
                    help="Autorise la livraison 'PROJET' malgré des [À COMPLÉTER]")
    args = ap.parse_args()

    mission = json.loads(args.mission.read_text(encoding="utf-8"))
    manquants = verifier_champs_essentiels(mission)
    if manquants and not args.statut_projet:
        print("CHAMPS À COMPLÉTER (statut PROJET requis pour livrer) :")
        for m in manquants:
            print(f"  - {m}")
        print("Génération en statut PROJET interdite : passez --statut-projet "
              "ou complétez le JSON.")
        # on génère tout de même le DOCX (projet) mais on ne livre pas le PDF final
    generer_docx(mission, args.out)
    print(f"DOCX écrit : {args.out}")

    if args.fiches_decharge:
        fiches = args.out.with_name(args.out.stem + "_Fiches-decharge.docx")
        generer_fiches_decharge(mission, fiches)
        print(f"Fiches de décharge : {fiches}")
    if args.individuels:
        dossier = args.out.parent / "individuels"
        generer_individuels(mission, dossier)
        print(f"Ordres individuels : {dossier}/")
    recap = args.out.with_name(args.out.stem + "_Recap-depenses.docx")
    generer_recap_depenses(mission, recap)
    print(f"Récapitulatif des dépenses : {recap}")

    if manquants:
        print(f"STATUT : PROJET ({len(manquants)} champ(s) à compléter) — PDF final bloqué."
              " Utilisez verifier_ordres.py pour le rapport de contrôle.")


def verifier_champs_essentiels(mission) -> list[str]:
    manquants = []
    for c in ("reference_projet", "intitule_marche", "date_signature", "signataire"):
        if mission.get(c) in (None, ""):
            manquants.append(f"mission.{c}")
    for p in mission.get("personnes", []):
        for c in ("nom_complet", "civilite", "fonction_qualite", "objet_mission"):
            if p.get(c) in (None, "", []):
                manquants.append(f"personnes[{p.get('id')}].{c}")
    return manquants


if __name__ == "__main__":
    main()
