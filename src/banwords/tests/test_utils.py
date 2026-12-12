import subprocess
from argparse import Namespace

import pytest
from colorama import Fore, Style

from banwords.dataclasses import BanwordsConf
from banwords.utils import colorize_line, list_files, read_file, words_pattern


def _red(word: str) -> str:
    return f"{Fore.RED}{word}{Style.RESET_ALL}"


def _plain(line: str) -> str:
    return line.replace(str(Fore.RED), "").replace(str(Style.RESET_ALL), "")


def _conf(exclude: list[str], gitignore: bool = False) -> BanwordsConf:
    return BanwordsConf(
        conf={"wordslist": ["todo"], "exclude": exclude, "gitignore": gitignore},
        args=Namespace(
            wordslist=None,
            exclude=None,
            gitignore=False,
            whole_word=False,
            ignore_case=False,
        ),
    )


class TestColorizeLine:
    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestColorizeLine::test_returns_line_unchanged_without_match
    def test_returns_line_unchanged_without_match(self):
        assert (
            colorize_line("nothing here\n", words_pattern(["todo"])) == "nothing here\n"
        )

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestColorizeLine::test_highlights_every_match
    def test_highlights_every_match(self):
        line = "a todo, a fixme and a todo\n"
        assert colorize_line(line, words_pattern(["todo", "fixme"])) == (
            f"a {_red('todo')}, a {_red('fixme')} and a {_red('todo')}\n"
        )

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestColorizeLine::test_keeps_the_text
    @pytest.mark.parametrize(
        ("line", "words"),
        [
            ("todo at start", ["todo"]),
            ("ends with todo", ["todo"]),
            ("todotodo", ["todo"]),
            ("abc todo", ["ab", "bc", "todo"]),
            ("abcd", ["abcd", "bc"]),
        ],
    )
    def test_keeps_the_text(self, line, words):
        assert _plain(colorize_line(line, words_pattern(words))) == line

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestColorizeLine::test_options
    @pytest.mark.parametrize(
        ("line", "options", "expected"),
        [
            ("banwords ban", {}, f"{_red('ban')}words {_red('ban')}"),
            ("banwords ban", {"whole_word": True}, f"banwords {_red('ban')}"),
            ("x #ban", {"whole_word": True}, f"x {_red('#ban')}"),
            ("BAN Ban", {}, "BAN Ban"),
            ("BAN Ban", {"ignore_case": True}, f"{_red('BAN')} {_red('Ban')}"),
        ],
    )
    def test_options(self, line, options, expected):
        words = ["#ban"] if "#" in line else ["ban"]
        assert colorize_line(line, words_pattern(words, **options)) == expected

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestColorizeLine::test_empty_word_matches_nothing
    def test_empty_word_matches_nothing(self):
        assert words_pattern([""]).search("anything") is None


class TestListFiles:
    @pytest.fixture
    def tree(self, tmp_path):
        for path in ["a.py", "sub/b.py", "sub/distance.py", "dist/c.py"]:
            (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / path).write_text("")
        return tmp_path

    def _names(self, files: list[str] | None, root) -> set[str]:
        return {str(f).removeprefix(f"{root}/") for f in files or []}

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_lists_files_recursively
    def test_lists_files_recursively(self, tree):
        files = list_files(_conf([]), start_path=str(tree))
        assert self._names(files, tree) == {
            "a.py",
            "sub/b.py",
            "sub/distance.py",
            "dist/c.py",
        }

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_skips_excluded_paths
    def test_skips_excluded_paths(self, tree):
        files = list_files(_conf(["sub/b.py"]), start_path=str(tree))
        assert "sub/b.py" not in self._names(files, tree)

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_exclude_matches_whole_path_parts
    @pytest.mark.parametrize(
        ("exclude", "expected"),
        [
            ("dist", {"a.py", "sub/b.py", "sub/distance.py"}),
            ("sub", {"a.py", "dist/c.py"}),
            ("", {"a.py", "sub/b.py", "sub/distance.py", "dist/c.py"}),
        ],
    )
    def test_exclude_matches_whole_path_parts(self, tree, exclude, expected):
        files = list_files(_conf([exclude]), start_path=str(tree))
        assert self._names(files, tree) == expected

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_dot_git_does_not_exclude_dot_github
    def test_dot_git_does_not_exclude_dot_github(self, tmp_path):
        for path in [".git/HEAD", ".github/ci.yml", ".gitignore"]:
            (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / path).write_text("")
        files = list_files(_conf([".git"]), start_path=str(tmp_path))
        assert self._names(files, tmp_path) == {".github/ci.yml", ".gitignore"}

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_file_path
    @pytest.mark.parametrize(("exclude", "listed"), [([], True), (["b.py"], False)])
    def test_file_path(self, tree, exclude, listed):
        file = str(tree / "sub" / "b.py")
        assert list_files(_conf(exclude), start_path=file) == ([file] if listed else [])

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_absolute_file_path_ignores_dirs_above_cwd
    def test_absolute_file_path_ignores_dirs_above_cwd(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "a.py").write_text("")
        file = str(tmp_path / "a.py")
        assert list_files(_conf([tmp_path.parent.name]), start_path=file) == [file]

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_always_skips_dot_git_dirs
    def test_always_skips_dot_git_dirs(self, tmp_path):
        for path in [".git/HEAD", "sub/.git/x", ".github/ci.yml", "a.py"]:
            (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / path).write_text("")
        files = list_files(_conf([]), start_path=str(tmp_path))
        assert self._names(files, tmp_path) == {".github/ci.yml", "a.py"}

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_gitignore_mode
    def test_gitignore_mode(self, tree):
        subprocess.run(["git", "init", "-q"], cwd=tree, check=True)
        (tree / ".gitignore").write_text("dist/\n")
        files = list_files(_conf(["sub/b.py"], gitignore=True), start_path=str(tree))
        assert self._names(files, tree) == {".gitignore", "a.py", "sub/distance.py"}

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestListFiles::test_gitignore_mode_outside_git_walks_all
    def test_gitignore_mode_outside_git_walks_all(self, tree):
        files = list_files(_conf([], gitignore=True), start_path=str(tree))
        assert len(self._names(files, tree)) == 4


class TestReadFile:
    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestReadFile::test_returns_lines_with_newlines
    def test_returns_lines_with_newlines(self, tmp_path):
        file = tmp_path / "f.txt"
        file.write_text("one\ntwo")
        assert read_file(str(file)) == ["one\n", "two"]

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestReadFile::test_returns_empty_list_for_empty_or_missing_file
    @pytest.mark.parametrize("create", [True, False])
    def test_returns_empty_list_for_empty_or_missing_file(self, tmp_path, create):
        file = tmp_path / "f.txt"
        if create:
            file.write_text("")
        assert read_file(str(file)) == []

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestReadFile::test_skips_binary_file
    def test_skips_binary_file(self, tmp_path):
        file = tmp_path / "f.pyc"
        file.write_bytes(b"\x00\x01todo\n")
        assert read_file(str(file)) == []

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestReadFile::test_drops_bytes_that_are_not_utf8
    def test_drops_bytes_that_are_not_utf8(self, tmp_path):
        file = tmp_path / "f.bin"
        file.write_bytes(b"to\xffdo\n")
        assert read_file(str(file)) == ["todo\n"]

    # NOTE: uv run pytest src/banwords/tests/test_utils.py::TestReadFile::test_missing_file_keeps_stdout_clean
    def test_missing_file_keeps_stdout_clean(self, tmp_path, capsys):
        # stdout carries only matches; errors go to the logger (stderr)
        assert read_file(str(tmp_path / "missing.txt")) == []
        assert capsys.readouterr().out == ""
