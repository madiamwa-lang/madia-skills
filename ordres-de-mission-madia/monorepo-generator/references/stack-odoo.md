# Référence Stack : Odoo 16+

## Architecture & Qualité
- **Environnement** : Python 3.10 (via `uv` ou `pyenv`), PostgreSQL via Docker (`templates/odoo/docker-compose.odoo.yml`).
- **Structure modulaire** : Isoler la logique métier pure dans des services/helpers Python testables unitairement hors ORM quand c'est possible, et garder les modèles Odoo (`models/`) fins.
- **Lint & Format** : `pylint-odoo` (`templates/odoo/.pylintrc-odoo`) + `ruff` + `pre-commit` OCA (`templates/odoo/.pre-commit-config.yaml`).
- **Tests & Couverture** : Runner de tests Odoo (`--test-enable --stop-after-init`) + `coverage.py` (seuil ≥ 75 %).
- **Sécurité** : `bandit`, `semgrep`, `pip-audit`.
