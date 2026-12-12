import os
import sys

from banwords import logger
from banwords.cli import cli_args
from banwords.utils import (
    colorize_line,
    get_banwords_conf,
    list_files,
    read_file,
    words_pattern,
)

# a line holding this marker is skipped, whatever comment syntax surrounds it
IGNORE_MARKER = "banwords: ignore"


def entry() -> None:
    args = cli_args().parse_args()
    logger.setLevel(args.loglevel)
    logger.debug(f"CLI: {args.__dict__}")

    toml = get_banwords_conf(args)
    logger.debug(f"banwords conf: {toml.__dict__}")
    if not toml.wordslist:
        # nothing to search for is a config error, not a clean run
        sys.exit(2)
    pattern = words_pattern(toml.wordslist, toml.whole_word, toml.ignore_case)
    paths = [path for path in args.paths if os.path.exists(path)]
    for path in set(args.paths) - set(paths):
        logger.warning(f"{path} not found, skipped")
    files: list[str] = []
    for path in paths or ["."]:
        files += list_files(toml, path)

    if not files:
        logger.warning("no file was found")
        return

    # TODO: do better
    found = False
    for file in files:
        lines = read_file(file)
        if lines:
            for num_line, line in enumerate(lines, 1):
                if IGNORE_MARKER not in line and pattern.search(line):
                    found = True
                    print(
                        colorize_line(f"{file} - l.{num_line} - {line}", pattern),
                        end="",
                    )

    if found:
        sys.exit(1)
