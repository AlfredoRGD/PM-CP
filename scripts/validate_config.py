"""Validate the configuration files among the given paths; print each error with its field."""

import sys
from pathlib import Path

from adopm_store.validate import validate_file


def main(paths: list[str]) -> int:
    failed = False
    for name in paths:
        for error in validate_file(Path(name)):
            print(f"{name}: {error}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
