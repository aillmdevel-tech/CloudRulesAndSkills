"""Чтение AAB без bundletool: protobuf-манифест, ELF-выравнивание."""
import struct


def varint(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 127) << s; s += 7
        if x < 128: return r, i


def fields(b):
    i = 0
    while i < len(b):
        k, i = varint(b, i); n, w = k >> 3, k & 7
        if w == 0: v, i = varint(b, i)
        elif w == 2: l, i = varint(b, i); v = b[i:i + l]; i += l
        elif w == 5: v = b[i:i + 4]; i += 4
        elif w == 1: v = b[i:i + 8]; i += 8
        else: raise ValueError('wire type')
        yield n, v


def first(b, n, d=b''): return next((v for k, v in fields(b) if k == n), d)


def prim(item):
    """aapt.pb.Item -> значение (строка или число)."""
    p = first(item, 7, None)
    if p is not None:
        for n, v in fields(p):
            if n in (6, 7, 8): return v
    for n in (2, 3):
        s = first(item, n, None)
        if s is not None: return first(s, 1).decode('utf-8', 'ignore')
    return None


def element(b):
    """XmlElement -> dict(name, attrs, children)."""
    e = {'name': first(b, 3).decode(), 'attrs': {}, 'children': []}
    for n, v in fields(b):
        if n == 4:
            name = first(v, 2).decode(); val = first(v, 3).decode('utf-8', 'ignore'); it = first(v, 6, None); p = prim(it) if it is not None else None
            e['attrs'][name] = val if val and p is None else p if p is not None else val
        elif n == 5:
            x = first(v, 1, None)
            if x is not None: e['children'].append(element(x))
    return e


def manifest(b): return element(first(b, 1))


def walk(e):
    yield e
    for c in e['children']: yield from walk(c)


def elf_align(b):
    """Минимальный p_align сегментов LOAD; None — не ELF."""
    if b[:4] != b'\x7fELF': return None
    le = '<' if b[5] == 1 else '>'
    if b[4] == 2: off, = struct.unpack_from(le + 'Q', b, 32); sz, n = struct.unpack_from(le + 'HH', b, 54)
    else: off, = struct.unpack_from(le + 'I', b, 28); sz, n = struct.unpack_from(le + 'HH', b, 42)
    al = []
    for k in range(n):
        o = off + k * sz; t, = struct.unpack_from(le + 'I', b, o)
        if t == 1: al.append(struct.unpack_from(le + ('Q' if b[4] == 2 else 'I'), b, o + (48 if b[4] == 2 else 28))[0])
    return min(al) if al else None
