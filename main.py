"""Emit a single short anecdote to the entry file.

The destination defaults to the platform output directory, with a
working-directory fallback for environments where that location cannot
be used.  An explicit OUTPUT_PATH environment variable takes precedence
over both defaults, which keeps local checks isolated from real output.
"""

import os
import sys
from pathlib import Path


ANECDOTE = (
    "Dad said 'never lend family money, give it' — I gave my brother "
    "$3,000 for rent; he bought a jetski named Rent. I get lake photos."
)
MIN_CHARS = 1
MAX_CHARS = 140


class EntryProblem(ValueError):
    """Raised when the anecdote does not satisfy the entry gate."""


class AnecdoteEntry:
    """A checked one-line entry plus the logic for placing it on disk."""

    def __init__(self, text):
        self.text = text
        self._check()

    def _check(self):
        if not isinstance(self.text, str):
            raise EntryProblem("entry must be text")
        if "\n" in self.text or "\r" in self.text:
            raise EntryProblem("entry must fit on exactly one line")
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in self.text):
            raise EntryProblem("entry must not contain control characters")
        if self.text != self.text.strip():
            raise EntryProblem("entry must not have leading or trailing whitespace")
        if not self.text.strip():
            raise EntryProblem("entry must not be blank")
        size = len(self.text)
        if size < MIN_CHARS or size > MAX_CHARS:
            raise EntryProblem(
                f"entry length {size} is outside {MIN_CHARS}-{MAX_CHARS} characters"
            )
        try:
            self.text.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise EntryProblem("entry is not encodable as UTF-8") from exc

    def payload(self):
        return self.text + "\n"

    def destinations(self):
        override = os.environ.get("OUTPUT_PATH")
        if override:
            return [Path(override)]
        return [Path("/output/entry.txt"), Path("./entry.txt")]

    def store(self):
        data = self.payload()
        last_error = None
        for target in self.destinations():
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(data, encoding="utf-8", newline="\n")
            except OSError as exc:
                last_error = exc
                continue
            return target
        raise OSError(f"no writable destination for entry file: {last_error}")


def run():
    try:
        AnecdoteEntry(ANECDOTE).store()
    except (EntryProblem, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
