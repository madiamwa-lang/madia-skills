# madia-skills

Dépôt des skills AI réutilisables de [@madiamwa-lang](https://github.com/madiamwa-lang) — installables dans Claude Code (`~/.claude/skills/` ou `.claude/skills/` projet) et utilisables par tout agent IA (Copilot, Cursor, Codex, Gemini CLI, Windsurf…) qui sait lire un `SKILL.md`.

## Skills disponibles

| Skill | Description | Installation |
|---|---|---|
| [`monorepo-generator`](monorepo-generator/) | Génère des monorepos multi-stacks en Clean/Hexagonale + Assurance Qualité (tests de frontières ArchUnit/import-linter/ESLint, couverture ≥ 75 %, SonarQube local, hooks Git, Makefile, Docker Compose) avec **smoke test de démarrage** obligatoire. | `cd monorepo-generator && ./install-skill.sh` |
| [`ordres-de-mission-madia`](ordres-de-mission-madia/) | Génère **tous les ordres de service / mission (OS-OM)** MADIA SARL en .docx/.pdf à partir d'un JSON (logo embarqué, charte M@dia, calcule et vérifie per diem, logement, communication…), une page par ordre + signatures dans la page + feuille de visas imprimable, fiches de décharge (avec modalités 75 %), récapitulatif des dépenses et rapport de contrôle. | `cd ordres-de-mission-madia && ./install-skill.sh` (+ `uv pip install python-docx`, LibreOffice pour les PDF) |

## Structure

Chaque skill vit dans son propre dossier : `SKILL.md` (workflow), `references/`, `templates/`, `scripts/` (+ `install-skill.sh` / `install-skill.ps1`).

```bash
git clone https://github.com/madiamwa-lang/madia-skills.git
cd madia-skills/<skill> && ./install-skill.sh
```
