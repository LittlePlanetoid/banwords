## [Unreleased]

## [0.5.2] - 2026-12-29

### 🐛 Bug Fixes

- Word lists are cleaned up: a comma also separates words (`-wl "TODO, fixme"`), spaces around each word are trimmed and empty words are dropped, so a list with no word left exits 2 instead of passing; a TOML `wordslist = "TODO"` string counts as one item instead of crashing (#80)
- Exclude lists get the same cleanup: `-ex "dist, build"` skips `dist` and `build`, empty items are dropped, and a TOML `exclude = "dist"` string counts as one item instead of crashing (#81)
- The "no [tool.banwords] found" warning no longer shows when words are given with `-wl`: a conf is optional then, and the message moves to `-l DEBUG`; without words the warning stays. With no conf found, "no exclude found" also moves to `-l DEBUG`; a conf without exclude still warns (#84)

### ⚙️ Miscellaneous Tasks

- Bump version to 0.5.2 (#86)

## [0.5.1] - 2026-12-22

### 🐛 Bug Fixes

- sdists are built as pax tar archives, as the sdist spec requires and PyPI may soon enforce: the build backend pin moves to `uv_build>=0.14,<0.15`, and CI fails if the sdist is not pax (#69)

### 🚜 Refactor

- `BanwordsConf` moves from `banwords/dataclasses.py` to `banwords/conf.py`: it is not a dataclass, and the old name mirrored the standard library's `dataclasses` (#66)

### 📚 Documentation

- The README installs banwords from PyPI (`uv add --dev`, `uv tool install`, `uvx` or `pip`) instead of `git clone`, which moves to the Dev section; the pre-commit example uses `rev: v0.5.0` (#63)
- Every module, class and function has a docstring, and ruff's `D1` rules fail on a missing one (tests excepted) (#75)
- An API reference built from the docstrings with pdoc is published to GitHub Pages on each push to `main` (`docs.yml`), and CI fails if it does not build; the dev part of the README moves to `docs/contributing.md` (#65)

### ⚙️ Miscellaneous Tasks

- CI pins `actions/checkout` by commit SHA (`# v7.0.1`), like the other actions, instead of the movable `v7` tag (#64)
- Bump version to 0.5.1 (#78)

## [0.5.0] - 2026-12-21

### 🚀 Features

- **Breaking:** matches print as `file:line:col: text` instead of `./file - l.N - text`; the column is the 1-based column of the first match, and paths have no leading `./` (#47)

### 🐛 Bug Fixes

- A match on a last line without a trailing newline no longer runs into the next output line (#47)

### ⚙️ Miscellaneous Tasks

- The pre-commit config gains a local ShellCheck hook (`language: system`) that runs the `shellcheck` binary from PATH and lints shell scripts; the repo has none yet (#56)
- A CI `coverage` job runs the tests under coverage and uploads `coverage.md` as an artifact, with no failing threshold yet (#59)
- Bump version to 0.5.0 (#67)

## [0.4.0] - 2026-12-12

### 🚀 Features

- `.git/` folders are always skipped, at any depth (#49)
- A line containing `banwords: ignore` is skipped, whatever comment syntax surrounds it (#48)
- Usable as a pre-commit hook (`.pre-commit-hooks.yaml`, id `banwords`) (#45)
- Files and folders to scan as positional args, `.` when none (#45); a path that does not exist is skipped with a warning, and `.` is scanned when none exists

### 🐛 Bug Fixes

- `exclude` matches paths relative to where banwords runs, so a multi-part exclude like `src/legacy` still applies when a folder or absolute path is given (#45)
- A match in the file name is no longer highlighted (#50)
- `read_file` errors are logged to stderr instead of printed to stdout (#50)
- Importing `banwords` no longer configures the root logger: `logging.basicConfig` moved into `entry()` (#50)

### 🚜 Refactor

- Drop the unused `@dataclass`, a stale TODO and a redundant `if lines:`; type `list_files` as `list[str]` (#50)

### ⚙️ Miscellaneous Tasks

- The repo's own `exclude` no longer lists `.git` (#49)
- Publish to PyPI with trusted publishing when a GitHub release is published, checking its `vX.Y.Z` tag matches the version (#46)
- Bump version to 0.4.0 (#57)

## [0.3.0] - 2026-12-12

### 🚀 Features

- `--conf` accepts any path; without it, read `pyproject.toml` with `[tool.banwords]`, else `banwords.toml` (#4)
- A missing `--conf` file exits 2 with a clear message instead of a traceback (#4)
- Skip binary files (#24)
- `--gitignore` / `gitignore = true`: list files with git, skipping what `.gitignore` ignores (#24)
- `-w/--whole-word` and `-i/--ignore-case`, or `whole_word` / `ignore_case` in TOML (#23)

### ⚙️ Miscellaneous Tasks

- Add pre-commit as a dev dependency, so `uv run pre-commit install` works (#26)
- Bump version to 0.3.0 (#43)

### 🚜 Refactor

- Parse CLI args in `entry()`, not at import, so `banwords.main` can be imported (#25)

## [0.2.0] - 2026-12-11

### 🚀 Features

- Add CLI args (`-wl`, `-ex`, `-l`) and merge them with TOML args (#16)

### 🐛 Bug Fixes

- Highlighting no longer repeats text when matches overlap (#18, #32)
- Print a matching line once, not once per word (#19, #34)
- Number lines from 1 (#20, #35)
- `exclude` matches whole folder or file names and skips excluded dirs (#21, #33)
- **Breaking:** exit 2 when the wordslist is empty, instead of 0 (#22, #36)

### 📚 Documentation

- Document CLI options, exit codes and exclude matching (#27)

### 🧪 Testing

- Group CLI tests into classes, cover `colorize_line`, `list_files` and `read_file` (#30)

### ⚙️ Miscellaneous Tasks

- Remove deactivated pytest marker (#29)
- Bump version to 0.2.0 (#27)

## [0.0.2] - 2026-07-25

### 🐛 Bug Fixes

- UnicodeDecodeError on file opening (#11)

### 🚜 Refactor

- Change project's skeleton

### 📚 Documentation

- Writed Setup part of readme
- Added Usage part in readme with CLI args and TOML example

### 🎨 Styling

- Add pre-commit linters and lint project (#9)
- Refactor output (#13)

### ⚙️ Miscellaneous Tasks

- Add CI with test stage (#12)
- Simplify readme after first Pypi release (manual release) (#14)
## [0.0.1] - 2026-07-14

### 🚀 Features

- Files can be listed with an exclude list in TOML conf

### ⚙️ Miscellaneous Tasks

- Uv project's ready with empty CLI, backend build and runscript
- TOML conf is now usable with tool.banwords into it
