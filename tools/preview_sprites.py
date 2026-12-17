"""Before/after contact sheets of redrawn sprites -> work/sprite_preview/NN.jpg

  uv run python tools/preview_sprites.py [filter substring of the file path]
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bntx  # noqa: E402
import uvd  # noqa: E402
from dat import Dat  # noqa: E402
from sprite_build import plan  # noqa: E402


def crops(path, keys):
    d = Dat(open(path, 'rb').read())
    out = {}
    imgs = {}
    for un in [n for n in d.names if n.endswith('.uvd')]:
        sp, tx = uvd.parse(d.get(un))
        wn = un[:-4] + '.wtp' if un[:-4] + '.wtp' in d.names else [n for n in d.names if n.endswith('.wtp')][0]
        ts = bntx.find_all(d.get(wn))
        cnt = {}
        for s in sp:
            o = cnt.get(s.name, 0); cnt[s.name] = o + 1
            if (un, s.name, o) not in keys:
                continue
            i = [t[1] for t in tx].index(s.tex)
            t = next((t for t in ts if t.name == tx[i][0]), ts[i])
            if (wn, t.name) not in imgs:
                imgs[(wn, t.name)] = t.decode(d.get(wn))
            a = imgs[(wn, t.name)]
            out[(un, s.name, o)] = a[int(round(s.y)):int(round(s.y + s.h)), int(round(s.x)):int(round(s.x + s.w))]
    return out


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ''
    out = 'work/sprite_preview/' + (flt.replace('/', '_').replace(os.sep, '_') or 'all')
    os.makedirs(out, exist_ok=True)
    tiles = []
    for rel, items in sorted(plan().items()):
        if flt not in rel or not os.path.exists(f'work/out/romfs/{rel}'):
            continue
        keys = {(e['uvd'], e['sprite'], e['occ']) for e, _ in items}
        a = crops(f'work/x/{rel}', keys)
        b = crops(f'work/out/romfs/{rel}', keys)
        seen = set()
        for e, spec in items:
            k = (e['uvd'], e['sprite'], e['occ'])
            if e['hash'] in seen or k not in b:
                continue
            seen.add(e['hash'])
            tiles.append((f"{e['n']} {rel.split('/')[-1][:-7]}", a[k], b[k]))
    W, page, x, y, rowh, k = 1600, None, 0, 0, 0, 0

    def flush():
        nonlocal k
        page.crop((0, 0, W, y + rowh + 30)).save(f'{out}/{k:02d}.jpg', quality=88); k += 1

    for label, a, b in tiles:
        ims = []
        for im in (a, b):
            p = Image.fromarray(im).convert('RGBA')
            if p.width > 760:
                p = p.resize((760, max(1, p.height * 760 // p.width)))
            bg = Image.new('RGBA', p.size, (40, 40, 52, 255)); bg.alpha_composite(p); ims.append(bg.convert('RGB'))
        w = ims[0].width + ims[1].width + 12; h = max(i.height for i in ims)
        if page is None:
            page = Image.new('RGB', (W, 2400), (90, 90, 110)); x = y = rowh = 0
        if x + w > W:
            x = 0; y += rowh + 22; rowh = 0
        if y + h + 22 > 1500:
            flush(); page = Image.new('RGB', (W, 2400), (90, 90, 110)); x = y = rowh = 0
        page.paste(ims[0], (x, y + 18)); page.paste(ims[1], (x + ims[0].width + 6, y + 18))
        ImageDraw.Draw(page).text((x, y + 2), label, fill=(255, 230, 0))
        x += w + 14; rowh = max(rowh, h)
    if page is not None:
        flush()
    print(len(tiles), 'sprites,', k, 'sheets')


if __name__ == '__main__':
    main()
