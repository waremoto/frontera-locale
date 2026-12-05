# Contributing

Thank you for helping Frontera Online speak your language. Small pull requests are welcome: one fixed line is a
fine contribution.

## The rules

1. **English is the reference.** Change an English line only to fix the English. Add or remove a key only in a
   pull request that also changes the game; translators never invent keys.
   Keep every key in the file of the same name as English: a key of `en/npc_towns.toml` lives in
   `es/npc_towns.toml`, under the same header.
2. **Keep the game terms in English.** Write these exactly as the English table does, inside your translated
   sentence: job, skill and stat names; item, card, monster, map, city and NPC names; Kafra, zeny; status effects,
   elements, races, sizes; HP, SP, ASPD, Base level, Job level. Players search wikis and talk to each other with
   these words. The checker enforces job names (`job.name.*`).
3. **Keep every placeholder.** `{0}`, `{1:N0}` and friends are filled in by the game. Your line must use the same
   numbers as English; the order may change.
4. **Keep every tag balanced.** `<b>`, `<i>`, `<color=#3355FF>`, `<size=120%>` must close in the same order they
   open.
5. **Keep NPC lines short.** Anything under `npc.` must fit two lines of 60 characters. Use `\n` for the line break.
6. **Write for players.** Short, plain sentences. If a line is unclear in English, open an issue instead of
   guessing.

## Correct a line

1. Find the key in `en/` (search for the English text), then the same key in your language's folder.
2. Edit the value, keep the quotes, run `python tools/validate_locale.py`, open a pull request.

## Start a new language

1. Create a folder named after the language: a two or three letter code, optionally with a region
   (`fr`, `de`, `pt-PT`).
2. Copy any files you want to translate from `en/`, keep the headers and keys, and translate the values.
   You do not need every file or every key: a missing key shows the English line in the game.
3. Run the checker. It reports your coverage (`fr: 812/5000 keys (16.2%)`); missing keys are fine, but keys that do
   not exist in English, broken placeholders and broken tags are problems.
4. Open a pull request. A maintainer wires the language into the game's language picker once it covers enough of the
   interface to be playable; until then the folder simply waits here.

Languages with a non-Latin script (Chinese, Japanese, Korean, Thai, Arabic...) also need a font in the game. Say so
in your pull request so it can be planned.

## Review

A maintainer reviews every pull request. The `validate` check must be green before merge. By opening a pull request
you agree to release your text under CC BY 4.0 and any code under MIT (see [LICENSE](LICENSE)).
