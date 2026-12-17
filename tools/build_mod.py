"""Build the Arabic mod (Bayonetta 2).

  uv run python tools/build_mod.py [text] [sprites] [pack] [release]        (default: text sprites pack)

text: text/ar_*.json (+ text/fixups.json) -> every MCD-carrying DAT in work/occ.json -> work/out/romfs/<path>.dat
sprites: text/ui/*.json (+ text/ui_fixups.json) -> redrawn UI sprites (ui/*_us.dat, uisptex/*_us.dat)
pack: work/out/romfs/**.dat -> dist/iTzFaisal-Arabic/romfs/data005.cpk, a patch-layer CPK holding ONLY our files
      (the game falls back to its base CPKs for everything else); work/mod/... = original data005 + ours for tests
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
    """dist: data005.cpk holding ONLY our files (a patch layer over the base CPKs: no other game files).
    work/mod: test copy = original data005.cpk + our files (what the Eden test harness deploys)."""
    import cpk_build
    new = {}
    for p in glob.glob(f'{OUT}/**/*.dat', recursive=True):
        rel = p.replace(os.sep, '/').split('romfs/')[1]
        b = open(p, 'rb').read()
        new[rel] = (b, len(b))
    dst = f'{MOD}/data005.cpk'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    n = cpk_build.build('work/romfs/data005.cpk', dst, new, keep_old=False)
    print(f'pack: {dst} ({n} files, {os.path.getsize(dst) >> 20} MiB, ours only)')
    tst = 'work/mod/iTzFaisal-Arabic/romfs/data005.cpk'
    os.makedirs(os.path.dirname(tst), exist_ok=True)
    cpk_build.build('work/romfs/data005.cpk', tst, new, keep_old=True)
    print(f'pack: {tst} (test copy: original data005 + ours)')


def release():
    """zip for the GitHub release: iTzFaisal-Arabic/ (romfs/data005.cpk only) + README + licenses + .sha256"""
    import glob
    import hashlib
    import zipfile
    dst = 'dist/iTzFaisal-Arabic.zip'
    items = []
    for p in sorted(glob.glob('dist/iTzFaisal-Arabic/**/*', recursive=True)):
        if os.path.isfile(p):
            items.append((p, p.split('dist/', 1)[1].replace(os.sep, '/')))
    for p in ['README.md', 'LICENSE'] + sorted(glob.glob('LICENSES/*') + glob.glob('fonts/*OFL*')):
        if os.path.isfile(p):
            items.append((p, 'licenses/' + os.path.basename(p)))
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p, arc in items:
            z.write(p, arc)
    h = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
    open(dst + '.sha256', 'w').write(f'{h}  {os.path.basename(dst)}\n')
    print(f'release: {dst} ({len(items)} files, {os.path.getsize(dst) >> 20} MiB, sha256 {h[:16]}...)')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    steps = sys.argv[1:] or ['text', 'sprites', 'pack']
    if 'text' in steps:
        import shutil
        shutil.rmtree(OUT, ignore_errors=True)
        text()
    if 'sprites' in steps:
        import sprite_build
        sprite_build.build_all()
    if 'pack' in steps:
        pack()
    if 'release' in steps:
        release()
