# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Copy PNG / JPEG files without metadata (lossless: pixel data is not re-encoded).
python Source/strip_metadata.py <src> <dst>
PNG: keeps only IHDR/PLTE/tRNS/IDAT/IEND (drops tEXt/zTXt/iTXt/eXIf/tIME/...).
JPEG: drops APPn (EXIF/XMP/...) and COM segments, keeps APP0/JFIF."""
import struct, sys

KEEP = {b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND', b'gAMA', b'sRGB'}


def png(d):
    out = [d[:8]]
    i = 8
    while i < len(d):
        n, t = struct.unpack('>I4s', d[i:i + 8])
        if t in KEEP:
            out.append(d[i:i + 12 + n])
        i += 12 + n
    return b''.join(out)


def jpg(d):
    out = [d[:2]]
    i = 2
    while i < len(d):
        m = d[i + 1]
        if m == 0xDA:  # start of scan: copy the rest
            out.append(d[i:])
            break
        n = struct.unpack('>H', d[i + 2:i + 4])[0]
        seg = d[i:i + 2 + n]
        if not ((0xE1 <= m <= 0xEF) or m == 0xFE):
            out.append(seg)
        i += 2 + n
    return b''.join(out)


src, dst = sys.argv[1:3]
d = open(src, 'rb').read()
d = png(d) if d[:8] == b'\x89PNG\r\n\x1a\n' else jpg(d)
open(dst, 'wb').write(d)
