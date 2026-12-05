"""Tests for validate_locale.py. Run: python -m unittest discover -s tools/locale -p "test_*.py" -v"""

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import validate_locale  # noqa: E402

_HERE = Path(__file__).resolve()
# Public repo: tools/ sits next to en/. Game repo: tools/locale/ and the tables under RoRebuildServer.
REPO_LOCALE = (_HERE.parents[1] if (_HERE.parents[1] / "en").is_dir()
               else _HERE.parents[2] / "RoRebuildServer" / "GameConfig" / "ServerData" / "Locale")

BASE = {
    "en": '[t]\ngreeting = "Hello {0}"\nwarn = "<color=#f00>Careful</color>"\n[job.name]\nknight = "Knight"\n[npc.x]\nline = "Short line."\n',
    "es": '[t]\ngreeting = "Hola {0}"\nwarn = "<color=#f00>Cuidado</color>"\n[job.name]\nknight = "Knight"\n[npc.x]\nline = "Línea corta."\n',
    "pt": '[t]\ngreeting = "Olá {0}"\nwarn = "<color=#f00>Cuidado</color>"\n[job.name]\nknight = "Knight"\n[npc.x]\nline = "Linha curta."\n',
}


class Fixture:
    def __init__(self, tables):
        self.root = Path(tempfile.mkdtemp(prefix="locale-test-"))
        for lang, text in tables.items():
            (self.root / lang).mkdir()
            (self.root / lang / "t.toml").write_text(text, encoding="utf-8")

    def problems(self):
        return validate_locale.check(self.root)[0]

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)


class ValidateLocaleTests(unittest.TestCase):
    def run_with(self, **overrides):
        tables = dict(BASE)
        tables.update(overrides)
        f = Fixture(tables)
        try:
            return validate_locale.check(f.root)
        finally:
            f.close()

    def test_a_well_formed_fixture_is_clean(self):
        problems, _ = self.run_with()
        self.assertEqual([], problems)

    def test_a_key_missing_in_spanish_fails(self):
        problems, _ = self.run_with(es=BASE["es"].replace('greeting = "Hola {0}"\n', ""))
        self.assertTrue(any("t.greeting" in p and "es" in p and "missing" in p for p in problems), problems)

    def test_an_orphan_key_in_portuguese_fails(self):
        problems, _ = self.run_with(pt=BASE["pt"] + '[extra]\nonly_pt = "x"\n')
        self.assertTrue(any("extra.only_pt" in p and "pt" in p and "orphan" in p for p in problems), problems)

    def test_a_different_placeholder_set_fails(self):
        problems, _ = self.run_with(es=BASE["es"].replace("Hola {0}", "Hola {1}"))
        self.assertTrue(any("t.greeting" in p and "placeholder" in p for p in problems), problems)

    def test_an_unbalanced_tag_fails(self):
        problems, _ = self.run_with(es=BASE["es"].replace("Cuidado</color>", "Cuidado"))
        self.assertTrue(any("t.warn" in p and "color" in p and "unbalanced" in p for p in problems), problems)

    def test_a_translated_job_name_fails(self):
        problems, _ = self.run_with(es=BASE["es"].replace('knight = "Knight"', 'knight = "Caballero"'))
        self.assertTrue(any("job.name.knight" in p and "English" in p for p in problems), problems)

    def test_an_npc_line_over_two_lines_of_60_fails(self):
        long = " ".join(["palabra"] * 30)
        problems, _ = self.run_with(es=BASE["es"].replace("Línea corta.", long))
        self.assertTrue(any("npc.x.line" in p and "two lines" in p for p in problems), problems)

    def test_a_key_in_a_different_file_than_english_fails(self):
        # The game's NpcLocaleParityTests compare per file; the validator must too, or a green public pull request
        # leaves a pin this repo cannot take.
        tables = dict(BASE)
        f = Fixture(tables)
        try:
            es = f.root / "es" / "t.toml"
            es.write_text(BASE["es"].replace('greeting = "Hola {0}"\n', ""), encoding="utf-8")
            (f.root / "es" / "other.toml").write_text('[t]\ngreeting = "Hola {0}"\n', encoding="utf-8")
            problems = validate_locale.check(f.root)[0]
        finally:
            f.close()
        self.assertTrue(any("t.greeting" in p and "es/other.toml" in p and "t.toml" in p for p in problems), problems)

    def test_a_non_string_value_fails(self):
        problems, _ = self.run_with(es=BASE["es"] + "[n]\ncount = 3\n")
        self.assertTrue(any("n.count" in p and "string" in p for p in problems), problems)

    def test_a_partial_new_language_passes_and_reports_coverage(self):
        problems, coverage = self.run_with(fr='[t]\ngreeting = "Bonjour {0}"\n')
        self.assertEqual([], problems)
        self.assertIn("fr", coverage)
        self.assertEqual(1, coverage["fr"][0])
        self.assertEqual(4, coverage["fr"][1])

    def test_a_new_language_still_checks_placeholders(self):
        problems, _ = self.run_with(fr='[t]\ngreeting = "Bonjour"\n')
        self.assertTrue(any("t.greeting" in p and "fr" in p and "placeholder" in p for p in problems), problems)

    def test_the_shipped_tables_are_clean(self):
        self.assertTrue((REPO_LOCALE / "en").is_dir(), REPO_LOCALE)
        problems, coverage = validate_locale.check(REPO_LOCALE)
        self.assertEqual([], problems, "\n".join(problems[:40]))
        self.assertGreater(coverage["en"][1], 1000)

    def test_the_command_line_exits_1_on_a_problem(self):
        tables = dict(BASE)
        tables["es"] = BASE["es"].replace("Hola {0}", "Hola")
        f = Fixture(tables)
        try:
            self.assertEqual(1, validate_locale.main([str(f.root)]))
        finally:
            f.close()


if __name__ == "__main__":
    unittest.main()
