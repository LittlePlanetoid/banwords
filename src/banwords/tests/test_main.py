import subprocess
import sys

import pytest
from colorama import Fore, Style


# a subprocess gives entry() its own argv, cwd and exit code
def _run(
    tmp_path,
    wordslist: list[str],
    args: tuple[str, ...] = (),
    exclude: tuple[str, ...] = (),
) -> subprocess.CompletedProcess:
    (tmp_path / "pyproject.toml").write_text(
        f"[tool.banwords]\nwordslist = {wordslist}\n"
        f"exclude = {['pyproject.toml', *exclude]}\n"
    )
    return subprocess.run(
        [sys.executable, "-c", "from banwords.main import entry; entry()", *args],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )


class TestEntry:
    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_import_does_not_parse_argv
    def test_import_does_not_parse_argv(self):
        # pytest's own argv would make argparse exit if parsed at import (#25)
        import banwords.main  # noqa: F401

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_prints_matching_line_once
    def test_prints_matching_line_once(self, tmp_path):
        (tmp_path / "a.txt").write_text("clean\nabc todo\n")
        result = _run(tmp_path, ["ab", "bc", "todo"])
        assert result.returncode == 1
        assert len(result.stdout.splitlines()) == 1

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_line_numbers_start_at_1
    def test_line_numbers_start_at_1(self, tmp_path):
        (tmp_path / "a.txt").write_text("clean\ntodo\n")
        assert "a.txt:2:1: " in _run(tmp_path, ["todo"]).stdout

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_column_is_first_match
    def test_column_is_first_match(self, tmp_path):
        (tmp_path / "a.txt").write_text("  x todo fixme\n")
        out = _run(tmp_path, ["fixme", "todo"]).stdout
        assert out == "a.txt:1:5:   x todo fixme\n"

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_last_line_without_newline
    def test_last_line_without_newline(self, tmp_path):
        (tmp_path / "a.txt").write_text("no newline todo")
        (tmp_path / "b.txt").write_text("todo x\n")
        out = _run(tmp_path, ["todo"], ("a.txt", "b.txt")).stdout
        assert out == "a.txt:1:12: no newline todo\nb.txt:1:1: todo x\n"

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_exit_code
    @pytest.mark.parametrize(
        ("wordslist", "code"),
        [(["todo"], 0), ([], 2)],
    )
    def test_exit_code(self, tmp_path, wordslist, code):
        (tmp_path / "a.txt").write_text("clean\n")
        assert _run(tmp_path, wordslist).returncode == code

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_path_is_not_colorized
    def test_path_is_not_colorized(self, tmp_path, monkeypatch, capsys):
        # in-process: colorama strips colours from a subprocess's non-tty stdout
        from banwords.main import entry

        (tmp_path / "todo.txt").write_text("todo\n")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["banwords", "-wl", "todo"])
        with pytest.raises(SystemExit):
            entry()
        out = capsys.readouterr().out
        assert out == f"todo.txt:1:1: {Fore.RED}todo{Style.RESET_ALL}\n"

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_missing_path_is_skipped
    @pytest.mark.parametrize(
        ("args", "expected"),
        [(("a.txt", "nope.txt"), ["a.txt"]), (("nope.txt",), ["a.txt", "b.txt"])],
    )
    def test_missing_path_is_skipped(self, tmp_path, args, expected):
        for name in ["a.txt", "b.txt"]:
            (tmp_path / name).write_text("todo\n")
        result = _run(tmp_path, ["todo"], args)
        assert "nope.txt not found" in result.stderr
        out = sorted(line.split(":")[0] for line in result.stdout.splitlines())
        assert out == expected

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_scans_only_given_paths
    @pytest.mark.parametrize(
        ("path", "expected"), [("a.txt", "a.txt"), ("sub", "sub/b.txt")]
    )
    def test_scans_only_given_paths(self, tmp_path, path, expected):
        (tmp_path / "sub").mkdir()
        for name in ["a.txt", "sub/b.txt"]:
            (tmp_path / name).write_text("todo\n")
        out = _run(tmp_path, ["todo"], (path,)).stdout.splitlines()
        assert [line.split(":")[0] for line in out] == [expected]

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_exclude_matches_from_cwd
    @pytest.mark.parametrize("gitignore", [False, True])
    def test_exclude_matches_from_cwd(self, tmp_path, gitignore):
        if gitignore:
            subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
        (tmp_path / "sub").mkdir()
        (tmp_path / "sub" / "b.txt").write_text("todo\n")
        args = ("sub", "-gi") if gitignore else ("sub",)
        result = _run(tmp_path, ["todo"], args, exclude=("sub/b.txt",))
        assert (result.returncode, result.stdout) == (0, "")

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_skips_line_with_ignore_marker
    def test_skips_line_with_ignore_marker(self, tmp_path):
        (tmp_path / "a.txt").write_text("todo  # banwords: ignore\ntodo\n")
        assert _run(tmp_path, ["todo"]).stdout.splitlines() == ["a.txt:2:1: todo"]

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_marker_itself_is_not_a_match
    @pytest.mark.parametrize("word", ["ignore", "banwords"])
    def test_marker_itself_is_not_a_match(self, tmp_path, word):
        (tmp_path / "a.txt").write_text("# banwords: ignore\n")
        assert _run(tmp_path, [word]).returncode == 0
