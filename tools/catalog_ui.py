"""Catalog every UI sprite of the US files (ui/*_us.dat, uisptex/*_us.dat), compare with the other languages (B2_CMP=es,ko,de,fr,it).

-> work/ui_catalog.json  [{n, file, uvd, sprite, tex, rect, cls, hash}]  (n = stable number, order frozen once written)
-> work/crops/NNNN.png  (US crop), work/sheets/<cls>_NN.png contact sheets with numbers.
cls: diff (pixels differ from the twin: has words), same (identical in the twin), nous (no twin sprite of that name), empty.
"""
import glob
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bntx  # noqa: E402
import uvd  # noqa: E402
from dat import Dat  # noqa: E402

_tex_cache = {}


def textures(path):
    if path not in _tex_cache:
        d = Dat(open(path, 'rb').read())
        out = {}
        for un in [n for n in d.names if n.endswith('.uvd')]:
            sp, tx = uvd.parse(d.get(un))
            wn = un[:-4] + '.wtp'
            if wn not in d.names:
                wn = [n for n in d.names if n.endswith('.wtp')][0]
            wb = d.get(wn)
            ts = bntx.find_all(wb)
            imgs = {}
            for i, (tname, th) in enumerate(tx):
                t = next((t for t in ts if t.name == tname), ts[i] if i < len(ts) else None)
                imgs[th] = (t.name, t.decode(wb))
            out[un] = (sp, imgs)
        _tex_cache.clear()
        _tex_cache[path] = out
    return _tex_cache[path]


def crop(img, s):
    x0, y0 = int(round(s.x)), int(round(s.y))
    x1, y1 = int(round(s.x + s.w)), int(round(s.y + s.h))
    return img[max(0, y0):y1, max(0, x0):x1]


def main():
    os.makedirs('work/crops', exist_ok=True)
    os.makedirs('work/sheets', exist_ok=True)
    old = json.load(open('work/ui_catalog.json', encoding='utf-8')) if os.path.exists('work/ui_catalog.json') else []
    key = {(e['file'], e['uvd'], e['sprite'], e['occ']): e for e in old}
    nxt = max((e['n'] for e in old), default=-1) + 1
    cat = []
    seen_hash = {}
    files = sorted(glob.glob('work/x/ui/*_us.dat') + glob.glob('work/x/uisptex/*_us.dat'))
    for p in files:
        rel = p.replace(os.sep, '/').split('work/x/')[1]
        twins = []; seen_b = {open(p, 'rb').read()}
        for lang in os.environ.get('B2_CMP', 'es,ko,de,fr,it').split(','):
            tp = p[:-7] + f'_{lang}.dat'
            if os.path.exists(tp):
                tb = open(tp, 'rb').read()
                if tb not in seen_b:     # identical files add nothing
                    seen_b.add(tb)
                    twins.append(dict(textures(tp)))
        nsame_files = len(twins) == 0
        us = textures(p)
        for un, (sp, imgs) in us.items():
            esmaps = []
            for es in twins:
                esmap = {}
                if un in es:
                    esp, esimgs = es[un]
                    for s in esp:
                        if s.tex in esimgs:
                            esmap.setdefault(s.name, []).append(crop(esimgs[s.tex][1], s))
                esmaps.append(esmap)
            cnt = {}
            for s in sp:
                if s.tex not in imgs:
                    continue
                occ = cnt.get(s.name, 0); cnt[s.name] = occ + 1
                a = crop(imgs[s.tex][1], s)
                if a.size == 0 or a[..., 3].max() < 16:
                    cls = 'empty'
                else:
                    found = False; cls = 'same'
                    for esmap in esmaps:
                        e = esmap.get(s.name, [])
                        if occ < len(e):
                            found = True
                            b = e[occ]
                            if not (b.shape == a.shape and np.abs(b.astype(int) - a.astype(int)).max() <= 8):
                                cls = 'diff'
                    if not found:
                        cls = 'allsame' if nsame_files else 'nous'
                h = hashlib.md5(a.tobytes() + bytes(str(a.shape), 'ascii')).hexdigest()[:12]
                k = (rel, un, s.name, occ)
                if k in key:
                    n = key[k]['n']
                else:
                    n = nxt; nxt += 1
                e = dict(n=n, file=rel, uvd=un, sprite=s.name, occ=occ, tex=imgs[s.tex][0],
                         rect=[s.x, s.y, s.w, s.h], cls=cls, hash=h, dup=seen_hash.get(h))
                seen_hash.setdefault(h, n)
                cat.append(e)
                if cls != 'empty' and e['dup'] is None:
                    Image.fromarray(a).save(f'work/crops/{n:04d}.png')
        print(rel, len(cat))
    cat.sort(key=lambda e: e['n'])
    json.dump(cat, open('work/ui_catalog.json', 'w', encoding='utf-8'), indent=0)
    sheets(cat)


def sheets(cat, W=1600, maxh=1400):
    font = ImageFont.truetype('arialbd.ttf', 16)
    for cls in ('diff', 'nous', 'allsame', 'same'):
        items = [e for e in cat if e['cls'] == cls and e['dup'] is None]
        page, x, y, rowh, k = None, 0, 0, 0, 0

        def flush():
            nonlocal page, k
            if page is not None:
                page.crop((0, 0, W, y + rowh + 4)).save(f'work/sheets/{cls}_{k:02d}.png'); k += 1

        for e in items:
            im = Image.open(f"work/crops/{e['n']:04d}.png").convert('RGBA')
            if im.width > W - 8:
                im = im.resize((W - 8, max(1, im.height * (W - 8) // im.width)))
            if im.height > 400:
                im = im.resize((max(1, im.width * 400 // im.height), 400))
            if page is None:
                page = Image.new('RGB', (W, maxh + 450), (90, 90, 110)); x = y = rowh = 0
            if x + im.width + 8 > W:
                x = 0; y += rowh + 22; rowh = 0
            if y + im.height + 22 > maxh:
                flush(); page = Image.new('RGB', (W, maxh + 450), (90, 90, 110)); x = y = rowh = 0
            bg = Image.new('RGBA', im.size, (45, 45, 60, 255)); bg.alpha_composite(im)
            page.paste(bg.convert('RGB'), (x, y + 20))
            ImageDraw.Draw(page).text((x, y), str(e['n']), fill=(255, 230, 0), font=font)
            x += max(im.width, 40) + 8; rowh = max(rowh, im.height)
        flush()
        print(cls, len(items), 'unique', k, 'sheets')


if __name__ == '__main__':
    main()
