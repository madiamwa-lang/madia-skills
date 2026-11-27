# madia-skills

Dépôt des skills AI réutilisables de [@madiamwa-lang](https://github.com/madiamwa-lang) — installables dans Claude Code (`~/.claude/skills/` ou `.claude/skills/` projet) et utilisables par tout agent IA (Copilot, Cursor, Codex, Gemini CLI, Windsurf…) qui sait lire un `SKILL.md`.

## Skills disponibles

| Skill | Description | Installation |
|---|---|---|
| [`monorepo-generator`](monorepo-generator/) | Génère des monorepos multi-stacks en Clean/Hexagonale + Assurance Qualité (tests de frontières ArchUnit/import-linter/ESLint, couverture ≥ 75 %, SonarQube local, hooks Git, Makefile, Docker Compose) avec **smoke test de démarrage** obligatoire. | `cd monorepo-generator && ./install-skill.sh` |

## Structure

Chaque skill vit dans son propre dossier : `SKILL.md` (workflow), `references/`, `templates/`, `scripts/` (+ `install-skill.sh` / `install-skill.ps1`).

```bash
git clone https://github.com/madiamwa-lang/madia-skills.git
cd madia-skills/<skill> && ./install-skill.sh
```
