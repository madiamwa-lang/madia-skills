#!/bin/bash
set -euo pipefail

# Script d'installation du skill ordres-de-mission-madia
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GLOBAL_TARGET="${HOME}/.claude/skills/ordres-de-mission-madia"
PROJECT_TARGET="$(pwd)/.claude/skills/ordres-de-mission-madia"

echo "=== Installation du Skill : ordres-de-mission-madia ==="

# Exclure les artefacts locaux (venv de test, caches, rapports)
src_dir="$(mktemp -d)"
rsync -a --exclude '.venv' --exclude '__pycache__' \
      --exclude '*_Rapport-controle.md' "$SCRIPT_DIR/" "$src_dir/"

# 1. Installation dans le dépôt courant (.claude/skills)
echo "-> Installation dans le dépôt courant (.claude/skills/ordres-de-mission-madia)..."
mkdir -p "$(dirname "$PROJECT_TARGET")"
rm -rf "$PROJECT_TARGET"
cp -r "$src_dir" "$PROJECT_TARGET"
chmod +x "$PROJECT_TARGET/scripts/"*.py

# 2. Installation dans le profil utilisateur (~/.claude/skills, global)
echo "-> Installation dans le profil utilisateur (${GLOBAL_TARGET})..."
mkdir -p "$(dirname "$GLOBAL_TARGET")"
rm -rf "$GLOBAL_TARGET"
cp -r "$src_dir" "$GLOBAL_TARGET"
chmod +x "$GLOBAL_TARGET/scripts/"*.py
rm -rf "$src_dir"

echo "✅ Le skill ordres-de-mission-madia est installé et prêt à l'emploi !"
echo "   - Dans Claude Code : lancez /doctor (ou /skills) puis demandez par exemple :"
echo "     « Génère les ordres de mission du SIGIF 3 » (déclencheurs : ordre de mission,"
echo "     ordre de service, OS-OM, per diem, fiche de mission…)"
echo "   - Les scripts python nécessitent python-docx : uv pip install python-docx"
