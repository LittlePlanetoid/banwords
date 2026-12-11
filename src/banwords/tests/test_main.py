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
    # NOTE: uv run pytest src/banwords/tests/test_main.py::TestEntry::test_exit_code
    @pytest.mark.parametrize(
        ("wordslist", "code"),
        [(["todo"], 0), ([], 2)],
    )
    def test_exit_code(self, tmp_path, wordslist, code):
        (tmp_path / "a.txt").write_text("clean\n")
        assert _run(tmp_path, wordslist).returncode == code
