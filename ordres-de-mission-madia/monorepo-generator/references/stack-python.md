# Référence Stack : Python (FastAPI / LangChain / Django)

## Architecture & Qualité
- **Structure** : Clean Architecture (`domain/`, `application/`, `infrastructure/`, `interfaces/`).
- **Gestionnaire** : `uv` (recommandé) ou `pyenv` + `venv`. Python 3.11+ recommandé.
- **Lint & Format** : `ruff check` et `ruff format` (règles `E, W, F, I, B, C4, UP, S, T20`).
- **Typage** : `mypy --strict` sur `src/`.
- **Frontières Clean Architecture** : `import-linter` vérifiant que `domain` n'importe jamais `infrastructure` ou `interfaces`.
- **Tests & Couverture** : `pytest` + `pytest-cov` (`--cov-fail-under=75`, rapport `coverage.xml` pour SonarQube).
- **Sécurité** : `bandit -r src/` + `pip-audit` + `semgrep`.
- **Configuration** : Copier `templates/python/pyproject.toml` et `templates/python/sonar-project.properties`.
