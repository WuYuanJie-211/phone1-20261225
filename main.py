"""Phone at 1%: The Funniest Excuse - entry writer.

Assembles the one-line excuse from its spoken beats, checks it against
the competition gate, and writes it out for the judge.
"""

import os
import sys

# The excuse is built from three beats: the warning the phone gave,
# the shutdown it announces, and what it takes down with it.
BEATS = (
    "I warned you twice, ",
    "so I'm dying now and ",
    "taking your unsent rant with me.",
)

MIN_CHARS = 1
MAX_CHARS = 140
EXPECTED_CHARS = 73

PRIMARY_OUTPUT = "/output/entry.txt"
FALLBACK_OUTPUT = "entry.txt"


def assemble(beats):
    """Join the beats into the final sentence, trimming stray space."""
    text = "".join(beats)
    return " ".join(text.split())


def validate(text):
    """Reject anything outside the gate or off the expected length."""
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError("entry length %d outside gate" % len(text))
    if len(text) != EXPECTED_CHARS:
        raise ValueError("entry length %d != %d" % (len(text), EXPECTED_CHARS))
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    # The gate counts characters; keep the payload plain ASCII so the
    # character count and the byte count can never drift apart.
    encoded = text.encode("ascii")
    if len(encoded) != len(text):
        raise ValueError("entry must be plain ASCII")
    if text != text.strip() or "  " in text:
        raise ValueError("entry has stray spacing")
    return text


def write_entry(text):
    """Write the entry, preferring /output, with mode 0644."""
    target = PRIMARY_OUTPUT
    try:
        handle = open(target, "w", encoding="utf-8", newline="")
    except OSError:
        target = FALLBACK_OUTPUT
        handle = open(target, "w", encoding="utf-8", newline="")
    with handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(target, 0o644)
    # Read the file back and confirm the judge will see exactly the
    # validated sentence, byte for byte, before declaring success.
    with open(target, "rb") as check:
        landed = check.read()
    if landed != text.encode("ascii"):
        raise OSError("written entry does not match validated text")
    return target


def main():
    text = validate(assemble(BEATS))
    write_entry(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
