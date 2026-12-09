#!/usr/bin/env bash
# Installs or updates the expert kit (agents, skills, templates, packs) in a project folder.
# Same behaviour as install.ps1; see README.md.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: install.sh [--target DIR] [--update] [--force] [--dry-run]
  --target DIR  project folder (default: the current folder)
  --update      refresh kit-owned files and the agents' CORE blocks; keep the project's settings
  --force       replace conflicting agents/skills that are not from the kit (backed up first);
                never touches profile.md / decisions.md
  --dry-run     print what would happen, change nothing
EOF
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KIT_ROOT="$SCRIPT_DIR/kit"
TARGET="$(pwd)"
UPDATE=0
FORCE=0
DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:?--target needs a folder}"; shift 2 ;;
    --update) UPDATE=1; shift ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

CORE_START='<!-- EXPERT:CORE START'
CORE_END='<!-- EXPERT:CORE END -->'
IMPORT_START='<!-- EXPERT-KIT:IMPORT START'
IMPORT_END='<!-- EXPERT-KIT:IMPORT END -->'
OWNER_MARK='kit: expertmcp'
# Kit 1.x used Turkish agent and skill names; 2.0 renamed them (old:new).
LEGACY_AGENTS='proje-yoneticisi:project-manager gelistirici:developer testci:tester'
LEGACY_SKILLS='durum:standup dur:pause devam:resume-work triyaj:triage mcp-kur:mcp-setup'
STAMP="$(date +%Y%m%d-%H%M%S)"
SKIPPED=0
BACKUPS=0
MIGRATED=' '
LEGACY_FOUND=0

die() { echo "$*" >&2; exit 2; }
act() { printf '  %-8s %s\n' "$1" "$2"; }

[ -d "$KIT_ROOT/.claude" ] || die "Kit folder not found: $KIT_ROOT"
[ -d "$TARGET" ] || die "Target folder not found: $TARGET"
TARGET="$(cd "$TARGET" && pwd)"
[ "$TARGET" != "$SCRIPT_DIR" ] || die "The target is the kit repository itself; pass the project folder."

KIT_VERSION="$(tr -d '[:space:]' < "$KIT_ROOT/.claude/expert/VERSION")"
INSTALLED=""
if [ -f "$TARGET/.claude/expert/VERSION" ]; then
  INSTALLED="$(tr -d '[:space:]' < "$TARGET/.claude/expert/VERSION")"
fi
if [ "$UPDATE" = 1 ] && [ -z "$INSTALLED" ]; then
  die "The kit is not installed in $TARGET. Run without --update first."
fi
if [ "$UPDATE" = 0 ] && [ -n "$INSTALLED" ] && [ "$FORCE" = 0 ]; then
  die "The kit (version $INSTALLED) is already installed in $TARGET. Use --update to refresh it (project settings are kept)."
fi

backup() {
  local rel="$1"
  [ "$DRY" = 1 ] && return 0
  [ -f "$TARGET/$rel" ] || return 0
  mkdir -p "$(dirname "$TARGET/.claude/expert/.backup/$STAMP/$rel")"
  cp "$TARGET/$rel" "$TARGET/.claude/expert/.backup/$STAMP/$rel"
  BACKUPS=$((BACKUPS + 1))
}

copy_kit() { # copy_kit SRC_REL DST_REL
  [ "$DRY" = 1 ] && return 0
  mkdir -p "$(dirname "$TARGET/$2")"
  cp "$KIT_ROOT/$1" "$TARGET/$2"
}

same_file() { [ -f "$2" ] && cmp -s "$1" "$2"; }

count_lines_with() { grep -cF -- "$2" "$1" || true; }

# Prints the lines of FILE from the line starting with START to the line starting with END (no CR).
block_of() {
  awk -v s="$2" -v e="$3" 'index($0, s) == 1 { f = 1 } f { print } f && index($0, e) == 1 { exit }' "$1" | tr -d '\r'
}

# grep and gawk of Git for Windows drop CR characters in text mode, so CRs are found with tr, and
# every awk that writes a file runs with BINMODE=3 (gawk on Windows: binary I/O; other awks ignore it).
has_crlf() { [ -n "$(tr -cd '\r' < "$1" | head -c 1)" ]; }

# Replaces the block START..END of FILE with the lines of BLOCKFILE, keeping the file's line endings.
splice_block() { # splice_block FILE START END BLOCKFILE
  local tmp crlf=0
  tmp="$(mktemp)"
  has_crlf "$1" && crlf=1
  awk -v BINMODE=3 -v blk="$4" -v s="$2" -v e="$3" -v crlf="$crlf" '
    index($0, s) == 1 { while ((getline l < blk) > 0) { if (crlf) printf "%s\r\n", l; else print l }
                        close(blk); skip = 1; next }
    skip && index($0, e) == 1 { skip = 0; next }
    !skip { print }' "$1" > "$tmp"
  mv "$tmp" "$1"
}

install_kit_file() {
  local rel="$1"
  same_file "$KIT_ROOT/$rel" "$TARGET/$rel" && return 0
  if [ -f "$TARGET/$rel" ]; then
    backup "$rel"; copy_kit "$rel" "$rel"; act update "$rel"
  else
    copy_kit "$rel" "$rel"; act create "$rel"
  fi
}

install_project_file() {
  local rel="$1"
  if [ -f "$TARGET/$rel" ]; then act keep "$rel"; return 0; fi
  copy_kit "$rel" "$rel"; act create "$rel"
}

install_agent() {
  local rel="$1" src="$KIT_ROOT/$1" dst="$TARGET/$1" core
  case "$MIGRATED" in *" $rel "*)
    # Dry run: the renamed legacy agent is not on disk, but a real run would merge its CORE.
    if [ "$DRY" = 1 ]; then act merge "$rel (CORE refreshed; frontmatter and PROJECT block kept)"; return 0; fi ;;
  esac
  if [ ! -f "$dst" ]; then copy_kit "$rel" "$rel"; act create "$rel"; return 0; fi
  if [ "$(count_lines_with "$dst" "$CORE_START")" = 1 ] && [ "$(count_lines_with "$dst" "$CORE_END")" = 1 ]; then
    if [ "$(block_of "$src" "$CORE_START" "$CORE_END")" = "$(block_of "$dst" "$CORE_START" "$CORE_END")" ]; then
      return 0
    fi
    backup "$rel"
    if [ "$DRY" = 0 ]; then
      core="$(mktemp)"
      block_of "$src" "$CORE_START" "$CORE_END" > "$core"
      splice_block "$dst" "$CORE_START" "$CORE_END" "$core"
      rm -f "$core"
    fi
    act merge "$rel (CORE refreshed; frontmatter and PROJECT block kept)"
    return 0
  fi
  if [ "$FORCE" = 1 ]; then
    backup "$rel"; copy_kit "$rel" "$rel"; act replace "$rel (had no kit markers; backed up)"; return 0
  fi
  act SKIP "$rel (exists without kit markers; --force replaces it after a backup)"
  SKIPPED=$((SKIPPED + 1))
}

install_skill_file() { # install_skill_file SRC_REL DST_REL ONLY_IF_ENABLED(0|1)
  local src_rel="$1" dst_rel="$2" only="$3" skill_md exists=0 ours=0
  skill_md="$TARGET/$(echo "$dst_rel" | cut -d/ -f1-3)/SKILL.md"
  if [ -f "$skill_md" ]; then
    exists=1
    grep -qF -- "$OWNER_MARK" "$skill_md" && ours=1
  fi
  if [ "$only" = 1 ] && [ "$ours" = 0 ]; then return 0; fi
  same_file "$KIT_ROOT/$src_rel" "$TARGET/$dst_rel" && return 0
  if [ "$exists" = 1 ] && [ "$ours" = 0 ]; then
    if [ "$FORCE" = 0 ]; then
      act SKIP "$dst_rel (a skill with this name exists and is not from the kit; --force replaces it)"
      SKIPPED=$((SKIPPED + 1))
      return 0
    fi
    backup "$dst_rel"; copy_kit "$src_rel" "$dst_rel"; act replace "$dst_rel (backed up)"; return 0
  fi
  if [ -f "$TARGET/$dst_rel" ]; then
    backup "$dst_rel"; copy_kit "$src_rel" "$dst_rel"; act update "$dst_rel"
  else
    copy_kit "$src_rel" "$dst_rel"; act create "$dst_rel"
  fi
}

install_claude_md() {
  local dst="$TARGET/CLAUDE.md" blk
  if [ ! -f "$dst" ]; then copy_kit CLAUDE.md CLAUDE.md; act create CLAUDE.md; return 0; fi
  blk="$(mktemp)"
  block_of "$KIT_ROOT/CLAUDE.md" "$IMPORT_START" "$IMPORT_END" > "$blk"
  if [ "$(count_lines_with "$dst" "$IMPORT_START")" = 0 ]; then
    backup CLAUDE.md
    if [ "$DRY" = 0 ]; then
      if has_crlf "$dst"; then
        { printf '\r\n'; awk -v BINMODE=3 '{ printf "%s\r\n", $0 }' "$blk"; } >> "$dst"
      else
        { printf '\n'; cat "$blk"; } >> "$dst"
      fi
    fi
    act append "CLAUDE.md (kit import block added at the end)"
  elif [ "$(block_of "$dst" "$IMPORT_START" "$IMPORT_END")" != "$(cat "$blk")" ]; then
    backup CLAUDE.md
    [ "$DRY" = 0 ] && splice_block "$dst" "$IMPORT_START" "$IMPORT_END" "$blk"
    act update "CLAUDE.md (kit import block refreshed)"
  fi
  rm -f "$blk"
}

# Moves 1.x agents and skills to their 2.0 names. A configured agent keeps its frontmatter and
# PROJECT block (only `name:` changes); on an unconfigured kit it is simply replaced by the new one.
migrate_legacy() {
  local pair old new src dst f configured=1
  grep -q '^status: UNCONFIGURED' "$TARGET/.claude/expert/profile.md" 2>/dev/null && configured=0
  for pair in $LEGACY_AGENTS; do
    old="${pair%%:*}"; new="${pair#*:}"
    src=".claude/agents/$old.md"; dst=".claude/agents/$new.md"
    [ -f "$TARGET/$src" ] || continue
    [ "$(count_lines_with "$TARGET/$src" "$CORE_START")" = 1 ] || continue
    LEGACY_FOUND=1
    if [ -f "$TARGET/$dst" ]; then
      act SKIP "$src (legacy name; $dst already exists, so it is left for you to remove)"
      SKIPPED=$((SKIPPED + 1))
      continue
    fi
    backup "$src"
    if [ "$configured" = 1 ]; then
      if [ "$DRY" = 0 ]; then
        awk -v BINMODE=3 -v o="$old" -v n="$new" '!d && $0 ~ ("^name:[ \t]*" o "\r?$") { sub(o, n); d = 1 } { print }' \
          "$TARGET/$src" > "$TARGET/$dst"
        rm -f "$TARGET/$src"
      fi
      MIGRATED="$MIGRATED$dst "
      act rename "$src -> $dst (frontmatter and PROJECT block kept)"
    else
      if [ "$DRY" = 0 ]; then rm -f "$TARGET/$src"; fi
      act remove "$src (renamed to $dst in 2.0; the kit was not configured yet)"
    fi
  done
  for pair in $LEGACY_SKILLS; do
    old="${pair%%:*}"; new="${pair#*:}"
    src=".claude/skills/$old"
    [ -f "$TARGET/$src/SKILL.md" ] || continue
    grep -qF -- "$OWNER_MARK" "$TARGET/$src/SKILL.md" || continue
    LEGACY_FOUND=1
    while IFS= read -r -d '' f; do backup "${f#"$TARGET"/}"; done < <(find "$TARGET/$src" -type f -print0)
    if [ "$DRY" = 0 ]; then rm -rf "${TARGET:?}/$src"; fi
    act remove "$src/ (renamed to /$new in 2.0)"
  done
}

# ---------------------------------------------------------------------------------------------

MODE="install"
[ "$UPDATE" = 1 ] && MODE="update $INSTALLED -> $KIT_VERSION"
[ "$DRY" = 1 ] && MODE="$MODE (dry run: nothing is written)"
echo "Expert kit $KIT_VERSION -> $TARGET  [$MODE]"

migrate_legacy

while IFS= read -r -d '' f; do
  rel="${f#"$KIT_ROOT"/}"
  case "$rel" in
    */__pycache__/*|*.pyc|CLAUDE.md) ;;
    .claude/expert/profile.md|.claude/expert/decisions.md) install_project_file "$rel" ;;
    .claude/agents/*) install_agent "$rel" ;;
    .claude/skills/*) install_skill_file "$rel" "$rel" 0 ;;
    *) install_kit_file "$rel" ;;
  esac
done < <(find "$KIT_ROOT" -type f -print0)

# Pack skills the project has enabled (copied into .claude/skills) are refreshed too.
while IFS= read -r -d '' f; do
  rel="${f#"$KIT_ROOT"/}"
  case "$rel" in */__pycache__/*|*.pyc) continue ;; esac
  install_skill_file "$rel" ".claude/skills/${rel#*/skills/}" 1
done < <(find "$KIT_ROOT/.claude/expert/packs" -type f -path '*/skills/*' -print0)

install_claude_md

echo
[ "$BACKUPS" -gt 0 ] && echo "Backups of changed files: .claude/expert/.backup/$STAMP/"
[ "$SKIPPED" -gt 0 ] && echo "$SKIPPED item(s) skipped because of name conflicts (see SKIP above)."
if [ "$LEGACY_FOUND" = 1 ]; then
  echo "Kit 2.0 renamed the agents (proje-yoneticisi -> project-manager, gelistirici -> developer,"
  echo "testci -> tester) and the skills (/durum -> /standup, /dur -> /pause, /devam -> /resume-work,"
  echo "/triyaj -> /triage, /mcp-kur -> /mcp-setup). Your profile, decisions and docs were not changed:"
  echo "ask the PM to \"update the references to the renamed agents and skills\", and update the"
  echo "\"agent\" entry of .claude/settings.json if you set one."
fi
if [ "$DRY" = 1 ]; then echo "Dry run finished. Nothing was written."; exit 0; fi
if [ "$UPDATE" = 1 ]; then
  echo "Update finished. Project settings (profile, decisions, PROJECT blocks, docs) were kept."
else
  echo "Installed. Next steps:"
  echo "  1. cd into the project and start the PM:   claude --agent project-manager"
  echo "     (or start claude normally and type /kickoff)"
  echo "  2. Tell the PM what you want to build; it adapts the agents and creates docs/PLAN.md."
  echo "  3. Commit .claude/ and CLAUDE.md so the team setup travels with the repo."
fi
