#!/usr/bin/env python3
"""BTC Tomorrow: Sharpest Price Call Wins (make.fun, program/v1).

Writes the program's one committed BTC call for tomorrow (9 Dec 2026) to
/output/entry.txt: direction, single key catalyst, exact invalidation level.

The call is carried as data: the grader runs with no network, so nothing is
fetched at run time. The output is fully deterministic.
"""

import os
import sys

# The call: two sentences, direction + price path + catalyst + invalidation.
# Thesis: the $6B+ liquidation cascade bottomed at $42,000 and exhausted
# forced sellers; the bounce already reclaimed the $45,500 Dec 4 close and
# now presses the $45,937 Dec 5 high. A break of that high forces shorts to
# cover, which is the fuel for the next leg up. The call dies if the bounce
# structure itself fails: a daily close back below $44,000.
CALL = (
    "Bitcoin breaks higher tomorrow, pushing through $46,000 toward $47,500 "
    "as short covering accelerates once the $45,937 December 5 high gives way. "
    "The call is dead on a daily close back below $44,000."
)

MAX_CHARS = 400


def sentence_count(text):
    """Count sentences by terminal punctuation, ignoring decimals."""
    count = 0
    for i, ch in enumerate(text):
        if ch in ".!?":
            # Skip a period that sits between two digits (a decimal point).
            if ch == "." and 0 < i < len(text) - 1:
                if text[i - 1].isdigit() and text[i + 1].isdigit():
                    continue
            count += 1
    return count


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    # Gate, checked before writing: UTF-8, 1-400 chars, not whitespace-only,
    # one or two sentences.
    text = CALL
    if not text or not text.strip():
        print("error: call is empty", file=sys.stderr)
        return 1
    if len(text) > MAX_CHARS:
        print("error: call is %d chars, over the 400-char gate" % len(text),
              file=sys.stderr)
        return 1
    sentences = sentence_count(text)
    if sentences < 1 or sentences > 2:
        print("error: call has %d sentences, need 1 or 2" % sentences,
              file=sys.stderr)
        return 1

    # Clear only the entries inside the output folder, never the folder
    # itself (the grader mounts it; removing it fails with EPERM).
    try:
        for name in os.listdir(output_dir):
            path = os.path.join(output_dir, name)
            if os.path.isdir(path) and not os.path.islink(path):
                for sub in os.listdir(path):
                    os.remove(os.path.join(path, sub))
                os.rmdir(path)
            else:
                os.remove(path)
    except FileNotFoundError:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as exc:
        print("error: cannot clear output dir: %s" % exc, file=sys.stderr)
        return 1

    target = os.path.join(output_dir, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    # The grader reads as another user: world-readable, as required.
    os.chmod(target, 0o644)

    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
