# Script d'installation du skill monorepo-generator sous Windows PowerShell
$ErrorActionPreference = "Stop"

$ScriptDir = $PSScriptRoot
$GlobalTarget = "$env:USERPROFILE\.claude\skills\monorepo-generator"
$ProjectTarget = Join-Path (Get-Location) ".claude\skills\monorepo-generator"

Write-Host "=== Installation du Skill : monorepo-generator ===" -ForegroundColor Cyan

# 1. Niveau projet courant
Write-Host "-> Installation dans le dépôt courant (.claude/skills/monorepo-generator)..."
New-Item -ItemType Directory -Force -Path (Split-Path $ProjectTarget) | Out-Null
if (Test-Path $ProjectTarget) { Remove-Item -Recurse -Force $ProjectTarget }
Copy-Item -Recurse -Force $ScriptDir $ProjectTarget

# 2. Niveau global utilisateur
Write-Host "-> Installation dans le profil utilisateur ($GlobalTarget)..."
New-Item -ItemType Directory -Force -Path (Split-Path $GlobalTarget) | Out-Null
if (Test-Path $GlobalTarget) { Remove-Item -Recurse -Force $GlobalTarget }
Copy-Item -Recurse -Force $ScriptDir $GlobalTarget

Write-Host "Le skill monorepo-generator est installé et prêt à l'emploi !" -ForegroundColor Green
Write-Host " - Dans Claude Code : tapez /monorepo-generator"
Write-Host " - Avec tout autre agent IA : demandez-lui de lire .claude/skills/monorepo-generator/SKILL.md"
