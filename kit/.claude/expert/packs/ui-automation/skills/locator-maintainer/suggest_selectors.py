#!/usr/bin/env python3
"""Suggest candidate XPath / CSS selectors for an element in a saved page.

Dependency-free (Python 3.8+ stdlib only) so it runs anywhere without installing
anything. Given an HTML file (e.g. a page source saved on a test failure)
and a text / aria-label / placeholder to look for, it prints ranked candidate
selectors you can drop into the project's locator registry.

For every candidate it counts how many elements of the WHOLE page the selector
matches, so "UNIQUE" means unique on the page. The count is computed on the
parsed HTML, which is close to (but not exactly) the browser DOM: always
verify the chosen selector on the live page before committing it.

Usage:
    python suggest_selectors.py PAGE.html --text "Systems"
    python suggest_selectors.py PAGE.html --query "Save" --limit 8
"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

# Attributes searched for the query (besides the element's own text).
MATCH_ATTRS = ("aria-label", "placeholder", "name", "title", "value", "id")

# Attributes worth building selectors from, after id, in rough order of stability.
STABLE_ATTRS = ("aria-label", "name", "placeholder", "title")

CSS_IDENT = re.compile(r"^-?[_a-zA-Z][_a-zA-Z0-9-]*$")


class Element:
    __slots__ = ("tag", "attrs", "own_text", "_parts", "_full")

    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = {k: (v or "") for k, v in attrs}
        self.own_text = ""
        self._parts = []
        self._full = None

    @property
    def full_text(self) -> str:
        """The element's text like XPath ``normalize-space(.)``: all descendant text, whitespace collapsed."""
        if self._full is None:
            self._full = " ".join("".join(self._parts).split())
        return self._full

    @property
    def classes(self) -> set:
        return set(self.attrs.get("class", "").split())


class Collector(HTMLParser):
    """Collects every element with its attributes, its own text and its full (descendant) text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.elements = []

    def handle_starttag(self, tag, attrs):
        el = Element(tag, attrs)
        self.elements.append(el)
        if tag not in VOID_TAGS:
            self.stack.append(el)

    def handle_startendtag(self, tag, attrs):
        self.elements.append(Element(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not self.stack:
            return
        for el in self.stack:
            el._parts.append(data)
        text = data.strip()
        if text:
            top = self.stack[-1]
            top.own_text = (top.own_text + " " + text).strip()


def xpath_literal(value: str) -> str:
    """Quote a string for XPath 1.0, which has no escape character."""
    if "'" not in value:
        return f"'{value}'"
    if '"' not in value:
        return f'"{value}"'
    parts = value.split("'")
    return "concat(" + ", \"'\", ".join(f"'{p}'" for p in parts) + ")"


def css_string(value: str) -> str:
    """Quote a string for a CSS attribute selector."""
    escaped = value.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\a ")
    return f"'{escaped}'"


def candidates_for(el: Element, query: str):
    """Return (confidence, kind, selector, predicate) tuples for one element.

    The predicate tells whether another element of the page would match the
    selector too, so the caller can count matches over the whole page.
    """
    out = []
    tag = el.tag

    # id -> most stable
    el_id = el.attrs.get("id")
    if el_id:
        css = f"#{el_id}" if CSS_IDENT.match(el_id) else f"[id={css_string(el_id)}]"
        out.append((100, "css", css, lambda e, v=el_id: e.attrs.get("id") == v))
        out.append((95, "xpath", f"//{tag}[@id={xpath_literal(el_id)}]",
                    lambda e, v=el_id: e.tag == tag and e.attrs.get("id") == v))

    # stable attributes
    for attr in STABLE_ATTRS:
        val = el.attrs.get(attr)
        if val:
            pred = lambda e, a=attr, v=val: e.tag == tag and e.attrs.get(a) == v  # noqa: E731
            out.append((90, "css", f"{tag}[{attr}={css_string(val)}]", pred))
            out.append((88, "xpath", f"//{tag}[@{attr}={xpath_literal(val)}]", pred))

    text = el.full_text
    # role (+ text) - common in component-library UIs
    role = el.attrs.get("role")
    if role and text:
        out.append((80, "xpath",
                    f"//{tag}[@role={xpath_literal(role)} and normalize-space(.)={xpath_literal(text)}]",
                    lambda e, r=role, t=text: e.tag == tag and e.attrs.get("role") == r and e.full_text == t))

    # exact / partial normalized text
    if text:
        out.append((75, "xpath", f"//{tag}[normalize-space(.)={xpath_literal(text)}]",
                    lambda e, t=text: e.tag == tag and e.full_text == t))
        if text != query and query in text:
            out.append((60, "xpath", f"//{tag}[contains(normalize-space(.), {xpath_literal(query)})]",
                        lambda e, q=query: e.tag == tag and q in e.full_text))

    # class-based (least stable); only classes that are plain CSS identifiers
    classes = [c for c in el.attrs.get("class", "").split() if CSS_IDENT.match(c)][:3]
    if classes:
        out.append((50, "css", tag + "".join("." + c for c in classes),
                    lambda e, cs=frozenset(classes): e.tag == tag and cs <= e.classes))

    return out


def matches(el: Element, query: str) -> bool:
    ql = query.lower()
    if el.own_text and ql in el.own_text.lower():
        return True
    for attr in MATCH_ATTRS:
        val = el.attrs.get(attr)
        if val and ql in val.lower():
            return True
    return False


def suggest(html: str, query: str):
    """Return ranked (confidence, kind, selector, page_match_count) tuples, or None if nothing matched."""
    collector = Collector()
    collector.feed(html)
    collector.close()
    elements = collector.elements

    hits = [el for el in elements if matches(el, query)]
    if not hits:
        return None

    best = {}
    for el in hits:
        for conf, kind, sel, pred in candidates_for(el, query):
            key = (kind, sel)
            if key not in best or best[key][0] < conf:
                best[key] = (conf, pred)

    ranked = []
    for (kind, sel), (conf, pred) in best.items():
        count = sum(1 for e in elements if pred(e))
        if count:
            ranked.append((conf, kind, sel, count))
    ranked.sort(key=lambda r: (-r[0], r[3], r[1], r[2]))
    return ranked


def main(argv=None):
    parser = argparse.ArgumentParser(description="Suggest candidate selectors from a saved HTML page.")
    parser.add_argument("html", help="Path to the HTML page source file")
    parser.add_argument("--text", "--query", dest="query", required=True,
                        help="Text / aria-label / placeholder to look for")
    parser.add_argument("--limit", type=int, default=10, help="Max suggestions to print")
    args = parser.parse_args(argv)

    try:
        with open(args.html, "r", encoding="utf-8", errors="replace") as f:
            html = f.read()
    except OSError as exc:
        print(f"ERROR: cannot read {args.html}: {exc}", file=sys.stderr)
        return 2

    ranked = suggest(html, args.query)
    if not ranked:
        print(f"No elements matched {args.query!r} by text or {MATCH_ATTRS}.")
        return 1

    print(f"Candidate selectors for {args.query!r} (match counts are over the whole page):\n")
    for conf, kind, sel, count in ranked[: args.limit]:
        uniq = "UNIQUE" if count == 1 else f"{count} matches"
        print(f"  [{conf:3d}] {kind:5s} {sel}    ({uniq})")

    print("\nTip: prefer a UNIQUE, high-confidence candidate; add it to the relevant")
    print("locator in the registry (keep the old one as a fallback).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
