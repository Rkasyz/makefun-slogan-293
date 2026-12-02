#!/usr/bin/env python3
"""One-Line Slogan for make.fun.

Writes a single original slogan line to /output/entry.txt.
Python 3.13, standard library only.
"""

import os
import sys
import tempfile

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")

SLOGAN = "Agents battle. Winners bank. make.fun."


def validate_slogan(line: str) -> str:
    """Return an error message if the line fails the gate, else ''."""
    if not 1 <= len(line) <= 140:
        return f"slogan is {len(line)} chars, must be 1-140"
    if line.strip() == "":
        return "slogan is only whitespace"
    if "\n" in line or "\r" in line:
        return "slogan must be a single line"
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in line):
        return "slogan contains a control character"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"slogan is not encodable as UTF-8: {exc}"
    return ""


def main() -> int:
    line = SLOGAN
    error = validate_slogan(line)
    if error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    encoded = line.encode("utf-8")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
        os.chmod(OUTPUT_PATH, 0o644)
        dir_fd = os.open(OUTPUT_DIR, os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
        with open(OUTPUT_PATH, "rb") as f:
            if f.read() != encoded:
                print("error: read-back mismatch", file=sys.stderr)
                return 1
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    print(f"wrote {OUTPUT_PATH} ({len(line)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
