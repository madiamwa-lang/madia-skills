# Référence : Transverse (Monorepo)

Ce document détaille la configuration des outils partagés par l'ensemble du monorepo.

## 1. Outillage Standard
- **Framework de hooks** : `pre-commit` (Python). Unique pour tout le dépôt. Appelle les outils natifs de chaque stack (Python, Java, Node via hooks locaux).
- **Validation des commits** : `@commitlint/cli` et `@commitlint/config-conventional` (exécute via hook `commit-msg`).
- **Détection des secrets** : `gitleaks` via configuration `gitleaks.toml`.
- **Cohérence des éditeurs** : `.editorconfig` (indentation, charset, fin de ligne, trim trailing whitespace).
- **Qualité des conteneurs** : `hadolint` (linter Dockerfile) et `trivy` (scan vulnérabilités images).

## 2. SonarQube Local (Docker Compose)
- **Fichier** : `docker-compose.sonarqube.yml`
- **Composants** :
  - `sonarqube:community` (port 9000, mémoire JVM allouée, volume data/logs/extensions).
  - `postgres:15-alpine` (base de données dédiée persistante).
- **Prérequis système** :
  - RAM disponible : minimum 4 Go alloués à Docker.
  - Linux/WSL2 : `sysctl -w vm.max_map_count=262144` (permanent dans `/etc/sysctl.conf`).
- **Initialisation automatique (`scripts/init-sonarqube.sh`)** :
  - Attend que SonarQube réponde sur HTTP 9000 (`/api/system/status`).
  - Change le mot de passe initial (`admin` -> mot de passe sécurisé ou conserve le token).
  - Crée les projets SonarQube correspondant aux services sélectionnés (`{{PROJECT_SLUG}}-<service>`).
  - Configure le Quality Gate standard (Couverture >= 75%, 0 vulnérabilité bloquante, Duplication <= 3%).
  - Génère les tokens d'analyse et les enregistre dans le fichier `.env` local (`SONAR_TOKEN_FRONTEND`, `SONAR_TOKEN_CRM`, etc.).

## 3. Makefile Unifié
Le Makefile à la racine du monorepo expose une API cohérente pour chaque composant :
```makefile
make setup      # Installe les dépendances, environnements virtuels et hooks
make lint       # Analyse statique sans modification
make format     # Application automatique du formatage
make test       # Tests unitaires et d'intégration
make coverage   # Rapport de couverture avec seuil bloquant 75%
make security   # Scan SAST, audit dépendances, secrets
make sonar      # Exécution de l'analyse SonarQube locale
make quality    # Enchaîne l'ensemble des vérifications (à passer avant tout merge)
make mutation   # Tests de mutation (Java PIT, à la demande)
make e2e        # Tests End-to-End (Playwright pour frontend)
```

## 4. Stratégie des Hooks Git
- **`pre-commit`** :
  - Formatage rapide (Prettier, Ruff, Spotless).
  - Lint rapide sur fichiers indexés (`git diff --staged`).
  - Scan de secrets Gitleaks.
  - Temps d'exécution cible : **< 30 secondes**.
- **`commit-msg`** :
  - Validation du format Conventional Commits (`feat:`, `fix:`, `chore:`, etc.).
- **`pre-push`** :
  - Exécution complète des tests unitaires avec couverture.
  - Audit de vulnérabilités des dépendances (npm audit, pip-audit, dependency-check).
  - Bloque le push si la couverture < 75% ou vulnérabilité haute/critique.
