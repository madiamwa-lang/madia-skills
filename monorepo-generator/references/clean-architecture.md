# Référence : Clean Architecture & Architecture Hexagonale

Par défaut, chaque service généré dans le monorepo suit les principes de la **Clean Architecture / Architecture Hexagonale (Ports & Adapters)**.

## 1. Règle d'Or : Inversion des Dépendances
Les dépendances pointent **toujours vers l'intérieur** (vers le domaine métier) :
- `domain/` : **Zéro dépendance externe** (aucun framework web, ORM, client HTTP ou SDK cloud). Contient les entités, value objects, règles métier et ports (interfaces).
- `application/` : Orchestre les cas d'usage (`use_cases/` ou `services/`). Dépend uniquement de `domain/`.
- `infrastructure/` : Implémente les ports sortants (bases de données, clients HTTP/Kafka/LLM, cache, stockage). Dépend de `domain/` et `application/`.
- `interfaces/` (ou `presentation/`) : Points d'entrée (contrôleurs REST/GraphQL, CLI, webhooks, UI). Appelle `application/`.

## 2. Arborescence Standard par Stack

### Python (FastAPI / LangChain / Services)
```text
backend/<service>/
├── src/
│   └── <package>/
│       ├── domain/
│       │   ├── entities/
│       │   ├── value_objects/
│       │   └── ports/            # Protocol / ABC
│       ├── application/
│       │   └── use_cases/
│       ├── infrastructure/
│       │   ├── persistence/
│       │   └── external/
│       └── interfaces/
│           └── api/              # Routers FastAPI / DTOs
├── tests/
│   ├── unit/
│   ├── integration/
│   └── architecture/             # Tests import-linter / frontières
└── pyproject.toml
```

### Java (Spring Boot / Maven)
```text
backend/<service>/
├── src/
│   ├── main/java/<base_package>/
│   │   ├── domain/
│   │   │   ├── model/
│   │   │   └── port/
│   │   ├── application/
│   │   │   └── usecase/
│   │   ├── infrastructure/
│   │   │   └── persistence/
│   │   └── interfaces/
│   │       └── web/              # @RestController
│   └── test/java/<base_package>/
│       └── architecture/
│           └── ArchitectureTest.java  # ArchUnit obligatoire
└── pom.xml
```

### Frontend (Next.js / React TypeScript)
```text
frontend/<app>/
├── src/
│   ├── core/
│   │   ├── domain/               # Types métier & règles pures
│   │   ├── ports/                # Interfaces repositories / services
│   │   └── use-cases/            # Logique applicative indépendante de React
│   ├── infrastructure/
│   │   └── api/                  # Implémentations fetch / axios / adapters
│   ├── presentation/
│   │   ├── components/           # Composants UI réutilisables
│   │   └── hooks/                # Hooks React branchés sur les use-cases
│   └── app/                      # Next.js App Router (pages & layouts uniquement)
└── tests/
```

### Go (Clean Architecture)
```text
backend/<service>/
├── cmd/api/main.go               # Injection de dépendances (Composition Root)
├── internal/
│   ├── domain/                   # Entités & interfaces repositories
│   ├── application/              # Use cases
│   ├── infrastructure/           # DB, HTTP clients, messaging
│   └── interfaces/http/          # Handlers Gin/Echo/Chi
└── go.mod
```

## 3. Vérification Automatisée des Frontières
- **Java** : `ArchUnitTest.java` (bloquant dans `mvn test`).
- **Python** : `import-linter` configuré dans `pyproject.toml` (interdit `domain` -> `infrastructure`/`interfaces`).
- **TypeScript / Next.js** : Règle ESLint `no-restricted-imports` ou `eslint-plugin-boundaries` empêchant `core/domain` d'importer `react`, `next` ou `infrastructure`.
