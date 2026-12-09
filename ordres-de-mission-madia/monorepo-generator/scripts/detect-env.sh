#!/bin/bash
set -euo pipefail

echo "============================================================"
echo " [DÉTECTION ENVIRONNEMENT] Analyse du Monorepo"
echo "============================================================"

# Détection de l'OS
OS_TYPE="$(uname -s)"
case "${OS_TYPE}" in
    Linux*)
        if grep -qi microsoft /proc/version 2>/dev/null; then
            OS_NAME="Windows (WSL2)"
        else
            OS_NAME="Linux"
        fi
        ;;
    Darwin*) OS_NAME="macOS" ;;
    CYGWIN*|MINGW*|MSYS*) OS_NAME="Windows (Natif / Git Bash - ⚠️ WSL2 recommandé)" ;;
    *) OS_NAME="Inconnu (${OS_TYPE})" ;;
esac
echo " Système d'exploitation détecté : ${OS_NAME}"

echo ""
echo "--- Services & Applications Détectés ---"
for base in backend frontend observability; do
    if [ -d "$base" ]; then
        echo " [DOSSIER] $base/"
        for sub in "$base"/*; do
            [ -d "$sub" ] && echo "   - $sub"
        done
    else
        echo " [ABSENT ] $base/"
    fi
done

echo ""
echo "--- Fichiers Transverses & Qualité ---"
check_file() {
    local file="$1"
    local label="$2"
    if [ -f "$file" ]; then
        echo " [PRÉSENT] $label ($file)"
    else
        echo " [ABSENT ] $label ($file)"
    fi
}

check_file ".pre-commit-config.yaml" "Pre-commit Hooks"
check_file "commitlint.config.js" "Commitlint (Conventional Commits)"
check_file "gitleaks.toml" "Gitleaks Config"
check_file ".editorconfig" "EditorConfig"
check_file "Makefile" "Makefile unifié"
check_file "docker-compose.yml" "Docker Compose"
check_file "docker-compose.sonarqube.yml" "SonarQube Local Compose"
check_file "AGENTS.md" "Instructions Agents IA (AGENTS.md)"

echo "============================================================"
echo " Détection terminée."
echo "============================================================"
