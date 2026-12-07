#!/usr/bin/env python3
"""Best One Line of Python — a complete TOTP (RFC 6238) authenticator code
generator in a single line of Python.

Writes the entry to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
Gate: UTF-8 text, 1-500 characters, not only whitespace, a single line.
Stdlib only, deterministic: the same entry every run.

The one-liner itself: paste it into a Python REPL, type your account's
base32 TOTP secret at the prompt, and it prints the current 6-digit code —
the same code Google Authenticator would show. No libraries, no network.
It is the whole of RFC 6238: HMAC-SHA1 of the 30-second counter, dynamic
truncation at the digest's last nibble, top bit masked, mod 10**6.
"""

import ast
import os
import sys

ENTRY = """import hmac,base64,hashlib,time;d=hmac.new(base64.b32decode(input('secret: ')),(int(time.time())//30).to_bytes(8,'big'),hashlib.sha1).digest();print(f"{(int.from_bytes(d[(o:=d[-1]&15):o+4],'big')&0x7fffffff)%10**6:06d}")"""

MAX_CHARS = 500


def validate(text):
    """Return a list of gate failures (empty means the entry passes)."""
    failures = []
    if not (1 <= len(text) <= MAX_CHARS):
        failures.append("length %d outside 1-%d" % (len(text), MAX_CHARS))
    if not text.strip():
        failures.append("only whitespace")
    if "\n" in text or "\r" in text:
        failures.append("not a single line")
    if any(ord(c) < 0x20 and c not in ("\t",) for c in text):
        failures.append("control character present")
    if not any(c.isalpha() for c in text):
        failures.append("no letters")
    try:
        ast.parse(text)
    except SyntaxError as exc:
        failures.append("not valid Python: %s" % exc)
    return failures


def emit(text, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    with open(path, "rb") as f:
        raw = f.read()
    if raw != text.encode("utf-8"):
        raise SystemExit("read-back mismatch: wrote %r, read %r" % (text, raw))
    if len(raw) != len(text.encode("utf-8")):
        raise SystemExit("byte-length mismatch after read-back")
    return path


def main():
    failures = validate(ENTRY)
    if failures:
        print("gate FAILED: " + "; ".join(failures), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = emit(ENTRY, out_dir)
    print("wrote %s (%d chars)" % (path, len(ENTRY)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
