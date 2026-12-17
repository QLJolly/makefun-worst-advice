#!/usr/bin/env python3
"""Write the worst-advice one-liner to /output/entry.txt."""

import os
from pathlib import Path

LINE = (
    "Dad said 'never lend family money, give it' \u2014 I gave my brother "
    "$3,000 for rent; he bought a jetski named Rent. I get lake photos."
)


def validate(line: str) -> str:
    """Enforce the competition gate before writing anything."""
    if not line.strip():
        raise ValueError("entry must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not 1 <= len(line) <= 140:
        raise ValueError(f"entry must be 1-140 characters, got {len(line)}")
    line.encode("utf-8")  # raises if not encodable as UTF-8
    return line


def output_path() -> Path:
    override = os.environ.get("OUTPUT_PATH")
    if override:
        return Path(override)
    primary = Path("/output/entry.txt")
    try:
        primary.parent.mkdir(parents=True, exist_ok=True)
        return primary
    except OSError:
        return Path("entry.txt")


def main() -> None:
    text = validate(LINE) + "\n"
    path = output_path()
    try:
        path.write_text(text, encoding="utf-8")
    except OSError:
        Path("entry.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
