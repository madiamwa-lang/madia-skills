#!/bin/bash
set -euo pipefail

OVERALL_SUCCESS=true

echo "============================================================"
echo " [VÉRIFICATION QUALITÉ & ARCHITECTURE] Monorepo"
echo "============================================================"

log_pass() { echo "  ✅ [SUCCÈS] $1"; }
log_fail() { echo "  ❌ [ÉCHEC]  $1"; OVERALL_SUCCESS=false; }
log_warn() { echo "  ⚠️  [ATTENTION] $1"; }

echo ""
echo "--- 1. Contrôles Transverses ---"
for f in ".pre-commit-config.yaml" "commitlint.config.js" ".editorconfig" "Makefile" "docker-compose.sonarqube.yml" "AGENTS.md"; do
    if [ -f "$f" ]; then
        log_pass "$f présent"
    else
        log_fail "$f manquant"
    fi
done

if command -v gitleaks &> /dev/null; then
    GITLEAKS_CFG="gitleaks.toml"
    [ ! -f "$GITLEAKS_CFG" ] && GITLEAKS_CFG=".claude/skills/monorepo-generator/templates/transverse/gitleaks.toml"
    if [ -f "$GITLEAKS_CFG" ] && gitleaks detect --no-git --config="$GITLEAKS_CFG" &> /dev/null; then
        log_pass "Scan Gitleaks : aucun secret détecté"
    elif [ -f "$GITLEAKS_CFG" ]; then
        log_fail "Gitleaks : secrets potentiels détectés"
    fi
else
    log_warn "gitleaks non installé dans le PATH"
fi

echo ""
echo "--- 2. Contrôles des Services (backend/* et frontend/*) ---"
for dir in backend/* frontend/*; do
    [ -d "$dir" ] || continue
    echo " -> Inspection de $dir"
    if [ -f "$dir/pyproject.toml" ]; then
        log_pass "$dir : pyproject.toml présent"
        if command -v ruff &> /dev/null; then
            ruff check "$dir" &> /dev/null && log_pass "$dir : Ruff OK" || log_fail "$dir : Ruff a détecté des erreurs (ruff check --fix $dir)"
        fi
    elif [ -f "$dir/pom.xml" ]; then
        log_pass "$dir : pom.xml présent"
    elif [ -f "$dir/package.json" ]; then
        log_pass "$dir : package.json présent"
    elif [ -f "$dir/go.mod" ]; then
        log_pass "$dir : go.mod présent"
    else
        log_warn "$dir : aucun descripteur de stack détecté (pyproject.toml, pom.xml, package.json, go.mod)"
    fi
done

echo ""
echo "============================================================"
if [ "$OVERALL_SUCCESS" = true ]; then
    echo " 🎉 BILAN : L'ensemble des contrôles exécutés est au statut VALIDE."
    exit 0
else
    echo " ⚠️  BILAN : Certains contrôles ont échoué. Corrigez les points ❌ ci-dessus."
    exit 1
fi
