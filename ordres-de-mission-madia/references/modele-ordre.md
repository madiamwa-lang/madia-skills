# Anatomie d'un ordre de service / mission (modèle)

> ⚠️ Source : le modèle de structure et de contenu est le fichier
> `Ordres_de_Service_Personnel_Mission_SIGIF3_Dec2026.docx` (9 ordres, une page
> par ordre, regroupés par équipe). **Si ce fichier est disponible au moment de
> l'exécution, lire son XML (`word/document.xml`, `header1.xml`, `footer1.xml`,
> `styles.xml`) et ajuster les formulations ci-dessous pour les coller
> exactement.** Les formulations marquées ⚠︎ sont reconstituées d'après le
> cahier des charges et doivent être confirmées contre l'exemple.

## Ordre des rubriques (une page par ordre)

1. **Titre** — centré, gras, majuscules, 14 pt, `#1155CC` :
   `ORDRE DE SERVICE / MISSION N° NN/MM/AAAA/OS-OM/<reference_projet>`
   (NN sur deux chiffres, ex. `01/12/2026/OS-OM/PSO-SIGIF3/MINFOF/SADM/PG`).
2. **Ligne lieu + date** — `Yaoundé, le JJ/MM/AAAA` (centré sous le titre, ⚠︎).
3. **Références** — ⚠︎ bloc « Vu » : intitulé du marché, lettre de référence.
   Ex. :
   - `Vu le Marché N°0039/…` (intitulé complet de `intitule_marche`) ;
   - `Vu la Lettre de MINFOF N°6365… du 30/11/2026 portant …` (`lettre_reference`).
4. **Objet** — intertitre gras `#38761D` : `Aux fins de :` suivi de
   `objet_mission` (texte complet, justifié). ⚠︎ position exacte à confirmer.
5. **L'intéressé(e)** — intertitre : `L'intéressé(e) :`
   - nom complet : **gras, 12 pt, `#B45F06`** (ex. `Mme Ngo Bassong Estelle`) ;
   - `fonction_qualite` avec statut entre parenthèses si présent
     (ex. `Chef de Projet (Consultant MADIA SARL)`).
6. **Déplacement autorisé** — ⚠︎ « Il/Elle est autorisé(e) à effectuer la
   mission à <destinations>, du <date_debut> au <date_fin>, soit
   <nb_jours_calendaires> jours calendaires. »
   - `autorisé(e)` accordé à la civilité ; `Il/Elle` seulement si civilité inconnue ;
   - `remarques_periode` sur sa propre ligne si présente
     (ex. `La journée de dimanche 13/12/2026 est réservée au transit.` — jour
     vérifié avec le calendrier).
7. **Accompagnants** — si l'équipe compte plusieurs membres : « Il/Elle sera
   accompagné(e) de : » suivi de la liste `accompagnants` (tous les autres
   membres de la même équipe, nom + fonction). Établie automatiquement par le
   script.
8. **Moyens de transport** — intertitre ⚠︎ « Il/Elle utilisera : » ; lignes
   avec cases :
   - `⌧ Véhicule de l'entreprise` / `🞏` si non coché ;
   - `🞏 Véhicule personnel`, `🞏 Transport commercial…` (selon
     `moyens_transport`) ;
   - si le véhicule de l'entreprise est coché, la ligne « transport pris en
     charge par l'entreprise » doit être cohérente (règle 7, `regles-metier.md`).
9. **Avantages accordés** — ⚠︎ intertitre « Avantages accordés : » + tableau
   (en-tête `#5D8BC2` blanc gras, corps `#DCE6F2`) : colonnes
   *Rubrique | Détail | Montant*. Une ligne par avantage **actif** des
   `avantages` (logement, transport, transport urbain, indemnité de mission,
   crédit de communication, connexion internet, autres). Ligne **Totaux** en
   gras. Format des calculs :
   `40 000 FCFA/jour × 06 jours = 240 000 FCFA`
   (espaces insécables, jours sur deux chiffres).
10. **Fiche de décharge** — ⚠︎ phrase fixe : « Une fiche de décharge des
    sommes reçues est jointe à l'appui de la présente et devra être signée et
    retournée au service comptable. » — la fiche doit réellement être générée
    (règle 8).
11. **Tableau des signatures** — 2 colonnes, 100 % de large :
    - gauche : `libelle_signataire_gauche` + nom de l'intéressé(e) + lignes
      `Nom : … / Date : … / Signature : …` ;
    - droite : `Le Gérant,` + nom du signataire + lignes équivalentes.
12. **Tableau des visas (Arrivée / Départ)** — sur la page signatures ;
    en-tête *Structure | Arrivée | Départ*. La colonne Structure est laissée
    **vide, à remplir à la main** (décision utilisateur) ; le **corps du
    tableau est blanc** (aucun fond) pour que les cachets restent lisibles ; **12 lignes fixes**
    (décision utilisateur : le nombre final de structures visitées n'est pas
    connu à l'avance ; les lignes excédentaires restent vides, à remplir à la
    main, et la colonne Arrivée/Départ est compactée à 2 blocs par cellule
    pour tout tenir sur la page signatures). Les cellules Arrivée /
    Départ portent chaque champ sur sa propre ligne (Nom : / Fonction : /
    Date : / Signature et cachet :), bien espacé (interligne ~6 pt), cellules
    ≈ 4,2 cm de haut (place suffisante pour le cachet) ; **le tableau peut couler sur la page suivante** — une
    ligne ne se coupe jamais (les visas d'une même structure peuvent couvrir
    plusieurs jours, d'où l'espace généreux).
13. **Clôture** — ⚠︎ « Fait à <lieu_signature>, le <date_signature> » puis,
    aligné à droite : `Le Gérant,` / nom du signataire en gras /
    `MADIBA Guillaume Olivier` (ou le `signataire` fourni), signature space.

## Signatures dans la page de l'ordre (décision utilisateur)

La page 1 de chaque ordre porte, après la rubrique « fiche de décharge » :
l'intertitre `Signatures :` (bloc intéressé(e)/Gérant, espace de signature
aéré). **Aucune section visa dans les ordres** ; une **feuille unique commune
« FEUILLE DE VISA DES STRUCTURES VISITÉES » figure en fin de document**
(après tous les ordres) : titre 14 pt `#1155CC`, tableau de **12 lignes
vides** (Structure à remplir à la main, cellules ≈ 4,2 cm au cachet),
lignes jamais coupées et entête répété sur chaque page — à dupliquer/
photocopier autant de fois que nécessaire.

## Élément bandeau d'équipe

`libelle_bandeau` (ex. `ÉQUIPE 1 — AXE CENTRE – EST – ADAMAOUA (VÉHICULE
UNIQUE PICKUP 4X4)`) : gras, **centré** (décision utilisateur ; l'exemple
SIGIF 3 l'aligne à droite — dérogation documentée), petite taille,
`#1155CC`. Il est posé **juste sous le titre de l'ordre** (décision
utilisateur) sur la page 1, et seul en tête de la page signatures.

## En-tête et pied de page (réels Word, pas de mise en forme répétée)

- **En-tête** : logo centré (`assets/logo-madia.png`), largeur ≤ 5,5 cm,
  ratio 594 × 445 conservé, zone de protection ≥ 0,5 cm ; texte alternatif
  « Logo M@dia – The Web Agency ».
- **Pied de page** : filet fin `#5D8BC2` au-dessus ; coordonnées centrées,
  Verdana 8 pt italique (repli DejaVu Sans) :
  `MADIA SARL` (gras `#C55A11`) · adresse · Tél. `#44546A` ·
  `RC : YAO12/242B` et `N° Contribuable : M041200045003J` (gras) ·
  site web `#C55A11` — **coordonnées à confirmer** (voir SKILL.md).
- **Mention « Confidentiel »** : pied de page à droite, 9 pt, `#595959`,
  uniquement si `mention_confidentiel` = oui.

## Cas cochées

- Cochée : `⌧` ; non cochée : `🞏` (convention reprise du modèle SIGIF 3).
- **Jamais cochées par défaut** : tout est décoché tant que la donnée n'est
  pas fournie.
- Rendu à contrôler visuellement en PDF (remplacement de police possible) ;
  si le glyphe 🞏 sort blanc sur le PDF, basculer les deux cases sur le
  couple ☑/☐ de façon cohérente et le noter comme écart.

## Placeholders de l'exemple

Les éléments tels que `[Nom de l'Expert MINFOF]`,
`[Nom du Chef de mission / Expert MADIA]` sont des **champs à compléter**, pas
du texte de présentation : le script les gère comme `[À COMPLÉTER : …]`
surligné.
