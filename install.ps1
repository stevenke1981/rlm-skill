# Install rlm skill for OpenCode, Codex, and Claude Code (Windows).
# Copies from this repo directory — no remote download required.

$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillName = "rlm"

function Install-Skill {
    param(
        [string]$TargetDir,
        [string]$Label
    )

    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
    Copy-Item (Join-Path $ScriptDir "SKILL.md") (Join-Path $TargetDir "SKILL.md") -Force
    Copy-Item (Join-Path $ScriptDir "rlm.py") (Join-Path $TargetDir "rlm.py") -Force

    Write-Host "  ✓ $Label" -ForegroundColor Green
    Write-Host "    → $TargetDir" -ForegroundColor DarkGray
}

Write-Host ""
Write-Host "Installing rlm skill from: $ScriptDir" -ForegroundColor DarkGray
Write-Host ""

$userHome = $env:USERPROFILE

Install-Skill (Join-Path $userHome ".claude\skills\$SkillName") "Claude Code (~/.claude/skills/)"
Install-Skill (Join-Path $userHome ".codex\skills\$SkillName") "Codex (~/.codex/skills/)"
Install-Skill (Join-Path $userHome ".agents\skills\$SkillName") "OpenCode / Codex (~/.agents/skills/)"
Install-Skill (Join-Path $userHome ".config\opencode\skills\$SkillName") "OpenCode (~/.config/opencode/skills/)"

Write-Host ""
Write-Host "Done. Skill installed to all supported agent paths." -ForegroundColor Green
Write-Host ""
Write-Host "Project-local install (optional):" -ForegroundColor DarkGray
Write-Host "  Copy-Item -Recurse '$ScriptDir' '.codex\skills\$SkillName'" -ForegroundColor DarkGray
Write-Host "  # or .agents\skills\ / .opencode\skills\ / .claude\skills\$SkillName" -ForegroundColor DarkGray
Write-Host ""