#!/usr/bin/env python3
"""
Check acronym usage across LaTeX chapter files.

Reports:
  - Acronyms defined but never used
  - Acronyms whose FIRST use bypasses glossaries auto-expansion (\acrshort, \acrlong)
  - All first-use locations in chapter order
  - Unknown acronym keys referenced in text
"""

import re
from pathlib import Path

# ── Config ──────────────────────────────────────────────────────────────────
ACRONYMS_FILE = Path("text/acronyms.tex")

# Files scanned IN ORDER (first-use tracking respects this order)
CHAPTER_FILES = [
    Path("text/chapter1.tex"),
    Path("text/chapter2.tex"),
    Path("text/chapter3.tex"),
    Path("text/chapter4.tex"),
    Path("text/chapter5.tex"),
    Path("text/chapter6.tex"),
    Path("text/appendix.tex"),
]

# ── Regex patterns ───────────────────────────────────────────────────────────
RE_NEWACRO  = re.compile(r'\\newacronym\{([^}]+)\}\{([^}]+)\}\{([^}]+)\}')

# Commands that let glossaries track first-use automatically
RE_GLS      = re.compile(r'\\[Gg][Ll][Ss](?:pl|symbol|disp|link|text|reset)?\*?\{([^}]+)\}')

# Commands that BYPASS first-use tracking
RE_ACRSHORT = re.compile(r'\\[Aa][Cc][Rr][Ss][Hh][Oo][Rr][Tt]\*?\{([^}]+)\}')
RE_ACRLONG  = re.compile(r'\\[Aa][Cc][Rr][Ll][Oo][Nn][Gg]\*?\{([^}]+)\}')
RE_ACRFULL  = re.compile(r'\\[Aa][Cc][Rr][Ff][Uu][Ll][Ll]\*?\{([^}]+)\}')

RE_COMMENT  = re.compile(r'(?<!\\)%.*')  # strip inline comments


# ── Helpers ──────────────────────────────────────────────────────────────────
def parse_acronyms(path: Path) -> dict:
    acros = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = RE_NEWACRO.search(line)
        if m:
            key, short, long_ = m.group(1), m.group(2), m.group(3)
            acros[key.lower()] = {"short": short, "long": long_, "key": key}
    return acros


def scan_file(path: Path) -> list[tuple[int, str, str]]:
    """Return [(lineno, cmd_type, key)] for every acronym command found."""
    if not path.exists():
        return []
    hits = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        stripped = raw.lstrip()
        if stripped.startswith("%"):
            continue
        line = RE_COMMENT.sub("", raw)

        for m in RE_GLS.finditer(line):
            hits.append((lineno, "gls", m.group(1).lower()))
        for m in RE_ACRSHORT.finditer(line):
            hits.append((lineno, "acrshort", m.group(1).lower()))
        for m in RE_ACRLONG.finditer(line):
            hits.append((lineno, "acrlong", m.group(1).lower()))
        for m in RE_ACRFULL.finditer(line):
            hits.append((lineno, "acrfull", m.group(1).lower()))
    return hits


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    acronyms = parse_acronyms(ACRONYMS_FILE)
    print(f"Acronyms defined: {len(acronyms)}\n")

    # key → (filename, lineno, cmd)
    first_use: dict[str, tuple[str, int, str]] = {}
    all_uses:  dict[str, list] = {k: [] for k in acronyms}
    unknown:   list[tuple[str, int, str]] = []

    for chapter in CHAPTER_FILES:
        if not chapter.exists():
            print(f"[SKIP] {chapter} not found")
            continue
        for lineno, cmd, key in scan_file(chapter):
            if key not in acronyms:
                unknown.append((chapter.name, lineno, key))
                continue
            all_uses[key].append((chapter.name, lineno, cmd))
            if key not in first_use:
                first_use[key] = (chapter.name, lineno, cmd)

    # ── Unused ───────────────────────────────────────────────────────────────
    unused = [k for k in acronyms if not all_uses[k]]
    if unused:
        print("=" * 60)
        print("UNUSED ACRONYMS")
        print("=" * 60)
        for k in sorted(unused):
            a = acronyms[k]
            print(f"  {a['key']:20s}  {a['short']:10s}  {a['long']}")
        print()

    # ── First-use problems ───────────────────────────────────────────────────
    bad_first = [
        (fname, ln, key, cmd)
        for key, (fname, ln, cmd) in first_use.items()
        if cmd in ("acrshort", "acrlong")
    ]
    if bad_first:
        print("=" * 60)
        print("FIRST USE BYPASSES AUTO-EXPANSION  (use \\gls{} instead)")
        print("=" * 60)
        for fname, ln, key, cmd in sorted(bad_first):
            a = acronyms[key]
            print(f"  {fname}:{ln:<5}  \\{cmd}{{{key}}}  →  {a['short']} / {a['long']}")
        print()

    # ── Unknown keys ─────────────────────────────────────────────────────────
    if unknown:
        print("=" * 60)
        print("UNKNOWN KEYS  (used in text but not in acronyms.tex)")
        print("=" * 60)
        for fname, ln, key in sorted(unknown):
            print(f"  {fname}:{ln:<5}  {key}")
        print()

    # ── First-use summary ────────────────────────────────────────────────────
    print("=" * 60)
    print("FIRST USE LOCATIONS")
    print("=" * 60)
    print(f"  {'key':<20} {'short':<10} {'first in':<30} {'cmd'}")
    print(f"  {'-'*20} {'-'*10} {'-'*30} {'-'*10}")
    for key in sorted(acronyms):
        a = acronyms[key]
        if key in first_use:
            fname, ln, cmd = first_use[key]
            marker = "" if cmd == "gls" else f"  ⚠ \\{cmd}"
            print(f"  {a['key']:<20} {a['short']:<10} {fname}:{ln:<20}{marker}")
        else:
            print(f"  {a['key']:<20} {a['short']:<10} (never used)")
    print()

    if not unused and not bad_first and not unknown:
        print("All acronym usages look correct!")


if __name__ == "__main__":
    main()
