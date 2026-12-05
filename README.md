# Frontera Online — locale tables

[![validate](https://github.com/waremoto/frontera-locale/actions/workflows/validate.yml/badge.svg)](https://github.com/waremoto/frontera-locale/actions/workflows/validate.yml)

Every line of text the game [Frontera Online](https://rompe.maremoto.dev) shows a player, in every language it
speaks. Fix a typo, improve a translation or start a new language with a pull request; the game picks up merged
changes on its next update.

| Folder | Language | State |
|---|---|---|
| `en/` | English | reference: every other language follows its keys |
| `es/` | Español (latinoamericano neutro) | shipped, complete |
| `pt/` | Português (Brasil) | shipped, complete |

## How the tables look

Each language folder holds the same set of TOML files. A table header and a key join into one dotted key:

```toml
# es/npc_towns.toml
[npc.turtle]
pitch = "Je... ¿curioso por Turtle Island, eh?\nPuedo ayudarte."
```

is the key `npc.turtle.pitch`. Its English line lives under the same header and key in `en/npc_towns.toml`.

## Check your change

You need Python 3.11 or newer and nothing else:

```sh
python tools/validate_locale.py
```

It prints how many keys each language has and every problem it finds, and ends with `0 problem(s)` when the tables
are good. The same check runs on every pull request.

## Contribute

Read [CONTRIBUTING.md](CONTRIBUTING.md): what stays in English, what the checker enforces, and how to start a new
language.

## Licence

The text is [CC BY 4.0](LICENSE); the scripts in `tools/` are [MIT](tools/LICENSE).
