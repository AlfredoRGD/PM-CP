"""Atomic save of configuration files (REQ-STO-002)."""

import os
import tempfile
from pathlib import Path


def write_atomic(path: Path, text: str) -> None:
    # Temp file in the same directory so the rename stays on one filesystem.
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(text)
        os.replace(temp, path)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise
