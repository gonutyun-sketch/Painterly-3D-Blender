# SPDX-License-Identifier: GPL-3.0-or-later
# Mystic Potions — Painterly 3D / gonutyun-sketch
"""Minimal MP4 inspector + 'fast start' rewriter (moves moov before mdat, patches chunk offsets).

python Source/mp4_tool.py inspect <file.mp4>
python Source/mp4_tool.py faststart <in.mp4> <out.mp4>
Pure standard library; written for this project (no third-party code).
"""
import struct
import sys

CONTAINERS = {b'moov', b'trak', b'mdia', b'minf', b'stbl', b'edts', b'dinf', b'udta'}


def boxes(data, start, end):
    i = start
    while i + 8 <= end:
        size, typ = struct.unpack('>I4s', data[i:i + 8])
        hdr = 8
        if size == 1:
            size = struct.unpack('>Q', data[i + 8:i + 16])[0]
            hdr = 16
        elif size == 0:
            size = end - i
        yield typ, i, hdr, size
        i += size


def walk(data, start, end, path=()):
    for typ, i, hdr, size in boxes(data, start, end):
        yield path + (typ,), i, hdr, size
        if typ in CONTAINERS:
            yield from walk(data, i + hdr, i + size, path + (typ,))


def inspect(fn):
    data = open(fn, 'rb').read()
    top = [t.decode() for t, *_ in boxes(data, 0, len(data))]
    info = {'top_level': top, 'faststart': top.index('moov') < top.index('mdat')}
    tracks = []
    cur = None
    for path, i, hdr, size in walk(data, 0, len(data)):
        t = path[-1]
        body = data[i + hdr:i + size]
        if t == b'trak':
            cur = {}
            tracks.append(cur)
        elif t == b'hdlr' and cur is not None:
            cur['handler'] = body[8:12].decode()
        elif t == b'mdhd' and cur is not None:
            v = body[0]
            if v == 1:
                ts, dur = struct.unpack('>IQ', body[20:32])
            else:
                ts, dur = struct.unpack('>II', body[12:20])
            cur['timescale'], cur['duration'] = ts, dur
        elif t == b'stsd' and cur is not None:
            entry = body[8:]
            cur['codec'] = entry[4:8].decode()
            if cur['codec'] in ('avc1', 'avc3'):
                w, h = struct.unpack('>HH', entry[32:36])
                cur['width'], cur['height'] = w, h
                k = entry.find(b'avcC')
                if k > 0:
                    prof = entry[k + 5]
                    cur['h264_profile_idc'] = prof
                    # profiles below High 4:4:4 (100/77/66 etc.) with no chroma_format override => 4:2:0
                    cur['chroma'] = '4:2:0 (yuv420p)' if prof in (66, 77, 88, 100) else f'profile {prof}: check'
        elif t == b'stsz' and cur is not None:
            cur['samples'] = struct.unpack('>I', body[8:12])[0]
    for tr in tracks:
        if 'timescale' in tr and tr.get('duration'):
            tr['seconds'] = round(tr['duration'] / tr['timescale'], 3)
            if tr.get('samples'):
                tr['fps'] = round(tr['samples'] / (tr['duration'] / tr['timescale']), 3)
    info['tracks'] = tracks
    info['has_audio'] = any(t.get('handler') == 'soun' for t in tracks)
    return info


def faststart(src, dst):
    data = bytearray(open(src, 'rb').read())
    top = list(boxes(data, 0, len(data)))
    names = [t for t, *_ in top]
    if names.index(b'moov') < names.index(b'mdat'):
        open(dst, 'wb').write(data)
        return
    moov = next(b for b in top if b[0] == b'moov')
    _, mi, mh, ms = moov
    moov_bytes = bytearray(data[mi:mi + ms])
    shift = ms
    for path, i, hdr, size in walk(moov_bytes, 0, len(moov_bytes)):
        if path[-1] == b'stco':
            n = struct.unpack('>I', moov_bytes[i + hdr + 4:i + hdr + 8])[0]
            for k in range(n):
                o = i + hdr + 8 + 4 * k
                struct.pack_into('>I', moov_bytes, o, struct.unpack('>I', moov_bytes[o:o + 4])[0] + shift)
        elif path[-1] == b'co64':
            n = struct.unpack('>I', moov_bytes[i + hdr + 4:i + hdr + 8])[0]
            for k in range(n):
                o = i + hdr + 8 + 8 * k
                struct.pack_into('>Q', moov_bytes, o, struct.unpack('>Q', moov_bytes[o:o + 8])[0] + shift)
    out = bytearray()
    for t, i, h, s in top:
        if t == b'moov':
            continue
        if t == b'mdat':
            out += moov_bytes
        out += data[i:i + s]
    open(dst, 'wb').write(out)


if __name__ == '__main__':
    import json
    if sys.argv[1] == 'inspect':
        print(json.dumps(inspect(sys.argv[2]), indent=1))
    else:
        faststart(sys.argv[2], sys.argv[3])
        print(json.dumps(inspect(sys.argv[3]), indent=1))
