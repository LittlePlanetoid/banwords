from argparse import ArgumentParser, ArgumentDefaultsHelpFormatter
from logging import INFO, DEBUG, _levelToName


log_levels: list[str] = [_levelToName[INFO], _levelToName[DEBUG]]


def cli_args() -> ArgumentParser:

    parser = ArgumentParser(
        prog="banwords CLI", formatter_class=ArgumentDefaultsHelpFormatter
    )

    parser.add_argument(
        "-c",
        "--conf",
        help="TOML conf path; if not given, pyproject.toml with [tool.banwords], "
        "else banwords.toml",
    )
    parser.add_argument(
        "-l",
        "--loglevel",
        choices=log_levels,
        default=_levelToName[INFO],
        help="lvl your logs",
    )
    parser.add_argument(
        "-wl",
        "--wordslist",
        nargs="*",
        help="wordslist to search",
    )
    parser.add_argument(
        "-ex",
        "--exclude",
        nargs="*",
        help="paths to skip, matched on whole folder or file names",
    )

    parser.add_argument(
        "-gi",
        "--gitignore",
        action="store_true",
        help="list files with git, skipping what .gitignore ignores",
    )

    return parser
