#!/usr/bin/env python3
"""Drop a single oversleeping excuse into /output/entry.txt.

Gate shape: UTF-8, between 1 and 120 characters, never blank.
Everything here is deterministic and drawn from the standard library.
"""

import os
import shutil
import tempfile
from pathlib import Path

PICKET_LINE = (
    "Sorry, my five alarms formed a union, went on strike at dawn, "
    "and left a tiny picket sign on my pillow."
)
MIN_CHARS = 1
MAX_CHARS = 120


def destination() -> Path:
    """Locate the output folder; OUTPUT_DIR redirects a local check."""
    return Path(os.environ.get("OUTPUT_DIR", "/output"))


def empty_folder(folder: Path) -> None:
    """Clear a folder's contents while keeping the folder in place."""
    folder.mkdir(parents=True, exist_ok=True)
    for child in folder.iterdir():
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()


def check_gate(text: str) -> str:
    """Hand the line back only when it satisfies the gate."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS or not text.strip():
        raise ValueError("line falls outside the 1-120 character gate")
    return text


def encoded_line() -> bytes:
    """Return the checked excuse as UTF-8 bytes."""
    return check_gate(PICKET_LINE).encode("utf-8")


def place_entry(folder: Path) -> None:
    """Stage beside the target, fix the mode, then swap into place."""
    empty_folder(folder)
    handle, staging_name = tempfile.mkstemp(dir=folder, prefix=".entry-")
    try:
        with os.fdopen(handle, "wb") as staging:
            staging.write(encoded_line())
        os.chmod(staging_name, 0o644)
        os.replace(staging_name, folder / "entry.txt")
    except BaseException:
        try:
            os.unlink(staging_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    place_entry(destination())


if __name__ == "__main__":
    main()
