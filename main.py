#!/usr/bin/env python3
"""The Router's Alibi -- make.fun text entry.

Writes one funny line, spoken in the voice of a WiFi router explaining
why it dropped the connection at exactly the wrong moment, to
/output/entry.txt (or $OUTPUT_DIR/entry.txt when that is set).

The line: the router is an overworked employee. It did not drop the
job interview because of a fault; it dropped it because 47 screaming
browser tabs pushed it over the edge and it needed one quiet minute
alone. The twist lands in the last words: the router is the one who
needed the break, not the human.
"""

import os
from pathlib import Path

ENTRY = (
    "I dropped your job interview at 9:03 because your 47 open tabs "
    "were screaming and I needed one quiet minute alone."
)


def output_dir() -> Path:
    """Where entry.txt goes: $OUTPUT_DIR, else /output, else ./output."""
    env_dir = os.environ.get("OUTPUT_DIR")
    if env_dir:
        return Path(env_dir)
    if Path("/output").is_dir():
        return Path("/output")
    return Path(__file__).resolve().parent / "output"


def main() -> int:
    # Fail loudly rather than ship an entry the gate would refuse.
    if not 1 <= len(ENTRY) <= 140:
        raise SystemExit(f"entry is {len(ENTRY)} chars, must be 1-140")
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.txt").write_text(ENTRY, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
