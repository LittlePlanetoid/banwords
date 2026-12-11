import subprocess
import sys

import pytest


# main.py parses CLI args at import (#25), so run entry() in a subprocess
def _run(tmp_path, wordslist: list[str]) -> subprocess.CompletedProcess:
    (tmp_path / "pyproject.toml").write_text(
        f'[tool.banwords]\nwordslist = {wordslist}\nexclude = ["pyproject.toml"]\n'
    )
    return subprocess.run(
        [sys.executable, "-c", "from banwords.main import entry; entry()"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )


class TestEntry:
    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_prints_matching_line_once
    def test_prints_matching_line_once(self, tmp_path):
        (tmp_path / "a.txt").write_text("clean\nabc todo\n")
        result = _run(tmp_path, ["ab", "bc", "todo"])
        assert result.returncode == 1
        assert len(result.stdout.splitlines()) == 1

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_line_numbers_start_at_1
    def test_line_numbers_start_at_1(self, tmp_path):
        (tmp_path / "a.txt").write_text("clean\ntodo\n")
        assert " - l.2 - " in _run(tmp_path, ["todo"]).stdout

    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_exit_code
    @pytest.mark.parametrize(
        ("wordslist", "code"),
        [(["todo"], 0), ([], 2)],
    )
    def test_exit_code(self, tmp_path, wordslist, code):
        (tmp_path / "a.txt").write_text("clean\n")
        assert _run(tmp_path, wordslist).returncode == code
