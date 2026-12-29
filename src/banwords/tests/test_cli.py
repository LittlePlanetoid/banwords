from pytest import mark, raises
from banwords.cli import cli_args, log_levels
from banwords.utils import get_banwords_conf


def _parsed_conf(args):
    return cli_args().parse_args(args)


TOML_WORDSLIST: list[str] = ["word_toml_1", "word_toml_2", "word_cli_toml_1"]


@mark.cli
class TestCliArgs:
    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestCliArgs::test_conf_file
    @mark.parametrize(
        "conf",
        [
            ["--conf", "pyproject.toml"],
            ["--conf", "banwords.toml"],
            ["--conf", "configs/any.toml"],
        ],
    )
    def test_conf_file(self, conf) -> None:
        parsed_args = _parsed_conf(conf)
        assert parsed_args.conf
        assert parsed_args.conf == conf[1]

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestCliArgs::test_conf_log_level
    @mark.parametrize(
        "loglevel",
        [
            ["--loglevel", "INFO"],
            ["--loglevel", "DEBUG"],
        ],
    )
    def test_conf_log_level(self, loglevel) -> None:
        parsed_args = _parsed_conf(loglevel)
        assert loglevel[1] in log_levels
        assert parsed_args.loglevel == loglevel[1]

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestCliArgs::test_paths
    @mark.parametrize(
        ("cli", "expected"),
        [([], ["."]), (["a.py", "src/"], ["a.py", "src/"])],
    )
    def test_paths(self, cli, expected) -> None:
        assert _parsed_conf(cli).paths == expected


@mark.cli
class TestGetBanwordsConf:
    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_conf_wordslist
    @mark.parametrize(
        ("cli", "expected"),
        [
            (["--wordslist"], TOML_WORDSLIST),
            (["--wordslist", "word_cli_1"], [*TOML_WORDSLIST, "word_cli_1"]),
            (
                ["--wordslist", "word_cli_1", "word_cli_2"],
                [*TOML_WORDSLIST, "word_cli_1", "word_cli_2"],
            ),
            (
                ["--wordslist", "word_cli_1", "word_cli_2", "word_cli_toml_1"],
                [*TOML_WORDSLIST, "word_cli_1", "word_cli_2"],
            ),
            # commas also separate words, spaces around them are trimmed
            (["-wl", "a, b"], [*TOML_WORDSLIST, "a", "b"]),
            (["-wl", "a,b"], [*TOML_WORDSLIST, "a", "b"]),
            (["-wl", "a,", "b"], [*TOML_WORDSLIST, "a", "b"]),
            (["-wl", "foo bar"], [*TOML_WORDSLIST, "foo bar"]),
            (["-wl", "", " , "], TOML_WORDSLIST),
        ],
    )
    def test_conf_wordslist(self, tmp_path, cli, expected) -> None:
        toml = tmp_path / "pyproject.toml"
        toml.write_text(f"[tool.banwords]\nwordslist = {TOML_WORDSLIST}\n")
        args = _parsed_conf(["--conf", str(toml), *cli])
        assert get_banwords_conf(args).wordslist == expected

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_conf_wordslist_cleaned
    @mark.parametrize(
        ("toml_value", "expected"),
        [
            ('"a, b"', ["a", "b"]),
            ('[" a ", "b,c", ""]', ["a", "b", "c"]),
            ('[",", " "]', []),
        ],
    )
    def test_conf_wordslist_cleaned(self, tmp_path, toml_value, expected) -> None:
        toml = tmp_path / "banwords.toml"
        toml.write_text(f"[tool.banwords]\nwordslist = {toml_value}\n")
        args = _parsed_conf(["--conf", str(toml)])
        assert get_banwords_conf(args).wordslist == expected

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_conf_exclude
    @mark.parametrize(
        ("toml_value", "cli", "expected"),
        [
            # TOML first, then new CLI items, no duplicates
            ('["dist"]', ["-ex", "build", "dist"], ["dist", "build"]),
            # commas also separate items, spaces around them are trimmed
            ("[]", ["-ex", "dist, build"], ["dist", "build"]),
            ("[]", ["-ex", "dist,", "build"], ["dist", "build"]),
            # empty items are dropped
            ("[]", ["-ex", "", " , "], []),
            # a TOML string is one item, not a crash
            ('"dist, build"', [], ["dist", "build"]),
        ],
    )
    def test_conf_exclude(self, tmp_path, toml_value, cli, expected) -> None:
        toml = tmp_path / "banwords.toml"
        toml.write_text(f'[tool.banwords]\nwordslist = ["w"]\nexclude = {toml_value}\n')
        args = _parsed_conf(["--conf", str(toml), *cli])
        assert get_banwords_conf(args).exclude == expected

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_auto_search
    @mark.parametrize(
        ("files", "expected"),
        [
            # pyproject.toml wins when it has [tool.banwords]
            ({"pyproject.toml": "py", "banwords.toml": "bw"}, ["py"]),
            # pyproject.toml without [tool.banwords] falls back to banwords.toml
            ({"pyproject.toml": None, "banwords.toml": "bw"}, ["bw"]),
            ({"banwords.toml": "bw"}, ["bw"]),
            # no conf at all: empty, entry() then exits 2 unless -wl is given
            ({}, []),
        ],
    )
    def test_auto_search(self, tmp_path, monkeypatch, files, expected) -> None:
        for name, word in files.items():
            section = f'[tool.banwords]\nwordslist = ["{word}"]\n' if word else ""
            (tmp_path / name).write_text(f'[project]\nname = "x"\n{section}')
        monkeypatch.chdir(tmp_path)
        assert get_banwords_conf(_parsed_conf([])).wordslist == expected

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_explicit_conf_missing_exits_2
    def test_explicit_conf_missing_exits_2(self, tmp_path) -> None:
        with raises(SystemExit) as exit_info:
            get_banwords_conf(_parsed_conf(["--conf", str(tmp_path / "nope.toml")]))
        assert exit_info.value.code == 2

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_no_conf_warning
    @mark.parametrize(
        ("cli", "warned"),
        [
            # words from -wl make a conf optional: no warning (#84)
            (["-wl", "TODO"], False),
            # no words at all: the warning stays
            ([], True),
            # words that clean to nothing count as no words
            (["-wl", ""], True),
        ],
    )
    def test_no_conf_warning(self, tmp_path, monkeypatch, caplog, cli, warned) -> None:
        monkeypatch.chdir(tmp_path)
        get_banwords_conf(_parsed_conf(cli))
        warnings = [r.message for r in caplog.records if r.levelname == "WARNING"]
        assert any("no [tool.banwords]" in m for m in warnings) == warned
        # without a conf, the exclude warning never shows: only with -l DEBUG (#84)
        assert not any("no exclude" in m for m in warnings)

    # NOTE: uv run pytest src/banwords/tests/test_cli.py::TestGetBanwordsConf::test_conf_without_exclude_warns
    def test_conf_without_exclude_warns(self, tmp_path, monkeypatch, caplog) -> None:
        # a conf that exists but has no exclude keeps the warning (#84)
        (tmp_path / "pyproject.toml").write_text(
            '[tool.banwords]\nwordslist = ["TODO"]\n'
        )
        monkeypatch.chdir(tmp_path)
        get_banwords_conf(_parsed_conf([]))
        warnings = [r.message for r in caplog.records if r.levelname == "WARNING"]
        assert any("no exclude" in m for m in warnings)
