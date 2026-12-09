#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Contrôles automatiques des données de mission (règles 1 à 9).

Usage :
  python3 verifier_ordres.py mission.json [--fiches-decharge] [--pdf pdf] \
      [--rapport rapport.md]

Codes de retour : 0 = tout est conforme ; 1 = bloquants ; 2 = PROJET
(uniquement champs à compléter). Le rapport de contrôle est écrit même en cas
d'échec.
"""
from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
from datetime import date
from pathlib import Path

NBSP = " "

ERREURS: list[str] = []
AVERTISSEMENTS: list[str] = []
MANQUANTS: list[str] = []
QUESTIONS: list[str] = []  # écarts à valider par l'utilisateur


def erreur(msg): ERREURS.append(msg)
def avertir(msg): AVERTISSEMENTS.append(msg)
def manquant(msg): MANQUANTS.append(msg)
def question(msg): QUESTIONS.append(msg)


def parse_date(v):
    if v in (None, ""):
        return None
    if isinstance(v, date):
        return v
    s = str(v)
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            from datetime import datetime
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def montant_val(v):
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        s = v.replace(NBSP, "").replace(" ", "").replace("FCFA", "").strip()
        try:
            return int(float(s))
        except ValueError:
            return None
    return None


# ------------------------------------------------------------- R1 numérotation
def r1_numerotation(mission):
    from datetime import datetime
    personnes = mission.get("personnes", [])
    depart = int(mission.get("numero_depart", 1))
    attendus = list(range(depart, depart + len(personnes)))
    for i, attendu in enumerate(attendus):
        if i + 1 != attendu:  # la série générée est i+depart ; rien à vérifier
            pass
    # ici on vérifie plutôt l'ordre des personnes = ordre des numéros (déjà
    # garanti par generer_ordres.py) : on contrôle mois_annee et suffixe
    mois_annee = mission.get("mois_annee", "")
    if mois_annee and not re.fullmatch(r"\d{2}/\d{4}", mois_annee):
        erreur(f"mission.mois_annee '{mois_annee}' n'est pas au format MM/AAAA")
    suffixe = mission.get("suffixe_numero", "")
    if suffixe and suffixe != "OS-OM":
        avertir(f"mission.suffixe_numero = '{suffixe}' (défaut : OS-OM)")


# ----------------------------------------------------------------- R calculs
def r2_calculs(mission):
    total_mission = 0
    for p in mission.get("personnes", []):
        total = 0
        av = p.get("avantages") or {}
        for cle, champs in (
            ("indemnite_mission", ("taux_journalier", "nb_jours")),
            ("credit_communication", ("montant", "nb_jours")),
        ):
            bloc = av.get(cle) or {}
            if bloc.get("actif"):
                a, b = (montant_val(bloc.get(champs[0])), bloc.get(champs[1]))
                if cle == "credit_communication" and bloc.get("mode") == "forfait":
                    total += a or 0
                elif cle == "credit_communication" and not bloc.get("montant"):
                    # avantage non monétaire (ex. « incluse dans le forfait »)
                    total += 0
                elif a is None or b is None:
                    manquant(f"personnes[{p.get('id')}] {cle} : taux/jours manquants")
                else:
                    total += a * int(b)
        log = av.get("logement") or {}
        if log.get("actif") and log.get("montant"):
            # le plafond n'est pas un montant versé : seul `montant` compte
            total += montant_val(log["montant"]) or 0
        for cle in ("transport", "transport_urbain", "connexion_internet"):
            bloc = av.get(cle) or {}
            if bloc.get("actif") and bloc.get("montant"):
                total += montant_val(bloc["montant"]) or 0
        for ligne in (av.get("autre") or {}).get("lignes", []) or []:
            total += montant_val(ligne.get("montant")) or 0
        p["_total_calcule"] = total
        total_mission += total
        # incohérence brute : champ 'total' saisi différent -> bloquant
        if p.get("avantages", {}).get("total") is not None and \
                montant_val(p["avantages"]["total"]) is not None and \
                montant_val(p["avantages"]["total"]) != total:
            erreur(f"personnes[{p.get('id')}] : total saisi "
                   f"{p['avantages']['total']} ≠ recalculé {total} (bloquant, "
                   "demander confirmation)")
    return total_mission


# ------------------------------------------------------------ R3 dates/durées
def r3_dates(mission):
    equipes = {e["id"]: e for e in mission.get("equipes", [])}
    dates_par_equipe = {}
    for e in mission.get("equipes", []):
        d, f = parse_date(e.get("date_debut")), parse_date(e.get("date_fin"))
        declared = e.get("nb_jours_calendaires")
        if d and f:
            calc = (f - d).days + 1
            if declared and int(declared) != calc:
                erreur(f"équipes[{e['id']}] : nb_jours_calendaires {declared} ≠ "
                       f"fin−début+1 = {calc}")
            if declared is None:
                manquant(f"équipes[{e['id']}].nb_jours_calendaires (calculé : {calc})")
        remarque = str(e.get("remarques_periode") or "")
        m = re.search(r"(dimanche|lundi|mardi|mercredi|jeudi|vendredi|samedi)"
                      r"\s*(?:le\s*)?(\d{1,2})[/\s](\d{1,2})", remarque, re.I)
        if m and d:
            jour_nom, jj, mm = m.group(1).lower(), int(m.group(2)), int(m.group(3))
            annee = d.year
            if calendar.weekday(annee, mm, jj) != JOURS.index(jour_nom):
                erreur(f"équipes[{e['id']}] : la remarque dit « {jour_nom} {jj:02d}/{mm:02d} "
                       f"» mais ce jour est {JOURS[calendar.weekday(annee, mm, jj)]}")
    for p in mission.get("personnes", []):
        av = p.get("avantages") or {}
        n = (av.get("logement") or {}).get("nuitees")
        eq = equipes.get(p.get("equipe_id"), {})
        d, f = parse_date(eq.get("date_debut")), parse_date(eq.get("date_fin"))
        if n and d and f and int(n) > (f - d).days:
            erreur(f"personnes[{p['id']}] : {n} nuitées > {f - d} jours max")
        if d and f:
            dates_par_equipe.setdefault(p.get("equipe_id"), set()).add((d, f))
    for eq_id, ensemble in dates_par_equipe.items():
        if len(ensemble) > 1:
            question(f"équipe[{eq_id}] : périodes différentes selon les membres "
                     f"({len(ensemble)} variantes) — à valider (mention contraire "
                     "attendue)")


JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


# ---------------------------------------------------------- R4 accord syntaxe
def r4_accord(mission):
    for p in mission.get("personnes", []):
        civ = (p.get("civilite") or "").strip().lower()
        if not civ:
            manquant(f"personnes[{p['id']}].civilite (nécessaire à l'accord "
                     "grammatical « autorisé(e) », « Il/Elle »)")


# --------------------------------------------------------------- R5 manquants
def r5_manquants(mission):
    for c in ("reference_projet", "suffixe_numero", "mois_annee", "intitule_marche",
              "lieu_signature", "date_signature", "signataire"):
        if mission.get(c) in (None, "", []):
            manquant(f"mission.{c}")
    for e in mission.get("equipes", []):
        for c in ("libelle_bandeau", "destinations", "date_debut", "date_fin"):
            if e.get(c) in (None, "", []):
                manquant(f"équipes[{e['id']}].{c}")
    for p in mission.get("personnes", []):
        for c in ("nom_complet", "fonction_qualite", "objet_mission",
                  "libelle_signataire_gauche"):  # civilité déjà couverte par R4
            if p.get(c) in (None, "", []):
                manquant(f"personnes[{p['id']}].{c}")


# -------------------------------------------------------------- R6 écarts taux
def r6_ecarts(mission):
    par_equipe = {}
    for p in mission.get("personnes", []):
        eq_id = p.get("equipe_id")
        av = p.get("avantages") or {}
        taux = (av.get("indemnite_mission") or {}).get("taux_journalier")
        plafond = (av.get("logement") or {}).get("plafond")
        if taux:
            par_equipe.setdefault(eq_id, {}).setdefault("indemnite_mission.taux_journalier", set())
            par_equipe[eq_id]["indemnite_mission.taux_journalier"].add(montant_val(taux))
        if plafond:
            par_equipe.setdefault(eq_id, {}).setdefault("logement.plafond", set())
            par_equipe[eq_id]["logement.plafond"].add(montant_val(plafond))
    for eq_id, champs_ in par_equipe.items():
        for champ_, set_vals in champs_.items():
            if len(set_vals) > 1:
                question(f"équipe[{eq_id}] : {champ_} prend plusieurs valeurs "
                         f"{sorted(v for v in set_vals if v is not None)} — NE PAS "
                         "harmoniser, à valider")


# ------------------------------------------------------------------- R7 cases
def r7_cases(mission):
    for p in mission.get("personnes", []):
        moyens = p.get("moyens_transport") or \
                 next((e.get("moyens_transport") or []
                       for e in mission.get("equipes", [])
                       if e["id"] == p.get("equipe_id")), [])
        if not moyens:
            avertir(f"personnes[{p['id']}] : aucun moyen de transport coché")
        elif "vehicule_entreprise" in moyens:
            av = p.get("avantages") or {}
            det = str((av.get("transport") or {}).get("detail") or "")
            if not any(k in det.lower() for k in ("pris en charge", "entreprise", "dotation carburant")):
                avertir(f"personnes[{p['id']}] : véhicule de l'entreprise "
                        "coché sans ligne « transport pris en charge » cohérente")


# ------------------------------------------------------------------- R8 fiche
def r8_fiche(mission, fiches_demandees, pdf):
    for p in mission.get("personnes", []):
        av = p.get("avantages") or {}
        if any((av.get(k) or {}).get("actif")
               for k in ("indemnite_mission", "credit_communication", "logement")):
            # la phrase est générée par défaut ; la fiche doit exister
            if not fiches_demandees:
                avertir("fiche de décharge requise (avantages perçus) mais "
                        "--fiches-decharge non passé")
            break
    if not mission.get("modele_fiche_decharge_valide", False):
        question("modèle de la fiche de décharge non validé — proposer à "
                 "l'utilisateur avant la première production réelle")


# ------------------------------------------------------------------- R9 RGPD
def r9_donnees_personnelles(mission):
    """RGPD : nom, fonction, mission seulement — aucun numéro privé."""
    for p in mission.get("personnes", []):
        json_p = json.dumps({k: p.get(k) for k in
                             ("nom_complet", "fonction_qualite", "objet_mission",
                              "accompagnants", "civilite", "titre")},
                            ensure_ascii=False)
        for motif, label in ((r"\b6\d{2}[\s.\-]?\d{2}[\s.\-]?\d{2}[\s.\-]?\d{2}\b",
                              "numéro de téléphone privé"),
                             (r"\b8\d{2}[\s.\-]?\d{2}[\s.\-]?\d{2}[\s.\-]?\d{2}\b",
                              "numéro de téléphone privé")):
            if re.search(motif, json_p):
                avertir(f"personnes[{p['id']}] : donnée personnelle suspecte "
                        f"({label}) dans le JSON")


# --------------------------------------------------------------------- main --
def main():
    ap = argparse.ArgumentParser(description="Contrôles métier des ordres de mission.")
    ap.add_argument("mission", type=Path)
    ap.add_argument("--fiches-decharge", action="store_true")
    ap.add_argument("--pdf", type=Path, default=None)
    ap.add_argument("--rapport", type=Path, default=None)
    args = ap.parse_args()

    mission = json.loads(args.mission.read_text(encoding="utf-8"))

    total_mission = r2_calculs(mission)
    r1_numerotation(mission)
    r3_dates(mission)
    r4_accord(mission)
    r5_manquants(mission)
    r6_ecarts(mission)
    r7_cases(mission)
    r8_fiche(mission, args.fiches_decharge, args.pdf)
    r9_donnees_personnelles(mission)

    for list_ in (ERREURS, AVERTISSEMENTS, MANQUANTS, QUESTIONS):
        list_[:] = list(dict.fromkeys(list_))

    statut = "CONFORME"
    if MANQUANTS:
        statut = "PROJET"
    if ERREURS:
        statut = "BLOQUANT"

    lignes = []
    lignes.append("# Rapport de contrôle — ordres de mission\n")
    lignes.append(f"- Fichier : `{args.mission}`")
    lignes.append(f"- Statut : **{statut}**")
    lignes.append(f"- Nombre d'ordres : {len(mission.get('personnes', []))}")
    lignes.append(f"- Total général de la mission (recalculé) : "
                  f"{total_mission} FCFA\n")
    if ERREURS:
        lignes.append("## Bloquants (à corriger avant génération)\n")
        lignes += [f"- ❌ {e}" for e in ERREURS] + [""]
    if MANQUANTS:
        lignes.append("## Champs à compléter → livrable PROJET\n")
        lignes += [f"- 📝 {m}" for m in MANQUANTS] + [""]
    if QUESTIONS:
        lignes.append("## Écarts et hypothèses à valider par l'utilisateur\n")
        lignes += [f"- ❓ {q}" for q in QUESTIONS] + [""]
    if AVERTISSEMENTS:
        lignes.append("## Avertissements\n")
        lignes += [f"- ⚠️ {a}" for a in AVERTISSEMENTS] + [""]
    lignes.append("## Totaux par ordre\n")
    lignes.append("| N° | Personne | Total (recalculé) |")
    lignes.append("|---|---|---|")
    nums = int(mission.get("numero_depart", 1))
    for i, p in enumerate(mission.get("personnes", [])):
        lignes.append(f"| {nums + i:02d} | {p.get('nom_complet', '?')} | "
                      f"{p.get('_total_calcule', 0)} FCFA |")
    lignes.append("")

    rapport = "\n".join(lignes)
    print(rapport)
    cible = args.rapport or args.mission.with_name(
        args.mission.stem + "_Rapport-controle.md")
    cible.write_text(rapport, encoding="utf-8")
    print(f"Rapport écrit : {cible}")

    sys.exit(2 if statut == "PROJET" else (1 if statut == "BLOQUANT" else 0))


if __name__ == "__main__":
    main()
