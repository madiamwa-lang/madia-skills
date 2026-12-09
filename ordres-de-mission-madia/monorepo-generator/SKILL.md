---
name: monorepo-generator
description: Génère un monorepo complet et générique pour tout nouveau projet en priorisant la Clean Architecture (Hexagonale) et l'Assurance Qualité rigoureuse (linting, formatage, typage strict, tests, couverture >= 75%, SAST, hooks pre-commit/pre-push, SonarQube local, Makefile unifié, Docker Compose, AGENTS.md). Interroge l'utilisateur sur ses stacks et paramètres avant toute génération.
allowed-tools:
  - run_command
  - read_file
  - write_file
  - edit_file
---

# Skill Générique : `monorepo-generator`

Ce skill génère de zéro (ou structure proprement) un **monorepo multi-stacks** prêt pour la production, fondé sur deux piliers non négociables par défaut :
1. **Clean Architecture / Architecture Hexagonale** sur chaque service (isolation du domaine métier, inversion de dépendances, tests de frontières automatisés).
2. **Assurance Qualité Rigoureuse** (couverture ≥ 75 %, 0 vulnérabilité High/Critical, complexité cyclomatique ≤ 10, duplication ≤ 3 %, SonarQube Quality Gate A, hooks Git `pre-commit` / `commit-msg` / `pre-push`, Makefile unifié).

---

## ⚠️ CONTRAINTE NON NÉGOCIABLE (Étape 0)

Dès l'invocation de ce skill, **AUCUNE** création de dossier, écriture de fichier, détection ou installation ne doit être effectuée avant d'avoir interrogé l'utilisateur sur les paramètres de son projet et obtenu sa réponse.

---

## Workflow d'Exécution

### 1. Questionnaire de Cadrage Projet (Obligatoire)
Poser en une seule fois un questionnaire clair avec valeurs par défaut recommandées :

1. **Identité du projet** :
   - Nom du projet (ex: `Mon Projet`) et slug technique (ex: `mon-projet`, utilisé pour SonarQube, Docker, packages).
2. **Système d'exploitation (OS)** :
   - `Linux`, `macOS`, ou `Windows` (**aviser fermement que WSL2 + Ubuntu 22.04+ est requis sous Windows** pour Docker, les scripts bash et les hooks Git).
3. **Architecture logicielle** :
   - **[Recommandé par défaut] Clean Architecture / Architecture Hexagonale** (`domain/`, `application/`, `infrastructure/`, `interfaces/` avec tests de frontières : ArchUnit, import-linter, eslint-boundaries).
   - Alternative : Architecture en couches classique (N-Tier).
4. **Applications et services du monorepo** (l'utilisateur précise le nom et la stack de chaque module) :
   - **Frontend (`frontend/<app>/`)** : Next.js (TypeScript), React/Vite (TypeScript), ou aucun.
   - **Backend (`backend/<service>/`)** :
     - Python (FastAPI / LangChain / Django / Flask)
     - Java (Spring Boot, JDK 21 LTS, Maven)
     - Odoo 16+ (modules métier Python)
     - Node.js / TypeScript (NestJS / Express)
     - Go (Gin / Echo / Fiber)
   - **Observabilité & Infra (`observability/`, `docker-compose.yml`)** :
     - SonarQube local (inclus par défaut), PostgreSQL, Redis, Kafka, Prometheus/Grafana (à la demande).
5. **Seuils d'Assurance Qualité** (valeurs par défaut à confirmer) :
   - Couverture minimale : `75%`
   - Vulnérabilités High/Critical autorisées : `0`
   - Complexité cyclomatique max par fonction : `10`
   - Duplication maximale : `<= 3%`
   - Quality Gate SonarQube : Note `A`
6. **Interopérabilité Agents IA** :
   - **[Recommandé par défaut] Oui** : générer `AGENTS.md` à la racine et `docs/installation/AGENTS-installation.md` + `docs/installation/guide-installation-environnement-dev.md` pour que tout agent (Claude Code, Copilot, Cursor, Codex, Gemini CLI, Windsurf) respecte l'architecture et la qualité.

---

### 2. Vérification des Prérequis Système
Exécuter `scripts/check-prereqs.sh` en fonction des stacks choisies par l'utilisateur :
- **Docker & Docker Compose** (obligatoires pour SonarQube et services locaux ; ≥ 4 Go RAM, `vm.max_map_count=262144` sous Linux/WSL2).
- **Git** et **Make**.
- Prérequis spécifiques selon les stacks choisies (Node.js LTS, Python 3.10/3.11+ via `uv`/`pyenv`, JDK 21 LTS + Maven wrapper, Go 1.22+).

> 🛑 **Règle absolue** : Ne jamais installer silencieusement un prérequis système. Signaler ce qui manque avec la commande exacte adaptée à l'OS (`apt`, `brew`, `winget`/`wsl`) et s'arrêter si un prérequis est bloquant.

---

### 3. Détection de l'Existant (Idempotence)
Exécuter `scripts/detect-env.sh` dans le répertoire cible :
- Vérifier si des dossiers (`backend/`, `frontend/`, `docs/`) ou des fichiers (`Makefile`, `docker-compose.yml`, `.pre-commit-config.yaml`) existent déjà.
- Présenter un résumé clair. Ne jamais écraser un fichier existant sans validation explicite.

---

### 4. Présentation du Plan d'Action
Avant toute écriture, présenter à l'utilisateur :
- L'arborescence complète qui sera générée (racine + Clean Architecture de chaque service).
- La liste exacte des fichiers créés ou fusionnés.
- Les outils qualité et hooks qui seront configurés.
> ✋ **Attendre la validation explicite de l'utilisateur avant d'exécuter la génération.**

---

### 5. Génération du Monorepo & Clean Architecture
1. **Charger les références pertinentes** depuis `references/` :
   - Toujours charger `references/clean-architecture.md` et `references/transverse.md`.
   - Charger uniquement les fiches des stacks sélectionnées (`stack-nextjs.md`, `stack-python.md`, `stack-java.md`, `stack-odoo.md`, `stack-go.md`).
2. **Créer l'arborescence Clean Architecture** pour chaque service/application dans `backend/` et `frontend/`, avec des fichiers de démarrage propres et des tests de frontières d'architecture.
3. **Générer les fichiers transverses** à la racine depuis `templates/transverse/` en remplaçant les variables (`{{PROJECT_NAME}}`, `{{PROJECT_SLUG}}`, services, ports) :
   - `Makefile` (cibles unifiées : `setup`, `lint`, `format`, `test`, `coverage`, `security`, `sonar`, `quality`)
   - `docker-compose.yml` et `docker-compose.sonarqube.yml`
   - `.pre-commit-config.yaml`, `commitlint.config.js`, `gitleaks.toml`, `.editorconfig`, `.gitignore`, `.env.example`
   - `README.md` et `AGENTS.md`
   - **Copier `scripts/smoke-test.sh` du skill dans `<repo>/scripts/`** : le repo généré embarque son propre test de démarrage ré-exécutable (CI locale, hooks post-génération, agents).
4. **Appliquer les templates qualité par stack** depuis `templates/<stack>/` (`pyproject.toml`, `checkstyle.xml`, `ArchUnitTest.java`, `.eslintrc.json`, `vitest.config.ts`, `sonar-project.properties`, etc.).
5. **Générer la documentation** dans `docs/architecture/clean-architecture.md` et `docs/installation/`.

> ⚠️ **Leçons de fiabilité (générations précédentes)** :
> - **Frontend Angular/Node** : déclarer en dépendance directe **toutes** les dépendances peers utilisées (`@angular/cdk`, `@angular/platform-browser-dynamic`, ...) épinglées sur la **même major version** que le framework, sinon `npm install` échoue en ERESOLVE.
> - **Composants Angular standalone** : tout élément utilisé dans un template (`router-outlet`, etc.) doit être listé dans le tableau `imports` du décorateur `@Component`.
> - **Ignorer les caches/outdir de build dans ESLint** (`dist/**`, `.angular/**`, `.next/**`, `coverage/**`, `node_modules/**`) : sinon le lint échoue sur des fichiers générés dès le premier build.
> - Nommage : tout écrire sous forme de code minimal **compilable et exécutable**, jamais de pseudo-code ou de fichiers vides placeholder.

---

### 6. Vérification & **Test de Démarrage (Smoke Test)** & Rapport Final
Le monorepo n'est considéré comme **généré avec succès** qu'une fois ce double contrôle passé :

1. Exécuter `scripts/verify.sh` (contrôles statiques) :
   - Présence des configurations transverses (`Makefile`, `docker-compose*.yml`, `.pre-commit-config.yaml`, `AGENTS.md`, etc.).
   - Validité syntaxique (`docker compose config`, descripteurs de stack par service).
2. Exécuter `scripts/smoke-test.sh` (le projet **construit et démarre-t-il vraiment ?**) :
   - `docker compose config` sur chaque compose file.
   - `make -n` sur les cibles clés du Makefile.
   - **Backend** : compilation + tests (`./mvnw test` — unitaires + ArchUnit) pour chaque service doté d'un wrapper ; sinon signaler `make setup` (Maven Wrapper manant) et le signaler comme blocage à traiter avant de conclure.
   - **Frontend** : `npm install` (si `node_modules` absent), tests, lint, **`npm run build`** pour chaque application.
   - Scan secrets (gitleaks si disponible).
3. Afficher un bilan clair (✅ / ⚠️ / ❌) et indiquer les prochaines commandes (`cp .env.example .env`, `make setup`, `make infra-up`, `make sonar-up`).
> 🛑 **Règle absolue** : si le smoke test échoue, **corriger le problème** (paquets à épingler, imports manquants, YAML invalide...) et relancer `scripts/smoke-test.sh` — ne jamais livrer un rapport final avec des ❌ résiduels. Ne jamais installer silencieusement une dépendance projet manquante : l'ajouter (version épinglée cohérente) dans le descripteur concerné, c'est de la réparation de génération, pas une installation système.

---

## Règles d'Or et Invariants
1. **Clean Architecture par défaut** : Le domaine métier ne dépend jamais des frameworks, de la base de données ou des contrôleurs HTTP.
2. **Idempotence** : Relancer le skill ne doit rien casser ni dupliquer.
3. **Historique Git propre** : Ne JAMAIS commiter ni pousser automatiquement sur Git.
4. **Zéro secret commité** : Tout secret passe par `.env` (dans `.gitignore`) avec modèle dans `.env.example`.
5. **Autonomie des hooks** : En cas d'échec d'un contrôle, toujours afficher la commande corrective exacte.
6. **Le projet doit démarrer** : une génération se termine UNIQUEMENT après un `scripts/smoke-test.sh` sans échec (backend compile+tests, frontend install+build, compose valide). Un code non compilable est un livrable défectueux.
