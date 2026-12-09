# Référence Stack : Go (Clean Architecture)

## Architecture & Qualité
- **Structure** : `cmd/api/main.go`, `internal/domain/`, `internal/application/`, `internal/infrastructure/`, `internal/interfaces/http/`.
- **Runtime** : Go 1.22+.
- **Lint & Format** : `gofmt` / `goimports` + `golangci-lint` (incluant `gocyclo` ≤ 10, `gosec`, `staticcheck`, `depguard` pour protéger `internal/domain`).
- **Tests & Couverture** : `go test -race -coverprofile=coverage.out ./...` avec vérification seuil ≥ 75 %.
- **Sécurité** : `govulncheck ./...` (0 vulnérabilité).
