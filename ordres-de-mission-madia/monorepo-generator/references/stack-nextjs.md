# Référence Stack : Next.js / TypeScript

## Architecture & Qualité
- **Structure** : Clean Architecture (`src/core/domain`, `src/core/ports`, `src/core/use-cases`, `src/infrastructure`, `src/presentation`, `src/app`).
- **Typage** : TypeScript `strict: true`, `noUncheckedIndexedAccess: true`.
- **Lint & Format** : ESLint (`eslint-config-next`, `@typescript-eslint/strict`) + Prettier. Interdire les imports de `infrastructure/` ou `react`/`next` dans `src/core/domain/`.
- **Tests & Couverture** : Vitest + React Testing Library (`vitest.config.ts`, seuil couverture ≥ 75 %), Playwright pour E2E (`make e2e`).
- **Code mort & Perf** : `knip` pour détecter les exports/fichiers inutilisés, Lighthouse CI (`lighthouserc.json`).
- **Sécurité** : `npm audit --audit-level=high` (0 vulnérabilité High/Critical).
- **SonarQube** : `templates/nextjs/sonar-project.properties` pointant vers `coverage/lcov.info`.
