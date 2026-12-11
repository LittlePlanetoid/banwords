from pytest import mark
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
        ],
    )
    def test_conf_wordslist(self, tmp_path, cli, expected) -> None:
        toml = tmp_path / "pyproject.toml"
        toml.write_text(f"[tool.banwords]\nwordslist = {TOML_WORDSLIST}\n")
        args = _parsed_conf(cli)
        # --conf only accepts fixed names, point it at the fixture
        args.conf = str(toml)
        assert get_banwords_conf(args).wordslist == expected
