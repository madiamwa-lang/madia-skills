# Skill `monorepo-generator`

Un skill générique, autonome et partageable ([Claude Code](https://claude.com/claude-code) et tout agent IA) pour générer des **monorepos multi-stacks** structurés selon la **Clean Architecture (Hexagonale)** avec une chaîne complète d'**Assurance Qualité locale** — et dont le livrable est **garanti compilable et démarrable**.

## Contenu du Skill

- `SKILL.md` : Orchestrateur principal (questionnaire interactif, workflow en 6 étapes, règles d'or, leçons de fiabilité).
- `references/` : Guides techniques (`clean-architecture.md`, `transverse.md`, `stack-nextjs.md`, `stack-python.md`, `stack-java.md`, `stack-odoo.md`, `stack-go.md`).
- `templates/` : Modèles de configuration prêts à l'emploi (`transverse/`, `java/`, `python/`, `nextjs/`, `odoo/`).
- `scripts/` : Outillage portable :
  - `check-prereqs.sh` — prérequis système (stoppe avec les commandes d'installation exactes si bloquant) ;
  - `detect-env.sh` — détection de l'existant (idempotence, jamais d'écrasement sans validation) ;
  - `verify.sh` — contrôles statiques (fichiers présents, syntaxe compose/stack) ;
  - `smoke-test.sh` — **test de démarrage** : `docker compose config`, `make -n`, compilation + tests backend (`./mvnw test`, ArchUnit inclus), install/tests/lint/**build** frontend, scan secrets (gitleaks). Exit 1 si échec.
- `install-skill.sh` / `install-skill.ps1` : installation rapide (copie projet `.claude/skills/` + profil utilisateur `~/.claude/skills/`).

## Installation

### Sous Linux / macOS / WSL2
```bash
git clone https://github.com/madiamwa-lang/madia-skills.git
cd madia-skills/monorepo-generator
chmod +x install-skill.sh
./install-skill.sh
```

### Sous Windows (PowerShell)
```powershell
git clone https://github.com/madiamwa-lang/madia-skills.git
cd madia-skills\monorepo-generator
.\install-skill.ps1
```

Le skill est alors installé :
1. Dans le dépôt courant (`.claude/skills/monorepo-generator`)
2. Dans votre profil utilisateur (`~/.claude/skills/monorepo-generator`)

## Utilisation

- **Avec Claude Code** : lancez `/monorepo-generator` dans un dossier vide ou un dépôt existant.
- **Avec un autre agent IA (Cursor, Copilot, Codex, Gemini CLI, Windsurf)** : demandez à l'agent de lire `SKILL.md` et de suivre strictement le workflow étape par étape.

## Règles d'Or (extrait)

1. Clean Architecture par défaut — le domaine n'appelle ni framework, ni DB, ni HTTP.
2. Idempotence — relancer le skill ne casse ni ne duplique rien.
3. Jamais de commit/push automatiques.
4. Zéro secret commité (`.env` git-ignoré, modèle dans `.env.example`).
5. Les hooks affichent toujours la commande corrective exacte.
6. **Le projet doit démarrer** — une génération n'est terminée qu'après un `smoke-test.sh` sans échec (backend compile + tests, frontend install + build, compose valide).

## Changelog

- **v1.1** (2026-11-27) : ajout du **smoke test de démarrage** (Étape 6 + règle d'or n°6) ; le repo généré embarque son propre `scripts/smoke-test.sh` ; leçons de fiabilité (peers Angular épinglés sur la même major version, imports standalone Angular, caches de build exclus du lint) ; README/installeur mis à jour.
- **v1.0** : version initiale (workflow 6 étapes, 5 stacks, templates qualité, hooks, SonarQube local).
