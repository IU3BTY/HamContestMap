#!/usr/bin/env python3
"""v1.2.4: crea rsrc_windows_amd64.syso con l'icona del programma (web/icon.png) per HamContestMap.exe.

Go include da solo i file *_windows_amd64.syso quando compila per Windows a 64 bit:
basta lanciare questo script una volta (serve Pillow) e poi il solito go build.

    python3 tools/make_icon_syso.py            (dalla cartella del progetto)
"""
import io
import os
import struct
import sys

from PIL import Image

SIZES = (16, 20, 24, 32, 40, 48, 64, 128, 256)
RT_ICON, RT_GROUP_ICON = 3, 14
LANG = 0x0409


def icon_images(png):
    src = Image.open(png).convert("RGBA")
    out = []
    for s in SIZES:
        b = io.BytesIO()
        src.resize((s, s), Image.LANCZOS).save(b, "PNG")
        out.append((s, b.getvalue()))
    return out


def build(png, dst):
    imgs = icon_images(png)
    group = struct.pack("<HHH", 0, 1, len(imgs))
    for i, (s, data) in enumerate(imgs, 1):
        w = 0 if s >= 256 else s
        group += struct.pack("<BBBBHHIH", w, w, 0, 0, 1, 32, len(data), i)
    # risorse: (tipo, id, dati)
    res = [(RT_ICON, i, d) for i, (_, d) in enumerate(imgs, 1)] + [(RT_GROUP_ICON, 1, group)]
    types = sorted({t for t, _, _ in res})

    def dirhdr(n):
        return struct.pack("<IIHHHH", 0, 0, 0, 0, 0, n)

    # layout: radice, directory dei tipi, directory delle lingue, voci dati, dati
    root_sz = 16 + 8 * len(types)
    tdirs = {t: [r for r in res if r[0] == t] for t in types}
    off = root_sz
    tdir_off = {}
    for t in types:
        tdir_off[t] = off
        off += 16 + 8 * len(tdirs[t])
    ldir_off = {}
    for r in res:
        ldir_off[(r[0], r[1])] = off
        off += 16 + 8
    dent_off = {}
    for r in res:
        dent_off[(r[0], r[1])] = off
        off += 16
    data_off = {}
    for r in res:
        off = (off + 7) & ~7
        data_off[(r[0], r[1])] = off
        off += len(r[2])
    total = (off + 7) & ~7

    buf = bytearray(total)
    buf[0:16] = dirhdr(len(types))
    p = 16
    for t in types:
        buf[p:p + 8] = struct.pack("<II", t, 0x80000000 | tdir_off[t]); p += 8
    for t in types:
        p = tdir_off[t]
        buf[p:p + 16] = dirhdr(len(tdirs[t])); p += 16
        for _, i, _ in tdirs[t]:
            buf[p:p + 8] = struct.pack("<II", i, 0x80000000 | ldir_off[(t, i)]); p += 8
    relocs = []
    for t, i, d in res:
        p = ldir_off[(t, i)]
        buf[p:p + 16] = dirhdr(1)
        buf[p + 16:p + 24] = struct.pack("<II", LANG, dent_off[(t, i)])
        p = dent_off[(t, i)]
        buf[p:p + 16] = struct.pack("<IIII", data_off[(t, i)], len(d), 0, 0)
        relocs.append(p)   # l'indirizzo dei dati e' relativo all'immagine: il linker lo corregge
        q = data_off[(t, i)]
        buf[q:q + len(d)] = d

    # oggetto COFF AMD64 con una sezione .rsrc, rilocazioni ADDR32NB e il simbolo della sezione
    raw_ptr = 20 + 40
    rel_ptr = raw_ptr + len(buf)
    sym_ptr = rel_ptr + 10 * len(relocs)
    out = struct.pack("<HHIIIHH", 0x8664, 1, 0, sym_ptr, 1, 0, 0)
    out += struct.pack("<8sIIIIIIHHI", b".rsrc", 0, 0, len(buf), raw_ptr, rel_ptr, 0, len(relocs), 0, 0x40000040)
    out += bytes(buf)
    for r in relocs:
        out += struct.pack("<IIH", r, 0, 3)   # IMAGE_REL_AMD64_ADDR32NB
    out += struct.pack("<8sIhHBB", b".rsrc", 0, 1, 0, 3, 0)
    out += struct.pack("<I", 4)
    with open(dst, "wb") as f:
        f.write(out)
    print(dst, len(out), "byte,", len(imgs), "immagini")


if __name__ == "__main__":
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "web", "icon.png"),
          sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "rsrc_windows_amd64.syso"))
