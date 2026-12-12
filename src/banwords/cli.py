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
        default="pyproject.toml",
        help="tool's conf",
        choices=["pyproject.toml", "banwords.toml"],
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
        "-w",
        "--whole-word",
        action="store_true",
        help="match whole words only: ban does not match banwords",
    )
    parser.add_argument(
        "-i",
        "--ignore-case",
        action="store_true",
        help="match words whatever their case",
    )

    return parser
