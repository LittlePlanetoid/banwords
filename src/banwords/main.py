import logging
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
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    args = cli_args().parse_args()
    logger.setLevel(args.loglevel)
    logger.debug(f"CLI: {args.__dict__}")

    toml = get_banwords_conf(args)
    logger.debug(f"banwords conf: {toml.__dict__}")
    if not toml.wordslist:
        # nothing to search for is a config error, not a clean run
        sys.exit(2)
    pattern = words_pattern(toml.wordslist, toml.whole_word, toml.ignore_case)
    files = list_files(toml)

    if not files:
        logger.warning("no file was found")
        return

    found = False
    for file in files:
        for num_line, line in enumerate(read_file(file), 1):
            if IGNORE_MARKER not in line and pattern.search(line):
                found = True
                # only the line is colorized: a match in the path is not a find
                print(f"{file} - l.{num_line} - {colorize_line(line, pattern)}", end="")

    if found:
        sys.exit(1)
