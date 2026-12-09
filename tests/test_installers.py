"""End-to-end tests of install.sh and install.ps1 against throw-away project folders.

Every scenario runs once per installer found on the machine: bash (install.sh), Windows PowerShell
and PowerShell 7 (install.ps1). Set EXPERT_INSTALLERS=bash,powershell,pwsh to choose explicitly.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"

CORE = re.compile(r"<!-- EXPERT:CORE START.*?<!-- EXPERT:CORE END -->", re.S)
PROJECT = re.compile(r"<!-- EXPERT:PROJECT START.*?<!-- EXPERT:PROJECT END -->", re.S)
FRONTMATTER = re.compile(r"\A---\r?\n.*?\r?\n---\r?\n", re.S)


def find_installers():
    wanted = os.environ.get("EXPERT_INSTALLERS")
    found = {}
    bash = shutil.which("bash")
    # On Windows, System32\bash.exe is WSL and cannot see Windows paths the same way; use Git Bash.
    if bash and not (os.name == "nt" and "system32" in bash.lower()):
        found["bash"] = bash
    for name in ("powershell", "pwsh"):
        exe = shutil.which(name)
        if exe:
            found[name] = exe
    if wanted:
        names = [n.strip() for n in wanted.split(",") if n.strip()]
        missing = [n for n in names if n not in found]
        if missing:
            raise RuntimeError(f"EXPERT_INSTALLERS asks for {missing}, which are not on PATH")
        return {n: found[n] for n in names}
    return found


INSTALLERS = find_installers()


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def lf(text: str) -> str:
    return text.replace("\r\n", "\n")


def kit_rel_files():
    return sorted(
        p.relative_to(KIT).as_posix()
        for p in KIT.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    )


def snapshot(folder: Path) -> dict:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


class InstallerScenarios:
    """Mixed into one TestCase per installer (see the bottom of the file)."""

    installer = ""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.target = Path(os.path.realpath(self._tmp.name)) / "project"
        self.target.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    # -- helpers ---------------------------------------------------------------------------------

    def run_installer(self, *flags, expect_ok=True):
        exe = INSTALLERS[self.installer]
        target = str(self.target)
        if self.installer == "bash":
            names = {"update": "--update", "force": "--force", "dry": "--dry-run"}
            cmd = [exe, (ROOT / "install.sh").as_posix(), "--target", target.replace("\\", "/")]
        else:
            names = {"update": "-Update", "force": "-Force", "dry": "-DryRun"}
            cmd = [exe, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                   "-File", str(ROOT / "install.ps1"), "-Target", target]
        cmd += [names[f] for f in flags]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        output = proc.stdout + proc.stderr
        if expect_ok:
            self.assertEqual(proc.returncode, 0, output)
        else:
            self.assertNotEqual(proc.returncode, 0, output)
        return output

    def t(self, rel: str) -> Path:
        return self.target / rel

    def kit_core(self, rel: str) -> str:
        return CORE.search(read(KIT / rel)).group(0)

    def write(self, rel: str, text: str, crlf=False):
        path = self.t(rel)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))

    def make_legacy_install(self, configured: bool):
        """A project as kit 1.1.0 left it: Turkish agent and skill names."""
        self.write(".claude/expert/VERSION", "1.1.0\n")
        status = "CONFIGURED" if configured else "UNCONFIGURED"
        self.write(".claude/expert/profile.md", f"---\nstatus: {status}\n---\n\n# Project profile\n")
        self.write(".claude/agents/gelistirici.md",
                   "---\nname: gelistirici\ndescription: >\n  Developer of the shop app.\nmodel: sonnet\n---\n\n"
                   "<!-- EXPERT:CORE START - kit-owned. -->\nold core\n<!-- EXPERT:CORE END -->\n\n"
                   "<!-- EXPERT:PROJECT START - project-owned. -->\n## Project specifics\n\n- Stack: Flask\n"
                   "<!-- EXPERT:PROJECT END -->\n")
        self.write(".claude/skills/dur/SKILL.md", "---\nname: dur\nmetadata:\n  kit: expertmcp\n---\n\n# Stop\n")
        self.write(".claude/skills/devam/SKILL.md", "---\nname: devam\n---\n\n# The user's own skill\n")

    # -- scenarios -------------------------------------------------------------------------------

    def test_fresh_install(self):
        out = self.run_installer()
        for rel in kit_rel_files():
            if rel == "CLAUDE.md":
                continue
            self.assertEqual(self.t(rel).read_bytes(), (KIT / rel).read_bytes(), rel)
        self.assertEqual(read(self.t("CLAUDE.md")), read(KIT / "CLAUDE.md"))
        # Pack skills are copied by the PM at kickoff, not by the installer.
        self.assertFalse(self.t(".claude/skills/locator-maintainer").exists())
        self.assertFalse(self.t(".claude/expert/.backup").exists())
        self.assertIn("claude --agent project-manager", out)

    def test_dry_run_writes_nothing(self):
        out = self.run_installer("dry")
        self.assertEqual(snapshot(self.target), {})
        self.assertIn("create", out)
        self.assertIn("Nothing was written", out)

    def test_second_install_needs_update(self):
        self.run_installer()
        out = self.run_installer(expect_ok=False)
        self.assertIn("already installed", out)
        self.run_installer("update")

    def test_update_without_install_fails(self):
        out = self.run_installer("update", expect_ok=False)
        self.assertIn("not installed", out)

    def test_update_refreshes_core_and_keeps_project_content(self):
        self.run_installer()
        rel = ".claude/agents/developer.md"
        text = read(self.t(rel))
        text = text.replace("Senior developer of this repository", "Backend developer of the shop app")
        text = PROJECT.sub("<!-- EXPERT:PROJECT START -->\n- Stack: Flask\n<!-- EXPERT:PROJECT END -->", text)
        text = CORE.sub("<!-- EXPERT:CORE START -->\nold core\n<!-- EXPERT:CORE END -->", text)
        self.write(rel, text, crlf=True)
        self.write(".claude/expert/profile.md", "---\nstatus: CONFIGURED\n---\nmy profile\n")
        self.write(".claude/expert/EXPERT.md", "stale copy\n")

        out = self.run_installer("update")
        raw = read(self.t(rel))
        self.assertNotIn("\n", raw.replace("\r\n", ""), "line endings must stay CRLF")
        self.assertEqual(lf(CORE.search(raw).group(0)), self.kit_core(rel))
        self.assertIn("Backend developer of the shop app", raw)
        self.assertIn("- Stack: Flask", raw)
        self.assertEqual(read(self.t(".claude/expert/profile.md")), "---\nstatus: CONFIGURED\n---\nmy profile\n")
        self.assertEqual(read(self.t(".claude/expert/EXPERT.md")), read(KIT / ".claude/expert/EXPERT.md"))
        backups = list(self.t(".claude/expert/.backup").rglob("developer.md"))
        self.assertEqual(len(backups), 1, out)
        self.assertIn("old core", read(backups[0]))

        # A second update has nothing left to do.
        before = snapshot(self.target)
        self.run_installer("update")
        self.assertEqual(snapshot(self.target), before)

    def test_existing_claude_md_gets_the_import_block_once(self):
        self.write("CLAUDE.md", "# My project\n\nOur own rules.\n", crlf=True)
        self.run_installer()
        text = read(self.t("CLAUDE.md"))
        self.assertTrue(text.startswith("# My project\r\n\r\nOur own rules.\r\n"))
        self.assertEqual(text.count("EXPERT-KIT:IMPORT START"), 1)
        self.assertIn("@.claude/expert/EXPERT.md\r\n", text)
        self.run_installer("update")
        self.assertEqual(read(self.t("CLAUDE.md")), text)

    def test_conflicting_agent_and_skill_are_skipped_then_forced(self):
        self.write(".claude/agents/developer.md", "---\nname: developer\n---\nmy own agent\n")
        self.write(".claude/skills/triage/SKILL.md", "---\nname: triage\n---\nmy own skill\n")
        out = self.run_installer()
        self.assertEqual(len(re.findall(r"^\s+SKIP\s", out, re.M)), 2, out)
        self.assertIn("my own agent", read(self.t(".claude/agents/developer.md")))
        self.assertIn("my own skill", read(self.t(".claude/skills/triage/SKILL.md")))

        self.run_installer("force")
        self.assertEqual(read(self.t(".claude/agents/developer.md")), read(KIT / ".claude/agents/developer.md"))
        self.assertEqual(read(self.t(".claude/skills/triage/SKILL.md")),
                         read(KIT / ".claude/skills/triage/SKILL.md"))
        backup = self.t(".claude/expert/.backup")
        self.assertEqual(len(list(backup.rglob("developer.md"))), 1)
        self.assertEqual(len(list(backup.rglob("SKILL.md"))), 1)

    def test_enabled_pack_skill_is_refreshed(self):
        self.run_installer()
        src = KIT / ".claude/expert/packs/ui-automation/skills/locator-maintainer"
        dst = self.t(".claude/skills/locator-maintainer")
        shutil.copytree(src, dst)
        (dst / "SKILL.md").write_bytes(read(src / "SKILL.md").replace("Locator maintainer", "Stale").encode())
        self.run_installer("update")
        self.assertEqual((dst / "SKILL.md").read_bytes(), (src / "SKILL.md").read_bytes())

    def test_legacy_names_are_migrated_on_a_configured_kit(self):
        self.make_legacy_install(configured=True)
        out = self.run_installer("update")
        self.assertFalse(self.t(".claude/agents/gelistirici.md").exists())
        new = read(self.t(".claude/agents/developer.md"))
        self.assertTrue(new.startswith("---\nname: developer\n"))
        self.assertIn("Developer of the shop app.", FRONTMATTER.search(new).group(0))
        self.assertIn("- Stack: Flask", PROJECT.search(new).group(0))
        self.assertEqual(CORE.search(new).group(0), self.kit_core(".claude/agents/developer.md"))
        # Kit-owned legacy skills go; a user's own skill with a legacy name stays.
        self.assertFalse(self.t(".claude/skills/dur").exists())
        self.assertTrue(self.t(".claude/skills/devam/SKILL.md").exists())
        self.assertTrue(self.t(".claude/skills/pause/SKILL.md").exists())
        backup = self.t(".claude/expert/.backup")
        self.assertTrue(list(backup.rglob("gelistirici.md")))
        self.assertTrue(list(backup.rglob("dur/SKILL.md")))
        self.assertIn("Kit 2.0 renamed", out)

    def test_legacy_agents_are_replaced_on_an_unconfigured_kit(self):
        self.make_legacy_install(configured=False)
        self.run_installer("update")
        self.assertFalse(self.t(".claude/agents/gelistirici.md").exists())
        self.assertEqual(read(self.t(".claude/agents/developer.md")), read(KIT / ".claude/agents/developer.md"))

    def test_legacy_dry_run(self):
        self.make_legacy_install(configured=True)
        before = snapshot(self.target)
        out = self.run_installer("update", "dry")
        self.assertEqual(snapshot(self.target), before)
        self.assertIn("rename", out)
        self.assertIn("merge", out)


def _make_case(name):
    reason = f"{name} is not on PATH"
    cls = type(f"{name.capitalize()}InstallerTest", (InstallerScenarios, unittest.TestCase), {"installer": name})
    return unittest.skipUnless(name in INSTALLERS, reason)(cls)


BashInstallerTest = _make_case("bash")
PowershellInstallerTest = _make_case("powershell")
PwshInstallerTest = _make_case("pwsh")


if __name__ == "__main__":
    print("installers:", ", ".join(INSTALLERS) or "none", file=sys.stderr)
    unittest.main()
