"""The merged configuration of a banwords run."""

from argparse import Namespace

from banwords import logger


def clean_items(items: str | list[str] | None) -> list[str]:
    """Items split at commas, trimmed, empties dropped; a string is one item."""
    if isinstance(items, str):
        items = [items]
    return [
        part.strip() for item in items or [] for part in item.split(",") if part.strip()
    ]


class BanwordsConf:
    """TOML conf merged with CLI args.

    Lists hold the TOML items, then new CLI ones; a flag is on if either sets it.

    Logs an error when no word is found and a warning when no exclude is
    (debug when there is no conf).
    """

    def __init__(self, conf: dict, args: Namespace):
        # dict.fromkeys: TOML first, then new CLI items, no duplicates, order kept
        self.wordslist: list[str] = list(
            dict.fromkeys(
                clean_items(conf.get("wordslist")) + clean_items(args.wordslist)
            )
        )
        if not self.wordslist:
            logger.error("wordslist not found into conf file nor CLI")

        self.exclude: list[str] = list(
            dict.fromkeys(clean_items(conf.get("exclude")) + clean_items(args.exclude))
        )
        self.gitignore: bool = args.gitignore or conf.get("gitignore", False)
        self.whole_word: bool = args.whole_word or conf.get("whole_word", False)
        self.ignore_case: bool = args.ignore_case or conf.get("ignore_case", False)

        if not self.exclude:
            # no conf at all is already reported by get_banwords_conf: only say so with -l DEBUG (#84)
            (logger.debug if not conf else logger.warning)(
                "no exclude found into conf file nor CLI"
            )
