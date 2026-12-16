"""Configuration history in git (REQ-STO-003)."""

import subprocess
from datetime import date
from pathlib import Path

# Fixed identity so a save never depends on the user's git configuration.
_IDENTITY = ("-c", "user.name=adopm", "-c", "user.email=adopm@localhost")


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *_IDENTITY, *args], cwd=repo, capture_output=True, check=True)


def commit_save(repo: Path, reason: str, day: date) -> None:
    """Record the current configuration as one commit: '<date> <reason>'."""
    _git(repo, "add", "--all")
    _git(repo, "commit", "-q", "-m", f"{day.isoformat()} {reason}")
