"""`adopm` command line (REQ-PY-011/012)."""

import argparse
import sys
from pathlib import Path

from adopm_store.validate import validate_file

FOLDERS = ("tenants", "projects", "plans", "audit")
# Only files that are valid while empty. The dictionary and the links need a pair kind and a
# project, so the features that own them create those (SPEC-PY-2 §9, Alfred's decision).
EMPTY_FILES = {
    "fieldmap.yaml": "fields: []\npriority: []\ntypes: []\n",
    "pending.yaml": "manualJira: []\n",
}


def init(target: Path) -> int:
    if target.exists() and any(target.iterdir()):
        print(f"{target} no está vacía: no se ha cambiado nada", file=sys.stderr)
        return 1
    target.mkdir(parents=True, exist_ok=True)
    for folder in FOLDERS:
        (target / folder).mkdir()
        (target / folder / ".gitkeep").touch()
    for name, content in EMPTY_FILES.items():
        (target / name).write_text(content)
    errors = [e for name in EMPTY_FILES for e in validate_file(target / name)]
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="adopm")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="crear la carpeta de trabajo").add_argument("folder")
    args = parser.parse_args(argv)
    return init(Path(args.folder))


if __name__ == "__main__":
    sys.exit(main())
