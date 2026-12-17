"""Redraw text sprites in Arabic: ui/*_us.dat, uisptex/*_us.dat -> work/out/romfs/<rel>.

Translations: text/ui/*.json  {"<catalog n>": {"ar": "...", "align": "c", "mixed": [{"box": [x0,y0,x1,y1], "ar": ...}],
"size": 0.94, "face": "deco"}} (+ text/ui_fixups.json, null drops). A translation applies to every sprite with the
same pixels (catalog hash). Sprites named *_deco use the calligraphic face (Aref Ruqaa).
BC1/BC3/RGBA8 textures are re-encoded only where touched; ASTC textures (uisptex cards) are rewritten as BC3.
"""
import glob
import json
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bntx  # noqa: E402
import uvd  # noqa: E402
import wtp  # noqa: E402
from dat import Dat  # noqa: E402

OUT = 'work/out/romfs'
DECO = ('ArefRuqaa', None)


def load():
    A = {}
    for f in sorted(glob.glob('text/ui/*.json')):
        for k, v in json.load(open(f, encoding='utf-8')).items():
            A[int(k)] = v
    if os.path.exists('text/ui_fixups.json'):
        for k, v in json.load(open('text/ui_fixups.json', encoding='utf-8')).items():
            if v is None:
                A.pop(int(k), None)
            else:
                A[int(k)] = {**A.get(int(k), {}), **v}
    return {k: v for k, v in A.items() if v.get('ar') or v.get('mixed')}


def plan():
    cat = json.load(open('work/ui_catalog.json', encoding='utf-8'))
    A = load()
    by_n = {e['n']: e for e in cat}
    by_hash = {by_n[n]['hash']: spec for n, spec in A.items() if n in by_n}
    files = {}
    for e in cat:
        if e['hash'] in by_hash:
            files.setdefault(e['file'], []).append((e, by_hash[e['hash']]))
    return files


def to_bc3(buf, t, img):
    """rewrite a single-texture BNTX (any format) as BC3 of the same size"""
    b = bytearray(buf)
    struct.pack_into('<I', b, t.bi + 0x1c, 0x1c01)   # BC3_UNORM
    struct.pack_into('<I', b, t.bi + 0x50, wtp.gob_layout(t.w, t.h)[4])
    return wtp.make(bytes(b), img, check_fmt=False)


def build_file(rel, items):
    import sprite_art as sa
    d = Dat(open(f'work/x/{rel}', 'rb').read())
    texs = {}     # texture hash -> [wtp name, Tex, image, touched]
    sprites = {}  # (uvd, sprite name, occ) -> Sprite
    for un in [n for n in d.names if n.endswith('.uvd')]:
        sp, tx = uvd.parse(d.get(un))
        wn = un[:-4] + '.wtp' if un[:-4] + '.wtp' in d.names else [n for n in d.names if n.endswith('.wtp')][0]
        ts = bntx.find_all(d.get(wn))
        for i, (tname, th) in enumerate(tx):
            if th not in texs:
                t = next((t for t in ts if t.name == tname), ts[i] if i < len(ts) else None)
                texs[th] = [wn, t, None, None]
        cnt = {}
        for s in sp:
            o = cnt.get(s.name, 0); cnt[s.name] = o + 1
            sprites[(un, s.name, o)] = s
    done = 0
    for e, spec in items:
        s = sprites[(e['uvd'], e['sprite'], e['occ'])]
        T = texs[s.tex]
        if T[2] is None:
            T[2] = T[1].decode(d.get(T[0])).copy()
            T[3] = np.zeros(T[2].shape[:2], bool)
        img = T[2]
        x0, y0 = int(round(s.x)), int(round(s.y))
        x1, y1 = int(round(s.x + s.w)), int(round(s.y + s.h))
        crop = img[y0:y1, x0:x1].copy()
        face = DECO if e['sprite'].endswith('_deco') or spec.get('face') == 'deco' else sa.FACE
        size = spec.get('size', 0.94 if face == sa.FACE else 1.0)
        if spec.get('mixed'):
            new = sa.draw_mixed(crop, spec['mixed'], face=face, size=size)
        else:
            st = sa.Style(crop)
            new, _ = sa.compose(spec['ar'], x1 - x0, y1 - y0, st, spec.get('align', 'c'), face=face, size=size)
            new = np.where(new[..., 3:] > 0, new, 0).astype(np.uint8)
        img[y0:y1, x0:x1] = new
        T[3][y0:y1, x0:x1] = True
        done += 1
    rep = {}
    by_wtp = {}
    for th, (wn, t, img, touched) in texs.items():
        if img is not None:
            by_wtp.setdefault(wn, []).append((t, img, touched))
    for wn, lst in by_wtp.items():
        buf = bytearray(d.get(wn))
        for t, img, touched in lst:
            if t.f[0] == 'ASTC':
                assert len(lst) == 1 and len(bntx.find_all(bytes(buf))) == 1, (rel, wn)
                buf = bytearray(to_bc3(bytes(buf), t, img))
                an = wn[:-4] + '.wta'
                rep[an] = wtp.patch_wta(d.get(an), len(buf))
            else:
                sa.write_texture(buf, t, img, touched)
        rep[wn] = wtp.pad16(bytes(buf)) if len(buf) != len(d.get(wn)) else bytes(buf)
    out = d.build(rep)
    dst = f'{OUT}/{rel}'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(out)
    return rel, done


def build_all():
    files = plan()
    n = 0
    with ProcessPoolExecutor() as ex:
        for rel, k in ex.map(build_file, files.keys(), files.values()):
            n += k
    print(f'sprites: {n} redrawn in {len(files)} files')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    build_all()
