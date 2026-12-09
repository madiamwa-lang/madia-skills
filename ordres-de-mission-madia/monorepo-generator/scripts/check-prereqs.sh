#!/bin/bash
set -euo pipefail

TARGET_PROJECT="${1:-all}"
MISSING_PREREQS=0

echo "============================================================"
echo " [VÉRIFICATION DES PRÉREQUIS SYSTÈME] Cible : ${TARGET_PROJECT}"
echo "============================================================"

# Détection OS
OS="linux"
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    OS="windows"
fi

report_missing() {
    local tool="$1"
    local purpose="$2"
    local install_cmd="$3"
    echo " ❌ [MANQUANT] ${tool} - ${purpose}"
    echo "    👉 Commande recommandée :"
    echo "       ${install_cmd}"
    echo ""
    MISSING_PREREQS=$((MISSING_PREREQS + 1))
}

report_ok() {
    local tool="$1"
    local version="$2"
    echo " ✅ [OK] ${tool} (${version})"
}

# 1. DOCKER & DOCKER COMPOSE (OBLIGATOIRES POUR TOUS)
if command -v docker &> /dev/null; then
    DOCKER_VER=$(docker --version | cut -d ' ' -f3 | tr -d ',')
    report_ok "Docker" "${DOCKER_VER}"
    
    # Vérification daemon actif
    if docker info &> /dev/null; then
        report_ok "Docker Daemon" "En cours d'exécution"
    else
        echo " ⚠️  [ATTENTION] Le démon Docker n'est pas démarré."
        echo "    👉 Démarrez Docker Desktop ou lancez : sudo systemctl start docker"
        echo ""
        MISSING_PREREQS=$((MISSING_PREREQS + 1))
    fi
else
    case "$OS" in
        macos) report_missing "Docker" "Requis pour SonarQube & Odoo" "brew install --cask docker" ;;
        linux) report_missing "Docker" "Requis pour SonarQube & Odoo" "sudo apt-get update && sudo apt-get install -y docker.io docker-compose-plugin" ;;
        windows) report_missing "Docker Desktop" "Requis (activer intégration WSL2)" "winget install Docker.DockerDesktop" ;;
    esac
fi

if docker compose version &> /dev/null; then
    report_ok "Docker Compose" "$(docker compose version --short)"
else
    report_missing "Docker Compose" "Requis pour orchestrer SonarQube & Odoo" "Installer le plugin docker-compose-v2"
fi

# Vérification vm.max_map_count sous Linux / WSL (pour Elasticsearch / SonarQube)
if [[ -f /proc/sys/vm/max_map_count ]]; then
    MAP_COUNT=$(cat /proc/sys/vm/max_map_count)
    if [ "$MAP_COUNT" -lt 262144 ]; then
        echo " ⚠️  [SONARQUBE] vm.max_map_count actuel: $MAP_COUNT (requis >= 262144)"
        echo "    👉 Exécutez : sudo sysctl -w vm.max_map_count=262144"
        echo "    👉 Permanent : echo 'vm.max_map_count=262144' | sudo tee -a /etc/sysctl.conf"
        echo ""
    else
        report_ok "vm.max_map_count" "${MAP_COUNT} >= 262144"
    fi
fi

# 2. GIT & MAKE
if command -v git &> /dev/null; then
    report_ok "Git" "$(git --version | awk '{print $3}')"
else
    report_missing "Git" "Contrôle de version" "sudo apt install git || brew install git"
fi

if command -v make &> /dev/null; then
    report_ok "Make" "$(make --version | head -n1 | awk '{print $3}')"
else
    report_missing "Make" "Automatisation des cibles de build et qualité" "sudo apt install make || brew install make"
fi

# 3. PRÉREQUIS SELON PROJET
# Node.js (frontend / transverse commitlint)
if [[ "$TARGET_PROJECT" =~ ^(frontend|transverse|all|tous)$ ]]; then
    if command -v node &> /dev/null; then
        NODE_VER=$(node -v)
        report_ok "Node.js" "${NODE_VER}"
    else
        report_missing "Node.js LTS (>=20)" "Frontend & commitlint" "nvm install --lts || sudo apt install nodejs npm"
    fi
fi

# Python 3.10 (CRM) / Python 3.11+ (Chatbot)
if [[ "$TARGET_PROJECT" =~ ^(crm|chatbot|transverse|all|tous)$ ]]; then
    PY_BIN=""
    if command -v python3 &> /dev/null && python3 -c "import sys" &> /dev/null; then
        PY_BIN="python3"
    elif command -v python &> /dev/null && python -c "import sys" &> /dev/null; then
        PY_BIN="python"
    elif command -v py &> /dev/null && py -3 -c "import sys" &> /dev/null; then
        PY_BIN="py -3"
    fi

    if [ -n "$PY_BIN" ]; then
        PY_VER=$($PY_BIN --version 2>&1 | awk '{print $2}')
        report_ok "Python 3" "${PY_VER} (${PY_BIN})"
    else
        report_missing "Python" "CRM Odoo & Chatbot" "sudo apt install python3 python3-pip python3-venv || brew install python"
    fi
    
    if command -v uv &> /dev/null; then
        report_ok "uv" "$(uv --version | awk '{print $2}')"
    else
        echo " ℹ️  [RECOMMANDÉ] 'uv' n'est pas installé (gestionnaire ultra-rapide d'environnements Python)"
        echo "    👉 Installation : curl -LsSf https://astral.sh/uv/install.sh | sh"
        echo ""
    fi
fi

# Java JDK 21 & Maven (Middleware)
if [[ "$TARGET_PROJECT" =~ ^(middleware|all|tous)$ ]]; then
    if command -v java &> /dev/null; then
        JAVA_VER=$(java -version 2>&1 | head -n1 | awk -F '"' '{print $2}')
        report_ok "Java JDK" "${JAVA_VER}"
    else
        report_missing "JDK 21 LTS" "Compilation et tests du middleware Spring Boot" "sudo apt install openjdk-21-jdk || brew install openjdk@21"
    fi
    
    if command -v mvn &> /dev/null; then
        report_ok "Maven" "$(mvn -v | head -n1 | awk '{print $3}')"
    else
        echo " ℹ️  [INFO] Maven global absent. Le projet utilisera le wrapper local './mvnw'."
    fi
fi

echo "============================================================"
if [ "$MISSING_PREREQS" -gt 0 ]; then
    echo " 🛑 [ARRÊT] ${MISSING_PREREQS} prérequis bloquant(s) détecté(s)."
    echo "    Veuillez installer les outils requis ci-dessus avant de relancer le skill."
    exit 1
else
    echo " 🎉 Tous les prérequis pour la cible [${TARGET_PROJECT}] sont validés !"
    exit 0
fi
