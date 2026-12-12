from argparse import Namespace
from dataclasses import dataclass

from banwords import logger


@dataclass
class BanwordsConf:
    def __init__(self, conf: dict, args: Namespace):
        # dict.fromkeys: TOML first, then new CLI items, no duplicates, order kept
        self.wordslist: list[str] = list(
            dict.fromkeys(conf.get("wordslist", []) + (args.wordslist or []))
        )
        if not self.wordslist:
            logger.error("wordslist not found into conf file nor CLI")

        self.exclude: list[str] = list(
            dict.fromkeys(conf.get("exclude", []) + (args.exclude or []))
        )
        self.gitignore: bool = args.gitignore or conf.get("gitignore", False)
        self.whole_word: bool = args.whole_word or conf.get("whole_word", False)
        self.ignore_case: bool = args.ignore_case or conf.get("ignore_case", False)

        if not self.exclude:
            logger.warning("no exclude found into conf file nor CLI")
