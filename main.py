#!/usr/bin/env python3
"""Ship the v2 news poster for Friday 4 December 2026.

Reads ``image.png`` sitting next to this script, checks that it is a
whole, valid PNG of exactly 1024x1024 pixels and at most 1 MiB, then
copies its bytes unchanged to ``entry.png`` inside the output
directory (``MAKEFUN_OUTPUT_DIR`` when set, else ``/output``).

Standard library only, so it runs in the grader's fresh container
with no network and a read-only repository. Running it twice writes
the same bytes both times.

Exit 0 when the copy lands, exit 1 with a message on stderr when
any check fails.
"""

import hashlib
import os
import struct
import sys
import zlib

WANT_W = 1024
WANT_H = 1024
MAX_BYTES = 1048576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    """Report the failure and stop with exit code 1."""
    print("error: " + msg, file=sys.stderr)
    raise SystemExit(1)


def check_magic(blob):
    if blob[: len(PNG_MAGIC)] != PNG_MAGIC:
        fail("image.png is not a PNG file (bad signature)")


def check_bytes(blob):
    if len(blob) > MAX_BYTES:
        fail("image.png is %d bytes, over the 1048576 byte limit"
             % len(blob))


def read_dimensions(blob):
    """Walk the PNG chunks, verify every CRC, return (width, height).

    Refuses a file whose first chunk is not IHDR, whose IHDR is not
    13 bytes, whose bit depth is not 8, whose colour type is not RGB
    or RGBA, that has trailing data after IEND, or that lacks IEND.
    """
    pos = len(PNG_MAGIC)
    first = True
    closed = False
    width = height = None
    while pos < len(blob):
        if closed:
            fail("trailing data after IEND chunk")
        if pos + 8 > len(blob):
            fail("truncated chunk header at offset %d" % pos)
        size = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        start = pos + 8
        end = start + size
        tail = end + 4
        if tail > len(blob):
            fail("truncated chunk %r at offset %d" % (kind, pos))
        want_crc = struct.unpack(">I", blob[end:tail])[0]
        got_crc = zlib.crc32(kind + blob[start:end]) & 0xFFFFFFFF
        if want_crc != got_crc:
            fail("CRC mismatch in chunk %r" % kind)
        if first and kind != b"IHDR":
            fail("first chunk is %r, expected IHDR" % kind)
        first = False
        if kind == b"IHDR":
            if size != 13:
                fail("IHDR payload is %d bytes, expected 13" % size)
            width, height = struct.unpack(">II", blob[start:start + 8])
            if blob[start + 8] != 8:
                fail("bit depth is %d, expected 8" % blob[start + 8])
            if blob[start + 9] not in (2, 6):
                fail("colour type is %d, expected 2 or 6"
                     % blob[start + 9])
        if kind == b"IEND":
            closed = True
            if tail != len(blob):
                fail("IEND is not the final chunk")
        pos = tail
    if width is None:
        fail("no IHDR chunk found")
    if not closed:
        fail("no IEND chunk found")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "image.png")
    try:
        with open(src, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        fail("cannot read image.png: %s" % exc)

    check_bytes(blob)
    check_magic(blob)
    width, height = read_dimensions(blob)
    if (width, height) != (WANT_W, WANT_H):
        fail("image is %dx%d, expected %dx%d"
             % (width, height, WANT_W, WANT_H))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory: %s" % exc)
    target = os.path.join(out_dir, "entry.png")
    try:
        with open(target, "wb") as handle:
            handle.write(blob)
    except OSError as exc:
        fail("cannot write entry.png: %s" % exc)
    try:
        with open(target, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("cannot read back entry.png: %s" % exc)
    if written != blob:
        fail("entry.png on disk differs from image.png")

    print("entry.png written (%d bytes, %dx%d, sha256 %s)"
          % (len(blob), width, height,
             hashlib.sha256(blob).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
