#!/usr/bin/env python3
"""Validate Frontera locale tables.

Layout: <root>/<lang>/*.toml. Table headers and keys join into dotted keys
(`[ui.login]` + `waiting = "..."` -> `ui.login.waiting`). English (`en`) is the reference.

Rules
- Every file parses as TOML and every leaf is a string.
- Shipped languages (en, es, pt): exactly the English keys, no missing key, no orphan key.
- Every key sits in the file of the same name as in English (`es/npc_towns.toml` for a key of `en/npc_towns.toml`),
  as the game's parity test reads them per file.
- Any other language may be partial: a missing key falls back to English in the game and is
  reported as coverage only. Orphan keys are still problems.
- Every language: the same {N} placeholders as English and balanced <b> <i> <color=...> <size=...> tags.
- Game terms stay English: every `job.name.*` value equals English.
- `npc.*` lines fit two lines of 60 characters.

Usage: python validate_locale.py [root]   (exit 0 clean, 1 on any problem)
Python 3.11+, standard library only.
"""

import re
import sys
import textwrap
import tomllib
from pathlib import Path

REFERENCE = "en"
SHIPPED = ("en", "es", "pt")
LANG_DIR = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,4})?$")
PLACEHOLDER = re.compile(r"\{(\d+)(?:[:,][^}]*)?\}")
TAG = re.compile(r"<(/?)(b|i|color|size)(?:=[^>]*)?>", re.IGNORECASE)
NPC_LINE_WIDTH = 60
NPC_MAX_LINES = 2


def _flatten(prefix, node, out, problems, where):
    for key, value in node.items():
        full = prefix + "." + key if prefix else key
        if isinstance(value, dict):
            _flatten(full, value, out, problems, where)
        elif isinstance(value, str):
            out[full] = value
        else:
            problems.append(f"{where}: {full} is not a string ({type(value).__name__})")


def load(root):
    """Return ({lang: {key: value}}, {lang: {key: file name}}, problems)."""
    root = Path(root)
    tables, files, problems = {}, {}, []
    for lang_dir in sorted(p for p in root.iterdir() if p.is_dir() and LANG_DIR.match(p.name)):
        keys, file_of = {}, {}
        for path in sorted(lang_dir.glob("*.toml")):
            where = f"{lang_dir.name}/{path.name}"
            try:
                data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
            except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
                problems.append(f"{where}: does not parse ({exc})")
                continue
            flat = {}
            _flatten("", data, flat, problems, where)
            for key, value in flat.items():
                if key in keys:
                    problems.append(f"{where}: {key} is defined twice in {lang_dir.name}")
                keys[key] = value
                file_of[key] = path.name
        tables[lang_dir.name] = keys
        files[lang_dir.name] = file_of
    return tables, files, problems


def _placeholders(text):
    return sorted(set(PLACEHOLDER.findall(text)))


def _tags_balanced(text):
    stack = []
    for closing, name in TAG.findall(text):
        name = name.lower()
        if not closing:
            stack.append(name)
        elif not stack or stack.pop() != name:
            return name
    return stack[-1] if stack else None


def _npc_lines(text):
    lines = 0
    for part in text.split("\n"):
        plain = TAG.sub("", part)
        lines += max(1, len(textwrap.wrap(plain, NPC_LINE_WIDTH)))
    return lines


def check(root):
    """Return (problems, coverage). coverage = {lang: (translated, total English keys)}."""
    tables, files, problems = load(root)
    if REFERENCE not in tables or not tables[REFERENCE]:
        return problems + [f"{REFERENCE}: missing or empty (the reference language)"], {}
    ref = tables[REFERENCE]
    coverage = {}
    for lang, keys in tables.items():
        present = [k for k in ref if k in keys]
        coverage[lang] = (len(present), len(ref))
        for key in sorted(set(keys) - set(ref)):
            problems.append(f"{lang}: {key} is an orphan key (not in {REFERENCE})")
        if lang in SHIPPED:
            for key in sorted(set(ref) - set(keys)):
                problems.append(f"{lang}: {key} is missing")
        for key in present:
            text, source = keys[key], ref[key]
            here, there = files[lang][key], files[REFERENCE][key]
            if here != there:
                problems.append(f"{lang}: {key} is in {lang}/{here} but {REFERENCE} has it in {REFERENCE}/{there}")
            if lang != REFERENCE and _placeholders(text) != _placeholders(source):
                problems.append(f"{lang}: {key} placeholder set {_placeholders(text)} differs from {REFERENCE} {_placeholders(source)}")
            bad = _tags_balanced(text)
            if bad:
                problems.append(f"{lang}: {key} has an unbalanced <{bad}> tag (color, size, b and i must close in order)")
            if lang != REFERENCE and key.startswith("job.name.") and text != source:
                problems.append(f"{lang}: {key} must stay English ('{source}'), found '{text}'")
            if key.startswith("npc.") and _npc_lines(text) > NPC_MAX_LINES:
                problems.append(f"{lang}: {key} is longer than two lines of {NPC_LINE_WIDTH} characters")
    return problems, coverage


def _default_root():
    here = Path(__file__).resolve().parent.parent
    return here if (here / REFERENCE).is_dir() else None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    root = Path(argv[0]) if argv else _default_root()
    if root is None or not root.is_dir():
        print("usage: validate_locale.py <locale root holding en/, es/, ...>", file=sys.stderr)
        return 2
    problems, coverage = check(root)
    for lang in sorted(coverage):
        done, total = coverage[lang]
        print(f"{lang}: {done}/{total} keys ({100.0 * done / total if total else 0:.1f}%)")
    for problem in problems:
        print("PROBLEM " + problem)
    print(f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
