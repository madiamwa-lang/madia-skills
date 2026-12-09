---
name: ordres-de-mission-madia
description: Génère tous les ordres de service / ordres de mission (OS-OM) du personnel en mission pour M@dia – The Web Agency (MADIA SARL, Yaoundé), en .docx et .pdf, à partir d'un JSON, d'un XLSX/CSV ou d'un échange conversationnel (un seul lot de questions). Gère la numérotation continue NN/MM/AAAA/OS-OM/<projet>, les calculs d'avantages (per diem, logement, transport, crédit de communication) recalculés et vérifiés, la charte graphique M@dia (logo embarqué, couleurs, tableaux), une page par ordre, le contrôle qualité automatique (écart de taux, dates, accord grammatical, champs [À COMPLÉTER]) et la fiche de décharge des sommes. Se déclenche sur : « ordre de mission », « ordre de service », « OS-OM », « mission de terrain », « per diem / perdiem », « autorisation de déplacement du personnel », « fiche de mission », « décharge des sommes ».
allowed-tools:
  - run_command
  - read_file
  - write_file
  - edit_file
---

# Skill `ordres-de-mission-madia`

Produit, à partir d'informations de mission, **tous les ordres de service / ordres de mission** d'une mission MADIA SARL, en **.docx** et **.pdf** : signatures dans la page de l'ordre, puis une seule feuille commune de visas (12 lignes à cachet) en fin de document, regroupés par équipe, charte M@dia, numérotation continue et contrôles métier obligatoires.

## ⚠️ Règles non négociables (à lire avant toute manœuvre)

1. **Le logo est embarqué dans le skill** (`assets/logo-madia.png`, ratio 594 × 445). Ne JAMAIS demander le logo à l'utilisateur, ne jamais le recréer, recolorer ni déformer.
2. **Jamais d'invention** : un nom, un montant ou une date manquant n'est jamais deviné. Le champ est marqué `[À COMPLÉTER : …]` (surligné) et listé dans le rapport de contrôle. Pas de PDF « final » tant qu'il reste des `[À COMPLÉTER]`, sauf demande explicite de livrable « PROJET ».
3. **Questions en un seul lot** : les informations sont recueillies UNE SEULE FOIS (JSON, XLSX/CSV, ou conversationnel). En conversationnel, poser toutes les questions manquantes en un seul message, jamais une par une.
4. **Totaux toujours recalculés** : `taux × jours` est recalculé par le script ; en cas d'écart avec la saisie, BLOQUER et demander confirmation — jamais d'harmonisation silencieuse.
5. **Charte M@dia prime** sur tout modèle existant (l'exemple SIGIF 3 utilise Calibri et des couleurs non conformes : ne pas reproduire sa mise en forme, seulement sa structure). Police Liberation Sans (repli Arial) 11 pt, couleurs `#1155CC`, `#B45F06`, `#38761D`, `#5D8BC2`, `#DCE6F2`, `#C55A11`, `#44546A` — rien d'autre.

## Workflow imposé (exécuter dans l'ordre)

1. **Lire les références** — dans cet ordre :
   - `references/modele-ordre.md` (anatomie d'un ordre, rubriques dans l'ordre exact)
   - `references/charte-ordre-mission.md` (couleurs, polices, tableaux, en-tête/pied)
   - `references/regles-metier.md` (numérotation, calculs, contrôles)
2. **Recueillir ou charger les données** — accepter dans cet ordre de préférence :
   - un JSON conforme à `exemples/mission-vide.json` ;
   - un XLSX/CSV (une ligne par personne + un onglet mission/équipes) — convertir en JSON d'abord ;
   - un échange conversationnel : poser **un seul lot** de questions couvrant ce qui manque (reprendre le gabarit `mission-vide.json` comme liste de contrôle).
3. **Valider** les données : exécuter `scripts/verifier_ordres.py <mission.json>` et traiter TOUTES les erreurs/bloquants avant génération.
4. **Générer le DOCX** : `scripts/generer_ordres.py <mission.json> -o sortie/<AAAA-MM-JJ>_<Titre-court>_Ordres-de-mission_v1.docx`
   - Titre-court : sans accents ni espaces, mots joints par des tirets (ex. `2026-12-09_SIGIF3-MINFOF_Ordres-de-mission_v1.docx`).
5. **Convertir en PDF** : `python3 scripts/convertir_pdf.py sortie/....docx` (LibreOffice headless) ; option `--individuels` pour un PDF par personne si demandé.
6. **Vérifier visuellement** — obligatoire, pas de livraison sans ce contrôle :
   - `pdftoppm -png -r 100 sortie/....pdf /tmp/verif_ordre` ;
   - lire les images des pages **1**, d'une page d'une **autre équipe** et de la **dernière page** ;
   - contrôler : signatures dans la page de l'ordre ; feuille de visas UNIQUE en fin de document (12 lignes à cachet), sans section visa dans les ordres, logo net, ratio consévré et non déformé, tableaux non coupés entre deux pages, accord grammatical visible, pied de page complet, numéros en série continue.
7. **Livrer** les fichiers + le **rapport de contrôle** (court, hors documents officiels) : nombre d'ordres, totaux par ordre et total général, champs `[À COMPLÉTER]`, écarts de taux relevés, hypothèses prises, questions restant à valider.

## Entrées

### Collecte (un seul lot)
Tout recueillir d'un coup via le gabarit `exemples/mission-vide.json` présenté à l'utilisateur, ou en listant les champs manquants d'un fichier partiel. Blocs :
- **mission** (commun) : `reference_projet`, `suffixe_numero`, `mois_annee`, `intitule_marche`, `lettre_reference`, `lieu_signature`, `date_signature`, `signataire` (nom + qualité), `mention_confidentiel`, `numero_depart`.
- **équipes** : `id`, `libelle_bandeau`, `destinations`, `date_debut` (+`demi_journee`), `date_fin`, `nb_jours_calendaires`, `remarques_periode`, `structures_a_viser[]`, `moyens_transport`.
- **personnes** (une entrée = un ordre) : `civilite`, `nom_complet`, `titre`, `fonction_qualite`, `equipe_id`, `objet_mission`, `libelle_signataire_gauche`, `accompagnants` (**calculés automatiquement** par le script : tous les autres membres de l'équipe), `moyens_transport` (hérités, surchargeables), `avantages` (voir `references/regles-metier.md` § données).

### Conversion XLSX/CSV
Si l'utilisateur fournit un XLSX/CSV : lire avec Python (`openpyxl`/module `csv`), mapper les colonnes sur le modèle JSON, montrer le mapping à l'utilisateur pour validation, puis convertir en JSON et suivre le workflow normal.

## Sorties

| Livrable | Nom | Condition |
|---|---|---|
| DOCX unique (tous les ordres, une page chacun) | `AAAA-MM-JJ_<Titre-court>_Ordres-de-mission_v1.docx` | toujours |
| PDF du même contenu | même base `.pdf` | toujours (sauf statut PROJET avec `[À COMPLÉTER]` restants) |
| DOCX/PDF par personne | `..._Ordre-NN_Nom-Prenom.docx/pdf` (dossier `individuels/`) | option `--individuels` / demande de diffusion individuelle |
| Fiche de décharge des sommes | `..._Fiches-decharge.docx` | option `--fiches-decharge` ; si le modèle de fiche n'est pas validé, le proposer AVANT de générer |
| Rapport de contrôle | `..._Rapport-controle.md` | toujours, via `verifier_ordres.py` |
| Récapitulatif des dépenses (document spécial) | `..._Recap-depenses.docx/.pdf` | toujours : détaillé par ordre (rubriques, montants, modalités 75 % éventuelles, total général) |
| Modalités de versement dans les fiches de décharge | champ `decharge_modalite` par personne (ex. `{"avance_pct": 75}`) | optionnel, par personne |

## Points à valider avec l'utilisateur (avant la première production réelle)

- N° de registre du commerce (`YAO12/242B`) et N° contribuable (`M041200045003J`) : confirmés ? (pied de page)
- Le modèle de la fiche de décharge des sommes existe-t-il, ou générer celui du skill ?
- Placeholders de l'exemple (`[Nom de l'Expert MINFOF]`…) : toujours traités comme champs à compléter.
- Écarts de taux entre personnes de même statut : rien n'est harmonisé, tout est listé pour validation.
