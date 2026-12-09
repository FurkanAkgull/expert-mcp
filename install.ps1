<#
.SYNOPSIS
    Installs or updates the expert kit (agents, skills, templates, packs) in a project folder.

.DESCRIPTION
    Install: copies kit/.claude into <Target>/.claude and adds the kit import block to <Target>/CLAUDE.md.
    -Update: refreshes the kit-owned files and the CORE blocks of the agents. It keeps the profile,
    decisions, the frontmatter and PROJECT blocks of the agents, the docs and the project's own files.
    -Force: replaces conflicting files (agents or skills with the same name but not from the kit),
    after backing them up to .claude/expert/.backup/<timestamp>/. Never touches profile/decisions.
    -DryRun: prints what would happen and changes nothing.

.EXAMPLE
    .\install.ps1 -Target C:\code\my-project
    .\install.ps1 -Target C:\code\my-project -DryRun
    .\install.ps1 -Target C:\code\my-project -Update
#>
[CmdletBinding()]
param(
    [string]$Target = (Get-Location).Path,
    [switch]$Update,
    [switch]$Force,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2

$KitRoot     = Join-Path $PSScriptRoot 'kit'
$Utf8NoBom   = New-Object System.Text.UTF8Encoding($false)
$Stamp       = Get-Date -Format 'yyyyMMdd-HHmmss'
$CoreStart   = '<!-- EXPERT:CORE START'
$CoreEnd     = '<!-- EXPERT:CORE END -->'
$ImportStart = '<!-- EXPERT-KIT:IMPORT START'
$ImportEnd   = '<!-- EXPERT-KIT:IMPORT END -->'
$OwnerMark   = 'kit: expertmcp'
$ProjectOwned = @('.claude/expert/profile.md', '.claude/expert/decisions.md')
# Kit 1.x used Turkish agent and skill names; 2.0 renamed them.
$LegacyAgents = [ordered]@{ 'proje-yoneticisi' = 'project-manager'; 'gelistirici' = 'developer'; 'testci' = 'tester' }
$LegacySkills = [ordered]@{ 'durum' = 'standup'; 'dur' = 'pause'; 'devam' = 'resume-work'; 'triyaj' = 'triage'; 'mcp-kur' = 'mcp-setup' }

$script:Skipped = 0
$script:Backups = 0
$script:Migrated = @()
$script:LegacyFound = $false

function Write-Action([string]$Kind, [string]$Rel) {
    Write-Host ('  {0,-8} {1}' -f $Kind, $Rel)
}

function Read-Text([string]$Path) {
    return [System.IO.File]::ReadAllText($Path)
}

function Write-Text([string]$Path, [string]$Text) {
    if ($DryRun) { return }
    $dir = Split-Path -Parent $Path
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    [System.IO.File]::WriteAllText($Path, $Text, $Utf8NoBom)
}

function Backup-File([string]$Rel) {
    $src = Join-Path $Target $Rel
    if ($DryRun -or -not (Test-Path -LiteralPath $src)) { return }
    $dst = Join-Path (Join-Path $Target ".claude/expert/.backup/$Stamp") $Rel
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
    Copy-Item -LiteralPath $src -Destination $dst -Force
    $script:Backups++
}

function Copy-FromKit([string]$SrcRel, [string]$DstRel) {
    if ($DryRun) { return }
    $dst = Join-Path $Target $DstRel
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
    Copy-Item -LiteralPath (Join-Path $KitRoot $SrcRel) -Destination $dst -Force
}

function Test-SameFile([string]$A, [string]$B) {
    if (-not (Test-Path -LiteralPath $B)) { return $false }
    return (Get-FileHash -LiteralPath $A).Hash -eq (Get-FileHash -LiteralPath $B).Hash
}

function Get-Block([string]$Text, [string]$Start, [string]$End) {
    $i = $Text.IndexOf($Start, [System.StringComparison]::Ordinal)
    if ($i -lt 0) { return $null }
    $j = $Text.IndexOf($End, $i, [System.StringComparison]::Ordinal)
    if ($j -lt 0) { return $null }
    return @{ Start = $i; Length = ($j + $End.Length - $i) }
}

function Get-Count([string]$Text, [string]$Needle) {
    return ([regex]::Matches($Text, [regex]::Escape($Needle))).Count
}

function Convert-Eol([string]$Text, [string]$Like) {
    $lf = $Text -replace "`r`n", "`n"
    if ($Like.Contains("`r`n")) { return $lf -replace "`n", "`r`n" }
    return $lf
}

function Get-RelPath([string]$Full) {
    return ($Full.Substring($KitRoot.Length).TrimStart('\', '/') -replace '\\', '/')
}

# A kit-owned file: create, or refresh (with a backup) when it differs.
function Install-KitFile([string]$Rel) {
    $src = Join-Path $KitRoot $Rel
    $dst = Join-Path $Target $Rel
    if (Test-SameFile $src $dst) { return }
    if (Test-Path -LiteralPath $dst) {
        Backup-File $Rel; Copy-FromKit $Rel $Rel; Write-Action 'update' $Rel
    } else {
        Copy-FromKit $Rel $Rel; Write-Action 'create' $Rel
    }
}

# A project-owned file: only created when missing.
function Install-ProjectFile([string]$Rel) {
    if (Test-Path -LiteralPath (Join-Path $Target $Rel)) { Write-Action 'keep' $Rel; return }
    Copy-FromKit $Rel $Rel; Write-Action 'create' $Rel
}

# An agent: create; or refresh only its CORE block (frontmatter and PROJECT block are kept).
function Install-Agent([string]$Rel) {
    $src = Join-Path $KitRoot $Rel
    $dst = Join-Path $Target $Rel
    if ($DryRun -and $script:Migrated -contains $Rel) {
        # The renamed legacy agent is not on disk in a dry run, but a real run would merge its CORE.
        Write-Action 'merge' "$Rel (CORE refreshed; frontmatter and PROJECT block kept)"
        return
    }
    if (-not (Test-Path -LiteralPath $dst)) { Copy-FromKit $Rel $Rel; Write-Action 'create' $Rel; return }

    $kitText = Read-Text $src
    $cur = Read-Text $dst
    $kb = Get-Block $kitText $CoreStart $CoreEnd
    $cb = Get-Block $cur $CoreStart $CoreEnd
    if ($null -ne $cb -and (Get-Count $cur $CoreStart) -eq 1 -and (Get-Count $cur $CoreEnd) -eq 1) {
        $kitCore = Convert-Eol $kitText.Substring($kb.Start, $kb.Length) $cur
        if ($kitCore -ceq $cur.Substring($cb.Start, $cb.Length)) { return }
        Backup-File $Rel
        Write-Text $dst ($cur.Substring(0, $cb.Start) + $kitCore + $cur.Substring($cb.Start + $cb.Length))
        Write-Action 'merge' "$Rel (CORE refreshed; frontmatter and PROJECT block kept)"
        return
    }
    if ($Force) {
        Backup-File $Rel; Copy-FromKit $Rel $Rel; Write-Action 'replace' "$Rel (had no kit markers; backed up)"
        return
    }
    Write-Action 'SKIP' "$Rel (exists without kit markers; -Force replaces it after a backup)"
    $script:Skipped++
}

# A file of a skill: kit-owned when the target skill carries the owner mark (or does not exist yet).
function Install-SkillFile([string]$SrcRel, [string]$DstRel, [bool]$OnlyIfEnabled) {
    $parts = $DstRel.Split('/')
    $skillDir = Join-Path $Target ($parts[0..2] -join '/')
    $skillMd = Join-Path $skillDir 'SKILL.md'
    $exists = Test-Path -LiteralPath $skillMd
    $ours = $exists -and ((Read-Text $skillMd).Contains($OwnerMark))
    if ($OnlyIfEnabled -and -not $ours) { return }
    $src = Join-Path $KitRoot $SrcRel
    $dst = Join-Path $Target $DstRel
    if (Test-SameFile $src $dst) { return }
    if ($exists -and -not $ours) {
        if (-not $Force) {
            Write-Action 'SKIP' "$DstRel (a skill with this name exists and is not from the kit; -Force replaces it)"
            $script:Skipped++
            return
        }
        Backup-File $DstRel; Copy-FromKit $SrcRel $DstRel; Write-Action 'replace' "$DstRel (backed up)"
        return
    }
    if (Test-Path -LiteralPath $dst) {
        Backup-File $DstRel; Copy-FromKit $SrcRel $DstRel; Write-Action 'update' $DstRel
    } else {
        Copy-FromKit $SrcRel $DstRel; Write-Action 'create' $DstRel
    }
}

# CLAUDE.md: create it, or add / refresh the kit import block.
function Install-ClaudeMd {
    $src = Join-Path $KitRoot 'CLAUDE.md'
    $dst = Join-Path $Target 'CLAUDE.md'
    if (-not (Test-Path -LiteralPath $dst)) { Copy-FromKit 'CLAUDE.md' 'CLAUDE.md'; Write-Action 'create' 'CLAUDE.md'; return }
    $kitText = Read-Text $src
    $ib = Get-Block $kitText $ImportStart $ImportEnd
    $cur = Read-Text $dst
    $block = Convert-Eol $kitText.Substring($ib.Start, $ib.Length) $cur
    $cb = Get-Block $cur $ImportStart $ImportEnd
    if ($null -eq $cb) {
        $nl = "`n"; if ($cur.Contains("`r`n")) { $nl = "`r`n" }
        Backup-File 'CLAUDE.md'
        Write-Text $dst ($cur.TrimEnd() + $nl + $nl + $block + $nl)
        Write-Action 'append' 'CLAUDE.md (kit import block added at the end)'
        return
    }
    if ($block -ceq $cur.Substring($cb.Start, $cb.Length)) { return }
    Backup-File 'CLAUDE.md'
    Write-Text $dst ($cur.Substring(0, $cb.Start) + $block + $cur.Substring($cb.Start + $cb.Length))
    Write-Action 'update' 'CLAUDE.md (kit import block refreshed)'
}

# Moves 1.x agents and skills to their 2.0 names. A configured agent keeps its frontmatter and
# PROJECT block (only `name:` changes); on an unconfigured kit it is simply replaced by the new one.
function Invoke-LegacyMigration {
    $profilePath = Join-Path $Target '.claude/expert/profile.md'
    $configured = -not ((Test-Path -LiteralPath $profilePath) -and ((Read-Text $profilePath) -match '(?m)^status: UNCONFIGURED'))
    foreach ($old in @($LegacyAgents.Keys)) {
        $new = $LegacyAgents[$old]
        $src = ".claude/agents/$old.md"
        $dst = ".claude/agents/$new.md"
        $srcPath = Join-Path $Target $src
        if (-not (Test-Path -LiteralPath $srcPath)) { continue }
        $text = Read-Text $srcPath
        if ((Get-Count $text $CoreStart) -ne 1) { continue }
        $script:LegacyFound = $true
        if (Test-Path -LiteralPath (Join-Path $Target $dst)) {
            Write-Action 'SKIP' "$src (legacy name; $dst already exists, so it is left for you to remove)"
            $script:Skipped++
            continue
        }
        Backup-File $src
        if ($configured) {
            $renamed = ([regex]"(?m)^name:[ \t]*$([regex]::Escape($old))(?=\r?$)").Replace($text, "name: $new", 1)
            Write-Text (Join-Path $Target $dst) $renamed
            if (-not $DryRun) { Remove-Item -LiteralPath $srcPath }
            $script:Migrated += $dst
            Write-Action 'rename' "$src -> $dst (frontmatter and PROJECT block kept)"
        } else {
            if (-not $DryRun) { Remove-Item -LiteralPath $srcPath }
            Write-Action 'remove' "$src (renamed to $dst in 2.0; the kit was not configured yet)"
        }
    }
    foreach ($old in @($LegacySkills.Keys)) {
        $src = ".claude/skills/$old"
        $dir = Join-Path $Target $src
        $skillMd = Join-Path $dir 'SKILL.md'
        if (-not ((Test-Path -LiteralPath $skillMd) -and (Read-Text $skillMd).Contains($OwnerMark))) { continue }
        $script:LegacyFound = $true
        foreach ($f in Get-ChildItem -LiteralPath $dir -Recurse -File -Force) {
            Backup-File ("$src/" + ($f.FullName.Substring($dir.Length).TrimStart('\', '/') -replace '\\', '/'))
        }
        if (-not $DryRun) { Remove-Item -LiteralPath $dir -Recurse -Force }
        Write-Action 'remove' "$src/ (renamed to /$($LegacySkills[$old]) in 2.0)"
    }
}

# ---------------------------------------------------------------------------------------------

if (-not (Test-Path -LiteralPath (Join-Path $KitRoot '.claude'))) { throw "Kit folder not found: $KitRoot" }
if (-not (Test-Path -LiteralPath $Target -PathType Container)) { throw "Target folder not found: $Target" }
$Target = (Resolve-Path -LiteralPath $Target).Path.TrimEnd('\', '/')
if ($Target -eq $PSScriptRoot.TrimEnd('\', '/')) { throw 'The target is the kit repository itself; pass the project folder.' }

$KitVersion = (Read-Text (Join-Path $KitRoot '.claude/expert/VERSION')).Trim()
$VersionFile = Join-Path $Target '.claude/expert/VERSION'
$Installed = $null
if (Test-Path -LiteralPath $VersionFile) { $Installed = (Read-Text $VersionFile).Trim() }

if ($Update -and -not $Installed) { throw "The kit is not installed in $Target. Run without -Update first." }
if (-not $Update -and $Installed -and -not $Force) {
    throw "The kit (version $Installed) is already installed in $Target. Use -Update to refresh it (project settings are kept)."
}

$mode = 'install'
if ($Update) { $mode = "update $Installed -> $KitVersion" }
if ($DryRun) { $mode += ' (dry run: nothing is written)' }
Write-Host "Expert kit $KitVersion -> $Target  [$mode]"

$files = Get-ChildItem -LiteralPath $KitRoot -Recurse -File -Force |
    Where-Object { $_.FullName -notmatch '[\\/]__pycache__[\\/]' -and $_.Extension -ne '.pyc' }

# Windows PowerShell 5.1 cannot write paths of 260 characters or more.
if ($PSVersionTable.PSVersion.Major -lt 6) {
    $longest = ($files | ForEach-Object { (Get-RelPath $_.FullName).Length } | Measure-Object -Maximum).Maximum
    if ($Target.Length + 1 + $longest -ge 259) {
        throw "Target path too long for Windows PowerShell 5.1 ($($Target.Length + 1 + $longest) characters; limit 259). Use a shorter project path or PowerShell 7 (pwsh)."
    }
}

Invoke-LegacyMigration

foreach ($f in $files) {
    $rel = Get-RelPath $f.FullName
    if ($rel -eq 'CLAUDE.md') { continue }
    if ($ProjectOwned -contains $rel) { Install-ProjectFile $rel; continue }
    if ($rel -like '.claude/agents/*') { Install-Agent $rel; continue }
    if ($rel -like '.claude/skills/*') { Install-SkillFile $rel $rel $false; continue }
    Install-KitFile $rel
}

# Pack skills the project has enabled (copied into .claude/skills) are refreshed too.
$packSkills = Get-ChildItem -LiteralPath (Join-Path $KitRoot '.claude/expert/packs') -Recurse -File -Force |
    Where-Object { $_.FullName -match '[\\/]skills[\\/]' -and $_.FullName -notmatch '[\\/]__pycache__[\\/]' -and $_.Extension -ne '.pyc' }
foreach ($f in $packSkills) {
    $rel = Get-RelPath $f.FullName
    $tail = $rel.Substring($rel.IndexOf('/skills/') + 8)
    Install-SkillFile $rel ".claude/skills/$tail" $true
}

Install-ClaudeMd

Write-Host ''
if ($script:Backups -gt 0) { Write-Host "Backups of changed files: .claude/expert/.backup/$Stamp/" }
if ($script:Skipped -gt 0) { Write-Host "$($script:Skipped) item(s) skipped because of name conflicts (see SKIP above)." }
if ($script:LegacyFound) {
    Write-Host 'Kit 2.0 renamed the agents (proje-yoneticisi -> project-manager, gelistirici -> developer,'
    Write-Host 'testci -> tester) and the skills (/durum -> /standup, /dur -> /pause, /devam -> /resume-work,'
    Write-Host '/triyaj -> /triage, /mcp-kur -> /mcp-setup). Your profile, decisions and docs were not changed:'
    Write-Host 'ask the PM to "update the references to the renamed agents and skills", and update the'
    Write-Host '"agent" entry of .claude/settings.json if you set one.'
}
if ($DryRun) { Write-Host 'Dry run finished. Nothing was written.'; return }
if ($Update) {
    Write-Host 'Update finished. Project settings (profile, decisions, PROJECT blocks, docs) were kept.'
} else {
    Write-Host 'Installed. Next steps:'
    Write-Host '  1. cd into the project and start the PM:   claude --agent project-manager'
    Write-Host '     (or start claude normally and type /kickoff)'
    Write-Host '  2. Tell the PM what you want to build; it adapts the agents and creates docs/PLAN.md.'
    Write-Host '  3. Commit .claude/ and CLAUDE.md so the team setup travels with the repo.'
}
