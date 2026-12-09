"""Tests for the locator-maintainer helper script (suggest_selectors.py)."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parent.parent / "kit" / ".claude" / "expert" / "packs" / "ui-automation"
          / "skills" / "locator-maintainer" / "suggest_selectors.py")

sys.dont_write_bytecode = True  # keep __pycache__ out of the kit folder
_spec = importlib.util.spec_from_file_location("suggest_selectors", SCRIPT)
ss = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ss)

PAGE = """<html><body>
<div class="btn">a</div><div class="btn">b</div><div class="btn">c</div>
<button id=":r1:" class="btn primary" aria-label="Don't save">Save <i>all</i></button>
<button role="tab">Systems</button>
<span>Systems</span>
<input placeholder='Say "hi"'>
</body></html>"""


def by_selector(ranked):
    return {sel: count for _, _, sel, count in ranked}


class QuotingTests(unittest.TestCase):
    def test_xpath_literal(self):
        self.assertEqual(ss.xpath_literal("plain"), "'plain'")
        self.assertEqual(ss.xpath_literal("Don't"), '"Don\'t"')
        self.assertEqual(ss.xpath_literal("a'b\"c"), "concat('a', \"'\", 'b\"c')")

    def test_css_string(self):
        self.assertEqual(ss.css_string("Don't"), "'Don\\'t'")
        self.assertEqual(ss.css_string("a\\b"), "'a\\\\b'")


class SuggestTests(unittest.TestCase):
    def test_counts_are_over_the_whole_page(self):
        ranked = by_selector(ss.suggest(PAGE, "a"))
        # The query matches only one div by text, but div.btn matches three elements of the page.
        self.assertEqual(ranked["div.btn"], 3)

    def test_unusual_id_and_quotes(self):
        ranked = by_selector(ss.suggest(PAGE, "save"))
        self.assertEqual(ranked["[id=':r1:']"], 1)
        self.assertEqual(ranked["//button[@aria-label=\"Don't save\"]"], 1)
        self.assertEqual(ranked["button[aria-label='Don\\'t save']"], 1)

    def test_text_uses_the_full_descendant_text(self):
        ranked = by_selector(ss.suggest(PAGE, "save"))
        self.assertIn("//button[normalize-space(.)='Save all']", ranked)
        self.assertNotIn("//button[normalize-space(.)='Save']", ranked)

    def test_tag_scoped_text_and_role(self):
        ranked = by_selector(ss.suggest(PAGE, "Systems"))
        self.assertEqual(ranked["//button[@role='tab' and normalize-space(.)='Systems']"], 1)
        self.assertEqual(ranked["//span[normalize-space(.)='Systems']"], 1)

    def test_ranking_puts_stable_strategies_first(self):
        ranked = ss.suggest(PAGE, "save")
        self.assertEqual(ranked[0][2], "[id=':r1:']")
        self.assertEqual([r[0] for r in ranked], sorted((r[0] for r in ranked), reverse=True))

    def test_no_match(self):
        self.assertIsNone(ss.suggest(PAGE, "nothing-like-this"))


class MainTests(unittest.TestCase):
    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ss.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.html"
            page.write_text(PAGE, encoding="utf-8")
            code, out, _ = self.run_main(str(page), "--text", "Systems")
            self.assertEqual(code, 0)
            self.assertIn("UNIQUE", out)
            self.assertEqual(self.run_main(str(page), "--query", "nothing-like-this")[0], 1)
            self.assertEqual(self.run_main(str(Path(tmp) / "missing.html"), "--text", "x")[0], 2)


if __name__ == "__main__":
    unittest.main()
