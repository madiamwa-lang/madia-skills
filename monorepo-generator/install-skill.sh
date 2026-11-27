#!/bin/bash
set -euo pipefail

# Script d'installation du skill monorepo-generator pour un développeur
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GLOBAL_TARGET="${HOME}/.claude/skills/monorepo-generator"
PROJECT_TARGET="$(pwd)/.claude/skills/monorepo-generator"

echo "=== Installation du Skill : monorepo-generator ==="

# 1. Installation au niveau du répertoire courant (.claude/skills)
echo "-> Installation dans le dépôt courant (.claude/skills/monorepo-generator)..."
mkdir -p "$(dirname "$PROJECT_TARGET")"
rm -rf "$PROJECT_TARGET"
cp -r "$SCRIPT_DIR" "$PROJECT_TARGET"
chmod +x "$PROJECT_TARGET/scripts/"*.sh 2>/dev/null || true

# 2. Installation au niveau global (~/.claude/skills)
echo "-> Installation dans le profil utilisateur (${GLOBAL_TARGET})..."
mkdir -p "$(dirname "$GLOBAL_TARGET")"
rm -rf "$GLOBAL_TARGET"
cp -r "$SCRIPT_DIR" "$GLOBAL_TARGET"
chmod +x "$GLOBAL_TARGET/scripts/"*.sh 2>/dev/null || true

echo "✅ Le skill monorepo-generator est installé et prêt à l'emploi !"
echo "   - Dans Claude Code : tapez /monorepo-generator"
echo "   - Avec tout autre agent IA : demandez-lui de lire .claude/skills/monorepo-generator/SKILL.md"
