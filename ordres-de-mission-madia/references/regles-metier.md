# Règles métier et contrôles (obligatoires)

Chaque règle est implémentée dans `scripts/verifier_ordres.py` ; un bloquant
arrête la génération, un avertissement figure dans le rapport de contrôle.

## R1. Numérotation

- Format : `NN/MM/AAAA/OS-OM/<reference_projet>` (`12/2026` de `mois_annee`).
- NN sur **deux chiffres**, continus sur **toute la mission** (les équipes se
  suivent), à partir de `numero_depart` (défaut `01`).
- **Sans doublon ni trou** — vérifié à la saisie et repris dans le rapport.

## R2. Calculs

- Tout montant `taux × jours` est **recalculé par le script**. Si la valeur
  saisie diffère : **BLOQUER** et demander confirmation.
- Format d'affichage : `40 000 FCFA/jour × 06 jours = 240 000 FCFA`
  (espaces insécables ; jours sur deux chiffres ; `N°` avec insécables).
- Calculer et afficher le **total par ordre** et le **total général de la
  mission** dans le récapitulatif du rapport de contrôle (hors ordres).

## R3. Dates et durées

- `nb_jours_calendaires` doit égaler `fin − début + 1` (sinon bloquant, ou
  justification explicite dans `remarques_periode`).
- Jour de la semaine vérifié avec le calendrier dès qu'une remarque y dépend
  (ex. « dimanche 13/12 » → le 13/12/2026 doit être un dimanche).
- `nuitees ≤ nb_jours_calendaires − 1`.
- La période est identique pour tous les membres d'une même équipe, sauf
  mention contraire (`date_debut`/`date_fin` individuelle acceptées, mais
  l'écart est listé dans le rapport).

## R4. Accord grammatical

- « autorisé / autorisée », « accompagné(e) », accordés à la civilité.
- « Il/Elle » conservé uniquement si la civilité est inconnue.
- Table de référence : Madame → autorisée, Elle ; Monsieur, M. → autorisé, Il ;
  civilité vide/inconnue → « Il/Elle » + « autorisé(e) » + avertissement dans
  le rapport.

## R5. Ne jamais inventer

- Champ manquant ⇒ l'ordre le porte visiblement : `[À COMPLÉTER : intitulé]`
  (surligné jaune).
- Tous ces champs sont listés dans le rapport de contrôle.
- **Pas de PDF « final »** tant qu'il reste des `[À COMPLÉTER]`, sauf demande
  explicite d'un livrable de statut « PROJET ».

## R6. Cohérence intra-équipe

- Si des personnes de même statut (`fonction_qualite`) d'une même équipe ont
  des taux ou plafonds différents (ex. perdiem 15 000 vs 40 000 FCFA/jour ;
  plafond logement 10 000 vs 20 000 FCFA), **ne rien harmoniser
  silencieusement** : lister les écarts dans le rapport de contrôle pour
  validation.

## R7. Cases à cocher

- Jamais cochées par défaut.
- Cohérence imposée : case « Véhicule de l'entreprise » cochée ⇒ la ligne
  « transport pris en charge par l'entreprise » cohérente (montant nul ou vide,
  détail explicite) ; si aucun moyen n'est coché, avertissement.

## R8. Fiche de décharge

- La phrase « Une fiche de décharge des sommes est jointe au présent ordre… »
  doit correspondre à une fiche réellement générée (`--fiches-decharge`) ;
  sinon bloquant (ou le document est livré sans la phrase, après validation).
- La fiche reprend : nom, numéro d'ordre, détail des montants, **total en
  chiffres et en lettres**, date, signature. Si le modèle de fiche n'existe
  pas encore, le proposer à l'utilisateur avant génération.

## R9. Données personnelles

- N'inclure que : nom, fonction, mission. **Aucun numéro privé, aucune
  adresse personnelle** ; tout champ de ce genre est flagré dans le rapport.

## Modèle de données — `avantages` (par personne)

```json
"avantages": {
  "logement":            {"actif": true, "nuitees": 6, "detail": "…"},
  "transport":           {"actif": true, "detail": "…"},
  "transport_urbain":    {"actif": false, "detail": "…"},
  "indemnite_mission":   {"actif": true, "taux_journalier": 40000,
                          "nb_jours": 6,
                          "type": "Forfait tout compris | Perdiem mission",
                          "detail": "…"},
  "credit_communication":{"actif": true, "mode": "forfait | par_jour",
                          "montant": 15000, "nb_jours": 6},
  "connexion_internet":  {"actif": false, "detail": "…"},
  "autre":               {"actif": false, "lignes": [
                            {"libelle": "Carburant", "montant": 25000}]}
}
```

- `accompagnants` n'est **jamais saisi** : le script le calcule (tous les
  autres membres de `equipe_id`, nom + fonction).
- `moyens_transport` est hérité de l'équipe, surchargeable au niveau
  personne.

## Codes de transport reconnus (cases)

`vehicule_entreprise`, `vehicule_personnel`, `transport_commercial`,
`avion`, `transport_pris_en_charge`. Rendu : `⌧` cochée / `🞏` non cochée,
avec libellés français « Véhicule de l'entreprise », « Véhicule personnel »,
« Transport commercial », « Avion ».
