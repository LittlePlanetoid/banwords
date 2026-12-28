"""Conf loading, file listing, file reading and match colouring."""

from banwords import logger
from banwords.conf import BanwordsConf, clean_items

import tomllib
import os
import re
import subprocess
import sys
from pathlib import PurePath

from typing import Optional
from argparse import Namespace
from colorama import Fore, init, Style


init()


CONF_FILES: list[str] = ["pyproject.toml", "banwords.toml"]


def _read_conf(path: str) -> Optional[dict]:
    """The [tool.banwords] table of a TOML file, None if file or table is missing."""
    try:
        with open(path, "rb") as tfile:
            return tomllib.load(tfile).get("tool", {}).get("banwords")
    except FileNotFoundError:
        return None


def get_banwords_conf(args: Namespace) -> BanwordsConf:
    """Reads --conf if given, else the first of CONF_FILES with [tool.banwords]."""
    paths = [args.conf] if args.conf else CONF_FILES
    for path in paths:
        conf = _read_conf(path)
        if conf is not None:
            logger.debug(f"conf read from {path}")
            return BanwordsConf(conf=conf, args=args)

    msg = f"no [tool.banwords] found in {' nor '.join(paths)}"
    if args.conf:
        # a conf asked for explicitly must exist; without one, CLI args may suffice
        logger.error(msg)
        sys.exit(2)
    # words from -wl make a conf optional: only say so with -l DEBUG (#84)
    (logger.debug if clean_items(args.wordslist) else logger.warning)(msg)
    return BanwordsConf(conf={}, args=args)


def _is_excluded(path: str, excludes: list[str]) -> bool:
    """True if an exclude's whole path parts appear in path: `dist` skips
    `dist/c.py` but not `distance.py` (#21)."""
    parts = PurePath(path).parts
    for exclude in excludes:
        ex = PurePath(exclude).parts
        # empty exclude has no parts and would match every path
        if ex and any(
            parts[i : i + len(ex)] == ex for i in range(len(parts) - len(ex) + 1)
        ):
            return True
    return False


def _git_files(start_path: str) -> Optional[list[str]]:
    """Tracked and untracked files git does not ignore, None outside a git repo."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=start_path,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except OSError, subprocess.CalledProcessError:
        return None
    return [f for f in out.split("\0") if f]


def list_files(banwords_conf: BanwordsConf, start_path: str = ".") -> list[str]:
    """Files to scan under start_path, or start_path itself if it is a file.

    Excludes and `.git/` are skipped; with gitignore, git lists the files.
    """
    if os.path.isfile(start_path):
        # a file named explicitly (e.g. by pre-commit) is scanned unless excluded;
        # excludes match paths relative to the cwd
        excluded = _is_excluded(os.path.relpath(start_path), banwords_conf.exclude)
        return [] if excluded else [start_path]
    if banwords_conf.gitignore:
        git_files = _git_files(start_path)
        if git_files is None:
            logger.warning("not a git repo or git not found: .gitignore not used")
        else:
            # isfile drops tracked files deleted from disk, and submodules
            return [
                os.path.join(start_path, f)
                for f in git_files
                # excludes match paths relative to the cwd, not to start_path
                if not _is_excluded(
                    os.path.relpath(os.path.join(start_path, f)), banwords_conf.exclude
                )
                and os.path.isfile(os.path.join(start_path, f))
            ]

    files_list: list[str] = []
    for root, dirs, files in os.walk(start_path):
        # excludes match paths relative to the cwd, not to start_path
        rel_root = os.path.relpath(root)
        # prune excluded dirs so os.walk never enters them
        # .git/ is always pruned, at any depth, like git itself does (#49)
        dirs[:] = [
            d
            for d in dirs
            if d != ".git"
            and not _is_excluded(os.path.join(rel_root, d), banwords_conf.exclude)
        ]
        for file in files:
            if _is_excluded(os.path.join(rel_root, file), banwords_conf.exclude):
                continue
            full_path = os.path.join(root, file)
            logger.debug(f"found {full_path}")
            files_list.append(full_path)

    logger.debug(f"{len(files_list)} files found")
    return files_list


def _is_binary(file: str) -> bool:
    """True if the file has a NUL byte in its first 8000 bytes, the same test as git."""
    with open(file, "rb") as f:
        return b"\0" in f.read(8000)


def read_file(file: str) -> list[str]:
    """Reads content from a specified file path, [] for a binary file."""
    try:
        if _is_binary(file):
            logger.debug(f"{file} is binary, skipped")
            return []
        with open(file, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            if len(lines) == 0:
                logger.warning(f"{file} is empty")
        return lines
    except FileNotFoundError:
        logger.error(f"file not found at {file}")
        return []
    except Exception as e:
        logger.error(f"unexpected error while reading {file}: {e}")
        return []


def words_pattern(
    words: list[str], whole_word: bool = False, ignore_case: bool = False
) -> re.Pattern:
    """One regex for all words; group 1 is a match, found at every position."""
    # longest first, so at one position the longest word wins
    alts = "|".join(
        re.escape(w) for w in sorted({w for w in words if w}, key=len, reverse=True)
    )
    if whole_word:
        # \w-boundaries, unlike \b, also work for words like "#todo"
        alts = rf"(?<!\w)(?:{alts})(?!\w)"
    # lookahead: zero-width, so overlapping matches (ab, bc in abc) are all found
    # (?!) never matches: no non-empty word means no match
    return re.compile(f"(?=({alts or '(?!)'}))", re.IGNORECASE if ignore_case else 0)


def colorize_line(line: str, pattern: re.Pattern) -> str:
    """The line with every match of pattern in red, overlapping matches merged."""
    words_found = [(m.start(1), m.end(1)) for m in pattern.finditer(line)]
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
