# banwords

Python tool. Scans project and alerts by words-list

## Setup

If you have no specific need, or no need to search words in Python's project, consider to use a bash onliner :

```bash
(
    grep -r \
         -n \
         --include="*" \
         --exclude-dir=".venv" \
         --exclude-dir=".git" \
         --exclude-dir="__pycache__" \
         "(b)list|of|words|to|search(/b)" \
         .
) || echo "no banword found"
```

Otherwise, install banwords from PyPI:

```bash
# in a uv project, as a dev dependency
uv add --dev banwords

# as a standalone tool, available everywhere
uv tool install banwords  # or run it once with: uvx banwords

# with pip
pip install banwords
```

banwords needs a TOML conf or `-wl` words to search (see below).

## Usage

`banwords [options] [paths ...]`

Once installed as a tool or with pip, run `banwords` directly; in a uv project, run `uv run banwords`.

| option                | usage                                    | default          |
| :-------------------- | :--------------------------------------- | :--------------- |
| `paths`               | files or folders to scan                 | `.`              |
| `-c`, `--conf`        | TOML conf path, must exist               | see below        |
| `-wl`, `--wordslist`  | words to search, added to the TOML ones  | none             |
| `-ex`, `--exclude`    | paths to skip, added to the TOML ones    | none             |
| `-gi`, `--gitignore`  | list files with git, skip what `.gitignore` ignores | off     |
| `-w`, `--whole-word`  | match whole words: `ban` skips `banwords` | off             |
| `-i`, `--ignore-case` | match whatever the case: `todo` finds `TODO` | off           |
| `-l`, `--loglevel`    | `INFO` or `DEBUG`                        | `INFO`           |

Without `--conf`, banwords reads `pyproject.toml` if it has `[tool.banwords]`, else `banwords.toml`.
With no conf at all, `-wl` alone is enough.

CLI values are merged with the TOML ones: TOML first, then CLI, without duplicates.
Example: `uv run banwords -wl todo fixme -ex .venv dist`

`exclude` (and `--gitignore` for folders) still applies to the given paths.
A given path that does not exist is skipped with a warning; if none exists, the current folder is scanned.
Put `--` before paths that follow `-wl` or `-ex`: `uv run banwords -wl todo -- src/`.

Each matching line is printed once as `<file>:<line>:<col>: <text>` (`<col>` is the 1-based column of the first match), words in red.

Exit codes:

| code | meaning                                    |
| :--: | :----------------------------------------- |
| 0    | no banned word found                       |
| 1    | at least one banned word found             |
| 2    | wordslist is empty (in TOML and CLI)       |

### TOML conf

setup banwords with a TOML's conf. You need to mark banwords part using `[tool.banwords]`.

| marker    | usage                                              | example                                                 |
| :-------- | :------------------------------------------------: | ------------------------------------------------------: |
| wordslist | words to find and match                            | wordslist = ["word1", "word2"]                          |
| exclude   | skip paths matching whole folder or file names     | exclude = [".venv", "\_\_pycache__", "uv.lock"]         |
| gitignore | list files with git, skip what `.gitignore` ignores | gitignore = true                                       |
| whole_word | match whole words only                            | whole_word = true                                       |
| ignore_case | match whatever the case                          | ignore_case = true                                      |

Binary files (a NUL byte in their first 8000 bytes, like git) are always skipped.
`.git/` folders, at any depth, are always skipped, like git does.
With `gitignore`, `exclude` still applies; outside a git repo banwords warns and walks all files.

`exclude` matches whole names: `dist` skips `dist/` but not `distance.py`, and `.git` does not skip `.github/`.

### Ignore a line

A line containing `banwords: ignore`, in any comment syntax, is skipped:

```python
FORBIDDEN = ["todo"]  # banwords: ignore
```

## Use as a pre-commit hook

In your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/LittlePlanetoid/banwords
    rev: v0.5.0
    hooks:
      - id: banwords
```

pre-commit passes the staged files as paths; words come from your `[tool.banwords]` conf.
To give words in `args`, end them with `--` so the file names are not read as words:
`args: ["-wl", "todo", "--"]`.

## Dev

Local setup project :

```bash
git clone https://github.com/LittlePlanetoid/banwords.git
cd banwords
uv sync
uv run banwords
```

### pre-commits

Setup: `uv run pre-commit install`

The ShellCheck hook needs `shellcheck` on your PATH: it is in the AI_env
image, or install it with `apt install shellcheck` or `brew install shellcheck`.

Usage:

```bash
# usage on whole project
uv run pre-commit run --all-files

# usage on committed changes
uv run pre-commit run
```

### Release

Bump `version` in `pyproject.toml`, then publish a GitHub release whose tag is `vX.Y.Z`, matching it:
the `publish.yml` workflow builds and publishes to PyPI, and fails if the release tag and version differ.

One-time setup, by a maintainer: in the PyPI project settings, add a trusted publisher
with repository `LittlePlanetoid/banwords`, workflow `publish.yml` and environment `pypi`.
