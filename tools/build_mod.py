"""Build the Arabic mod (Bayonetta 2).

  uv run python tools/build_mod.py [text] [pack]        (default: text pack)

text: text/ar_*.json (+ text/fixups.json) -> every MCD-carrying DAT in work/occ.json -> work/out/romfs/<path>.dat
pack: work/out/romfs/**.dat packed into a copy of the game's data005.cpk -> dist/iTzFaisal-Arabic/romfs/data005.cpk
      (local test build: that CPK still holds original game files, never publish it as is - see AGENTS.md)
"""
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = 'work/out/romfs'
MOD = 'dist/iTzFaisal-Arabic/romfs'


def load_translation():
    """{english paragraph text: arabic}; fixups applied ({"replace": [[a, b]], "id": {id: text}})"""
    en = json.load(open('text/en.json', encoding='utf-8'))
    ar = {}
    for p in sorted(glob.glob('text/ar_*.json')):
        ar.update(json.load(open(p, encoding='utf-8')))
    fx = json.load(open('text/fixups.json', encoding='utf-8')) if os.path.exists('text/fixups.json') else {}
    for k, v in list(ar.items()):
        for a, b in fx.get('replace', []):
            v = v.replace(a, b)
        ar[k] = v
    ar.update(fx.get('id', {}))
    tr = {}
    for k, v in ar.items():
        if k in en and v and v != en[k]:
            tr[en[k]] = v
    return tr


_tr = None


def one(p):
    global _tr
    import mcd_build
    if _tr is None:
        _tr = load_translation()
    r = mcd_build.build(open(p, 'rb').read(), _tr, rep := {})
    if not r:
        return p, None
    rel = p.replace(os.sep, '/').split('work/x/')[1]
    dst = f'{OUT}/{rel}'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(r[0])
    return p, rep


def text():
    occ = json.load(open('work/occ.json', encoding='utf-8'))
    files = sorted({o[0] for o in occ})
    n = 0
    with ProcessPoolExecutor() as ex:
        for p, rep in ex.map(one, files):
            if rep:
                n += 1
                if rep['texture'][0] * rep['texture'][1] >= 2048 * 2048:
                    print('large atlas', p, rep)
    print(f'text: {n}/{len(files)} DATs rebuilt')


def pack():
    import cpk_build
    new = {}
    for p in glob.glob(f'{OUT}/**/*.dat', recursive=True):
        rel = p.replace(os.sep, '/').split('romfs/')[1]
        b = open(p, 'rb').read()
        new[rel] = (b, len(b))
    dst = f'{MOD}/data005.cpk'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    n = cpk_build.build('work/romfs/data005.cpk', dst, new)
    print(f'pack: {dst} ({n} files, {len(new)} ours, {os.path.getsize(dst) >> 20} MiB)')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    steps = sys.argv[1:] or ['text', 'pack']
    if 'text' in steps:
        import shutil
        shutil.rmtree(OUT, ignore_errors=True)
        text()
    if 'pack' in steps:
        pack()
