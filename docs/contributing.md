# Contributing

## Setup

```bash
git clone https://github.com/LittlePlanetoid/banwords.git
cd banwords
uv sync
uv run banwords
```

## API docs

Build them locally, then open `site/index.html`:

```bash
uv run pdoc --docformat markdown banwords -o site
```

Or serve them with live reload: `uv run pdoc --docformat markdown banwords`.
Every module, class and function needs a docstring: ruff's `D1` rules fail without one.
On each push to `main`, `docs.yml` publishes them to GitHub Pages.

## pre-commits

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

## Release

Bump `version` in `pyproject.toml`, then publish a GitHub release whose tag is `vX.Y.Z`, matching it:
the `publish.yml` workflow builds and publishes to PyPI, and fails if the release tag and version differ.

One-time setup, by a maintainer: in the PyPI project settings, add a trusted publisher
with repository `LittlePlanetoid/banwords`, workflow `publish.yml` and environment `pypi`.
