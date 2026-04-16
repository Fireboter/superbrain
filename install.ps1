# SuperBrain Installer — Windows PowerShell
# Usage: irm https://raw.githubusercontent.com/[author]/claude-superbrain/main/install.ps1 | iex
# Or:    .\install.ps1
# Or:    .\install.ps1 -UpdateOnly  (preserves user customizations)

param(
    [switch]$UpdateOnly
)

$ErrorActionPreference = "Continue"
$RepoDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BrainDir = Join-Path $env:USERPROFILE ".brain"
$ClaudeDir = Join-Path $env:USERPROFILE ".claude"

Write-Host ""
Write-Host "🧠 SuperBrain Installer" -ForegroundColor Cyan
Write-Host "────────────────────────────────" -ForegroundColor Cyan

# Step 1 — Create ~/.brain/ from template
Write-Host "→ [1/8] Setting up ~/.brain/ directory..." -ForegroundColor Yellow

$TemplateDir = Join-Path $RepoDir "template"

if ($UpdateOnly) {
    Write-Host "  Update mode: preserving user customizations..." -ForegroundColor Gray
    # Copy only files that don't already exist
    Get-ChildItem -Recurse -File $TemplateDir | ForEach-Object {
        $RelPath = $_.FullName.Substring($TemplateDir.Length + 1)
        $Dest = Join-Path $BrainDir $RelPath
        if (-not (Test-Path $Dest)) {
            New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
            Copy-Item $_.FullName $Dest
        }
    }
} else {
    if (Test-Path $BrainDir) {
        Write-Host "  ~/.brain/ already exists — merging (your files are safe)..." -ForegroundColor Gray
        # Copy only missing files
        Get-ChildItem -Recurse -File $TemplateDir | ForEach-Object {
            $RelPath = $_.FullName.Substring($TemplateDir.Length + 1)
            $Dest = Join-Path $BrainDir $RelPath
            if (-not (Test-Path $Dest)) {
                New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
                Copy-Item $_.FullName $Dest
            }
        }
    } else {
        Copy-Item -Recurse $TemplateDir $BrainDir
    }
}

# Step 2 — Merge BRAIN.md rules into ~/.claude/CLAUDE.md
Write-Host "→ [2/8] Adding SuperBrain to Claude Code config..." -ForegroundColor Yellow
$ClaudeMd = Join-Path $ClaudeDir "CLAUDE.md"
$BrainMd = Join-Path $BrainDir "BRAIN.md"

New-Item -ItemType Directory -Force -Path $ClaudeDir | Out-Null

if (Test-Path $ClaudeMd) {
    $Existing = Get-Content $ClaudeMd -Raw
    if ($Existing -notmatch "## SuperBrain") {
        Add-Content $ClaudeMd "`n## SuperBrain`n"
        Add-Content $ClaudeMd "BRAIN.md is loaded at ``~/.brain/BRAIN.md``. It defines your global identity, rules, and routing."
        Add-Content $ClaudeMd "INDEX.md is at ``~/.brain/INDEX.md``. It is the lightweight project map loaded every session.`n"
        Add-Content $ClaudeMd (Get-Content $BrainMd -Raw)
        Write-Host "  Appended SuperBrain section to CLAUDE.md" -ForegroundColor Gray
    } else {
        Write-Host "  SuperBrain section already present — skipping" -ForegroundColor Gray
    }
} else {
    $Content = "# Claude Code — Global Configuration`n`n## SuperBrain`n`n"
    $Content += "BRAIN.md is loaded at ``~/.brain/BRAIN.md``.`n"
    $Content += (Get-Content $BrainMd -Raw)
    Set-Content $ClaudeMd $Content
}

# Step 3 — Install required plugins
Write-Host "→ [3/8] Installing required plugins..." -ForegroundColor Yellow
$ClaudeCmd = Get-Command claude -ErrorAction SilentlyContinue
if ($ClaudeCmd) {
    claude plugin install claude-mem@thedotmack 2>$null
    claude plugin install context7@claude-plugins-official 2>$null
    claude plugin install superpowers@claude-plugins-official 2>$null
} else {
    Write-Host "  claude CLI not found — install plugins manually:" -ForegroundColor Red
    Write-Host "  claude plugin install claude-mem@thedotmack" -ForegroundColor Gray
    Write-Host "  claude plugin install context7@claude-plugins-official" -ForegroundColor Gray
}

# Step 4 — Merge hooks into ~/.claude/settings.json
Write-Host "→ [4/8] Configuring hooks..." -ForegroundColor Yellow
$Settings = Join-Path $ClaudeDir "settings.json"
$TemplateSettings = Join-Path $BrainDir ".claude" | Join-Path -ChildPath "settings.json"

if (-not (Test-Path $Settings)) {
    Copy-Item $TemplateSettings $Settings
    Write-Host "  Created settings.json with SuperBrain hooks" -ForegroundColor Gray
} else {
    Write-Host "  settings.json already exists — merge hooks manually from:" -ForegroundColor Yellow
    Write-Host "  $TemplateSettings" -ForegroundColor Gray
}

# Step 5 — Run graphify if available
Write-Host "→ [5/8] Building initial knowledge graph..." -ForegroundColor Yellow
$GraphifyCmd = Get-Command graphify -ErrorAction SilentlyContinue
if ($GraphifyCmd) {
    graphify $BrainDir --obsidian 2>$null
} else {
    Write-Host "  graphify not found — install with: pip install graphify" -ForegroundColor Yellow
    Write-Host "  Then run: graphify ~/.brain --obsidian" -ForegroundColor Gray
}

# Step 6 — Initialize git in ~/.brain/
Write-Host "→ [6/8] Initializing git in ~/.brain/ for self-modification tracking..." -ForegroundColor Yellow
$GitDir = Join-Path $BrainDir ".git"
if (-not (Test-Path $GitDir)) {
    git -C $BrainDir init -q
    git -C $BrainDir add -A
    git -C $BrainDir commit -q -m "brain: initial SuperBrain install"
    Write-Host "  Initialized git repo at ~/.brain/" -ForegroundColor Gray
} else {
    Write-Host "  Git repo already exists at ~/.brain/" -ForegroundColor Gray
}

# Step 7 — Run onboarding
Write-Host "→ [7/8] Running onboarding..." -ForegroundColor Yellow
if (-not $UpdateOnly) {
    $OnboardScript = Join-Path $RepoDir "onboarding" | Join-Path -ChildPath "onboard.py"
    python3 $OnboardScript --brain-dir $BrainDir
} else {
    Write-Host "  Skipping onboarding (update mode)" -ForegroundColor Gray
}

# Step 8 — Print success
Write-Host ""
Write-Host "────────────────────────────────" -ForegroundColor Cyan
Write-Host "✅ SuperBrain installed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Open any project in Claude Code"
Write-Host "  2. The brain will activate automatically"
Write-Host "  3. Send a message to get started"
Write-Host ""
Write-Host "Your brain lives at: ~/.brain/" -ForegroundColor Cyan
Write-Host "Edit ~/.brain/BRAIN.md to customize identity and rules."
Write-Host ""
