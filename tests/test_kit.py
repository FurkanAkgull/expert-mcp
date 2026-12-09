"""Structure checks for the kit: agents, skills, catalog, versions and the English-only rule.

Run from the repository root:  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
CLAUDE = KIT / ".claude"
EXPERT = CLAUDE / "expert"

CORE_START = "<!-- EXPERT:CORE START"
CORE_END = "<!-- EXPERT:CORE END -->"
PROJECT_START = "<!-- EXPERT:PROJECT START"
PROJECT_END = "<!-- EXPERT:PROJECT END -->"
OWNER_MARK = "kit: expertmcp"

# Values documented for subagent frontmatter (https://code.claude.com/docs/en/sub-agents).
MODELS = {"sonnet", "opus", "haiku", "fable", "inherit"}
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}

# A project skill with the name of a built-in command replaces that command, so kit skills must
# not use these names.
BUILT_IN_COMMANDS = {
    "add-dir", "agents", "bug", "clear", "compact", "config", "context", "cost", "doctor", "exit",
    "export", "help", "hooks", "ide", "init", "login", "logout", "mcp", "memory", "model",
    "permissions", "plan", "plugin", "release-notes", "resume", "review", "rewind", "status",
    "statusline", "tasks", "todos", "upgrade", "usage", "vim",
}
# Slash words in the kit text that are not kit skills: built-in commands and path examples.
NON_SKILL_SLASH_WORDS = {"assets", "chrome", "mcp", "route"}

LEGACY_NAMES = re.compile(
    r"proje-yoneticisi|gelistirici|testci|inceleyici|/durum\b|/dur\b|/devam\b|/triyaj\b|/mcp-kur\b"
)
TURKISH_LETTERS = re.compile("[çğıöşüÇĞİÖŞÜ]")


def kit_files():
    return sorted(p for p in KIT.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")


def frontmatter(path: Path) -> dict:
    """Minimal YAML frontmatter reader: top-level `key: value` pairs and `>` folded blocks."""
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path}: must start with '---' (no BOM)"
    end = text.index("\n---\n", 4)
    fields, key = {}, None
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2).strip()
            fields[key] = "" if value == ">" else value.strip('"')
        elif key and line.startswith(" "):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def skill_files():
    return sorted(CLAUDE.glob("skills/*/SKILL.md")) + sorted(EXPERT.glob("packs/*/skills/*/SKILL.md"))


class AgentTests(unittest.TestCase):
    def test_agents_are_well_formed(self):
        agents = sorted(CLAUDE.glob("agents/*.md"))
        self.assertEqual([a.stem for a in agents], ["developer", "project-manager", "tester"])
        for path in agents + [EXPERT / "templates" / "agent.template.md"]:
            with self.subTest(agent=path.name):
                text = path.read_text(encoding="utf-8")
                fm = frontmatter(path)
                if path.parent.name == "agents":
                    self.assertEqual(fm.get("name"), path.stem)
                    self.assertTrue(fm.get("description"))
                    self.assertIn(fm.get("model"), MODELS)
                    self.assertIn(fm.get("effort"), EFFORTS)
                    self.assertIn(fm.get("color"), COLORS)
                for marker in (CORE_START, CORE_END, PROJECT_START, PROJECT_END):
                    self.assertEqual(text.count(marker), 1, marker)
                positions = [text.index(m) for m in (CORE_START, CORE_END, PROJECT_START, PROJECT_END)]
                self.assertEqual(positions, sorted(positions), "markers out of order")


class SkillTests(unittest.TestCase):
    def test_skills_are_well_formed(self):
        for path in skill_files():
            with self.subTest(skill=str(path.relative_to(KIT))):
                fm = frontmatter(path)
                self.assertEqual(fm.get("name"), path.parent.name)
                self.assertTrue(fm.get("description"))
                self.assertIn(OWNER_MARK, path.read_text(encoding="utf-8"))
                self.assertNotIn(path.parent.name, BUILT_IN_COMMANDS)

    def test_slash_commands_in_kit_text_exist(self):
        skills = {p.parent.name for p in skill_files()}
        for path in kit_files():
            if path.suffix != ".md":
                continue
            for word in re.findall(r"`/([a-z][a-z-]*)", path.read_text(encoding="utf-8")):
                with self.subTest(file=str(path.relative_to(KIT)), command=word):
                    self.assertIn(word, skills | NON_SKILL_SLASH_WORDS)

    def test_pack_skills_listed_in_packs_readme(self):
        readme = (EXPERT / "packs" / "README.md").read_text(encoding="utf-8")
        for path in EXPERT.glob("packs/*/skills/*/SKILL.md"):
            self.assertIn(f"`{path.parent.name}`", readme)


class CatalogTests(unittest.TestCase):
    def test_catalog(self):
        catalog = json.loads((EXPERT / "mcp" / "catalog.json").read_text(encoding="utf-8"))
        agents = {p.stem for p in CLAUDE.glob("agents/*.md")}
        for name, server in catalog["project_servers"].items():
            with self.subTest(server=name):
                for key in ("config", "config_windows"):
                    if key in server:
                        self.assertTrue("url" in server[key] or "command" in server[key])
                self.assertLessEqual(set(server.get("used_by", [])), agents)
                for value in server["config"].get("headers", {}).values():
                    self.assertIn("${", value, "secrets only as ${ENV_VAR} placeholders")
        for name, item in catalog["built_in"].items():
            self.assertLessEqual(set(item.get("used_by", [])), agents, name)


class VersionTests(unittest.TestCase):
    def test_versions_agree(self):
        version = (EXPERT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        first = re.search(r"^## \[?(\d+\.\d+\.\d+)\]? - \d{4}-\d{2}-\d{2}$", changelog, re.M)
        self.assertIsNotNone(first, "CHANGELOG needs '## X.Y.Z - YYYY-MM-DD' entries")
        self.assertEqual(first.group(1), version, "latest CHANGELOG entry")
        self.assertIn(f"version-{version}-", (ROOT / "README.md").read_text(encoding="utf-8"), "README badge")


class LanguageTests(unittest.TestCase):
    def test_kit_and_installers_are_ascii(self):
        # ASCII keeps the kit English and lets Windows PowerShell 5.1 read install.ps1 without a BOM.
        for path in kit_files() + [ROOT / "install.ps1", ROOT / "install.sh"]:
            with self.subTest(file=str(path.relative_to(ROOT))):
                data = path.read_bytes()
                bad = [i for i, b in enumerate(data) if b > 127][:1]
                self.assertFalse(bad, f"non-ASCII byte at offset {bad}")

    def test_kit_has_no_legacy_names(self):
        for path in kit_files():
            with self.subTest(file=str(path.relative_to(KIT))):
                self.assertIsNone(LEGACY_NAMES.search(path.read_text(encoding="utf-8")))

    def test_docs_have_no_turkish_text(self):
        docs = [p for p in ROOT.glob("*.md")] + list((ROOT / ".github").rglob("*.md")) + list((ROOT / ".github").rglob("*.yml"))
        for path in docs:
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(TURKISH_LETTERS.search(path.read_text(encoding="utf-8")))

    def test_install_sh_is_executable_in_git(self):
        # Windows checkouts do not track the executable bit; without it `./install.sh` fails on macOS / Linux.
        try:
            out = subprocess.run(["git", "ls-files", "-s", "install.sh"], cwd=ROOT, capture_output=True,
                                 text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a git checkout")
        self.assertTrue(out.startswith("100755"), out)

    def test_kit_files_use_lf(self):
        for path in kit_files():
            with self.subTest(file=str(path.relative_to(KIT))):
                self.assertNotIn(b"\r", path.read_bytes())


if __name__ == "__main__":
    unittest.main()
