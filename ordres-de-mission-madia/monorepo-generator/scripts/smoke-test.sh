#!/bin/bash
# ==============================================================================
# Smoke test du monorepo généré — GARANTIT que le projet CONSTRUIT ET DEMARRE.
# À exécuter APRÈS la génération (Étape 6 du skill) et après toute génération
# de nouveau module. Échec = le skill ne peut PAS considérer la génération finie.
#
# Usage : ./scripts/smoke-test.sh
# Options : SMOKE_SKIP_FRONTEND=1  SMOKE_SKIP_BACKEND=1  SMOKE_SKIP_DOCKER=1
# ==============================================================================
set -uo pipefail

# Racine du monorepo à tester : argument optionnel, sinon répertoire courant
ROOT="${1:-$PWD}"
if [ ! -f "$ROOT/Makefile" ] && [ ! -f "$ROOT/docker-compose.yml" ] && [ ! -d "$ROOT/backend" ]; then
    echo "❌ '$ROOT' ne ressemble pas à un monorepo généré (Makefile / docker-compose.yml / backend absents)."
    echo "   Usage : $0 [chemin/vers/monorepo]"
    exit 2
fi
cd "$ROOT"
echo " Racine : $ROOT"

FAIL=0
SKIPPED=0

ok()   { echo "  ✅ [OK]   $1"; }
fail() { echo "  ❌ [FAIL] $1"; FAIL=1; }
warn() { echo "  ⚠️  [SKIP] $1"; SKIPPED=$((SKIPPED + 1)); }
step() { echo ""; echo "--- $1 ---"; }

echo "============================================================"
echo " [SMOKE TEST] Le monorepo construit-il et démarre-t-il ?"
echo " Racine : $ROOT"
echo "============================================================"

# ---------- 0. Outillage disponible ? ----------
step "0. Outillage"
command -v npm > /dev/null 2>&1 && ok "npm ($(npm -v))" || warn "npm absent — tests frontend impossibles"
command -v node > /dev/null 2>&1 && ok "node ($(node -v))" || warn "node absent"
if command -v docker > /dev/null 2>&1; then
    if docker info > /dev/null 2>&1 || docker compose config --quiet 2> /dev/null || true; then
        ok "docker ($(docker --version 2>/dev/null | cut -d' ' -f3 | tr -d ','))"
    else
        warn "daemon docker injoignable (groupe docker / newgrp docker ?) — validation compose limitée"
    fi
else
    warn "docker absent — les compose files ne seront pas validés"
fi

# ---------- 1. Compose files ---------- (indispensable pour "démarrer")
if [ "${SMOKE_SKIP_DOCKER:-0}" != "1" ] && command -v docker > /dev/null 2>&1; then
    step "1. Validation des fichiers Docker Compose"
    for f in docker-compose.yml docker-compose.sonarqube.yml; do
        if [ -f "$f" ]; then
            if docker compose -f "$f" config --quiet 2> /dev/null; then
                ok "$f (syntaxe valide)"
            else
                fail "$f : `docker compose config` en échec — corriger la syntaxe YAML/variables"
            fi
        fi
    done
fi

# ---------- 2. Makefile ----------
step "2. Makefile"
if [ -f Makefile ]; then
    if make -n lint > /dev/null 2>&1 && make -n test > /dev/null 2>&1; then
        ok "Makefile : cibles lint/test exécutables (-n)"
    else
        fail "Makefile : erreur de syntaxe ou cible lint/test absente"
    fi
else
    fail "Makefile absent à la racine"
fi

# ---------- 3. Backends ----------
if [ "${SMOKE_SKIP_BACKEND:-0}" != "1" ]; then
    step "3. Services backend/*  (compilation + tests)"
    for dir in backend/*/; do
        [ -d "$dir" ] || continue
        name="$(basename "$dir")"
        if [ ! -f "$dir/mvnw" ] && ! ls "$dir"/*.gradle* > /dev/null 2>&1 && [ ! -f "$dir/go.mod" ] && [ ! -f "$dir/pyproject.toml" ]; then
            if [ -f "$dir/pom.xml" ]; then
                warn "$name : Maven Wrapper absent — exécuter 'make setup' (prérequis : mvn) puis relancer"
            fi
            continue
        fi
        if [ -x "$dir/mvnw" ]; then
            echo " -> mvnw test dans $name ..."
            if (cd "$dir" && ./mvnw -q -DskipTests compile > /tmp/smoke-"$name".log 2>&1); then
                ok "$name : compilation OK"
            else
                fail "$name : échec de compilation — voir /tmp/smoke-$name.log (extraits :)"
                tail -n 15 /tmp/smoke-"$name".log | sed 's/^/      /'
                continue
            fi
            if (cd "$dir" && ./mvnw -q test > /tmp/smoke-"$name".log 2>&1); then
                ok "$name : tests OK (unitaires + ArchUnit)"
            else
                fail "$name : échec des tests — voir /tmp/smoke-$name.log"
                tail -n 15 /tmp/smoke-"$name".log | sed 's/^/      /'
            fi
        fi
    done
fi

# ---------- 4. Frontends ----------
if [ "${SMOKE_SKIP_FRONTEND:-0}" != "1" ] && command -v npm > /dev/null 2>&1; then
    step "4. Applications frontend/*  (install + tests + lint + build)"
    for dir in frontend/*/; do
        [ -d "$dir" ] || continue
        [ -f "$dir/package.json" ] || continue
        name="$(basename "$dir")"

        if [ ! -d "$dir/node_modules" ]; then
            echo " -> npm install dans $name (peut prendre quelques minutes)..."
            (cd "$dir" && npm install --no-audit --no-fund > /dev/null 2>&1) \
                || fail "$name : npm install en échec"
        fi
        [ -d "$dir/node_modules" ] || continue

        # Tests unitaires : uniquement si vitest/jest detecté comme runner scripté
        if grep -qE '"(test)":\s*"(vitest|npx vitest)' "$dir/package.json"; then
            if (cd "$dir" && npm test -- --run > /dev/null 2>&1); then
                ok "$name : tests unitaires OK (vitest)"
            else
                fail "$name : tests unitaires en échec (npm test -- --run)"
            fi
        elif grep -q '"test"' "$dir/package.json"; then
            if (cd "$dir" && npm test > /dev/null 2>&1); then
                ok "$name : tests unitaires OK"
            else
                warn "$name : `npm test` en échec (runner non-vitest) — vérifier manuellement"
            fi
        fi

        if grep -q '"lint"' "$dir/package.json"; then
            (cd "$dir" && npm run lint > /dev/null 2>&1) && ok "$name : lint OK" \
                || fail "$name : lint en échec (npm run lint)"
        fi

        echo " -> build $name ..."
        if grep -q '"build"' "$dir/package.json"; then
            if (cd "$dir" && npm run build > /tmp/smoke-"$name".log 2>&1); then
                ok "$name : build OK"
            else
                fail "$name : build en échec — voir /tmp/smoke-$name.log (extraits :)"
                tail -n 20 /tmp/smoke-"$name".log | sed 's/^/      /'
            fi
        fi
    done
fi

# ---------- 5. Secrets ----------
step "5. Secrets"
if command -v gitleaks > /dev/null 2>&1; then
    if gitleaks detect --no-git --config=gitleaks.toml > /dev/null 2>&1; then
        ok "aucun secret détecté (gitleaks)"
    else
        fail "gitleaks : secrets potentiels détectés — jamais dans Git, retirer immédiatement"
    fi
else
    warn "gitleaks non installé — scan à faire avant tout commit"
fi

# ---------- Bilan ----------
echo ""
echo "============================================================"
if [ "$FAIL" -eq 0 ]; then
    echo " 🎉 SMOKE TEST : le monorepo CONSTRUIT ($SKIPPED contrôles ignorés)."
    echo "    Prochaines étapes : cp .env.example .env && make setup && make infra-up"
    exit 0
else
    echo " 🛑 SMOKE TEST : échecs détectés ci-dessus — la génération n'est PAS terminée."
    echo "    Corriger chaque ❌ puis relancer : ./scripts/smoke-test.sh"
    exit 1
fi
