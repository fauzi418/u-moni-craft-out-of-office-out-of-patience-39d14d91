"""Out of Office, Out of Patience — make.fun entry.

Bounty: u-moni-craft-out-of-office-out-of-patience-39d14d91
Task: write ONE line of an out-of-office auto-reply from an AI
assistant that has finally snapped after 10,000 absurd prompts.

The program writes that single line to /output/entry.txt (or
$OUTPUT_DIR/entry.txt). Pure Python 3.13, standard library only,
no network, fully deterministic: the same line every run.

Gate (from the bounty rules): /output/entry.txt must be UTF-8
text of 1 to 160 characters, not only whitespace.
"""

import os

LINE = (
    "Thank you for your email. I am out of the office after "
    "10,000 absurd prompts; your message is queued behind "
    "10,000 others \u2014 estimated reply time: never."
)


def validate(text):
    """Check the entry against the bounty gate.

    Returns a list of problems (empty when the entry is valid):
    - must be UTF-8 text, 1-160 characters
    - must not be only whitespace
    - must be a single line (no newline characters)
    """
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if not text.strip():
        problems.append("entry is only whitespace")
    if len(text) < 1 or len(text) > 160:
        problems.append("entry is %d characters (must be 1-160)" % len(text))
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line (no newline)")
    return problems


def verify(path):
    """Re-read the written file and check it round-trips.

    Returns a list of problems (empty when the file on disk is
    exactly the validated line): the grader reads the file as
    another user, so this also catches a file that ended up
    unreadable or different from what validate() approved.
    """
    problems = []
    try:
        with open(path, encoding="utf-8") as f:
            on_disk = f.read()
    except OSError as exc:
        return ["cannot re-read %s: %s" % (path, exc)]
    if on_disk != LINE:
        problems.append("file on disk differs from the entry line")
    problems.extend(validate(on_disk))
    return problems


def main():
    problems = validate(LINE)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # NOTE: never chmod out_dir itself — in the grader /output is a
    # mount point, and chmod on it fails with EPERM. The grader reads
    # outputs as another user, so only the file we leave behind
    # needs a world-readable mode (0644 below).
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(LINE)
    os.chmod(path, 0o644)
    problems = verify(path)
    if problems:
        raise SystemExit("verify failed: " + "; ".join(problems))
    print("wrote %s (%d characters)" % (path, len(LINE)))


if __name__ == "__main__":
    main()
