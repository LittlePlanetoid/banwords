from banwords import logger
from banwords.dataclasses import BanwordsConf

import tomllib
import os

from typing import Optional
from argparse import Namespace
from colorama import Fore, init, Style


init()


def _parse_tomfile(path: str) -> dict:
    try:
        with open(path, "rb") as tfile:
            return tomllib.load(tfile)
    except FileNotFoundError:
        raise FileNotFoundError("conf file was not found")


def get_banwords_conf(args: Namespace) -> BanwordsConf:
    conf = _parse_tomfile(args.conf)
    try:
        return BanwordsConf(conf=conf["tool"]["banwords"], args=args)
    except KeyError:
        logger.error(f"banwords's conf not found into {args.conf}")

    return BanwordsConf(conf={}, args=args)


# TODO: be better for that func
def list_files(
    banwords_conf: BanwordsConf, start_path: str = "."
) -> Optional[list[str]]:
    files_list: list[str] = []
    for root, _, files in os.walk(start_path):
        for file in files:
            full_path = os.path.join(root, file)
            exclude_found = False
            for exclude in banwords_conf.exclude:
                if exclude in full_path:
                    exclude_found = True
            if not exclude_found:
                logger.debug(f"found {full_path}")
                files_list.append(full_path)

    logger.debug(f"{len(files_list)} files found")
    return files_list


def read_file(file: str) -> list[str]:
    """Reads content from a specified file path."""
    try:
        with open(file, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            if len(lines) == 0:
                logger.warning(f"{file} is empty")
        return lines
    except FileNotFoundError:
        print(f"Error: File not found at {file}")
        return []
    except Exception as e:
        print(f"An unexpected error occurred while reading the file: {e}")
        return []


def colorize_line(line: str, occurencies: list[str]) -> str:
    words_found: list = []
    for pos, car in enumerate(line):
        for occurency in occurencies:
            if car == occurency[0] and line[pos : pos + len(occurency)] == occurency:
                words_found.append((pos, pos + len(occurency)))
    logger.debug(words_found)

    if not words_found:
        logger.debug(f"no occurency found for line: {line}")
        return line

    # merge overlapping matches so no character is printed twice (#18)
    merged: list[list[int]] = []
    for beg, end in sorted(words_found):
        if merged and beg <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([beg, end])

    colorized_line, last = "", 0
    for beg, end in merged:
        colorized_line += f"{line[last:beg]}{Fore.RED}{line[beg:end]}{Style.RESET_ALL}"
        last = end
    return colorized_line + line[last:]
