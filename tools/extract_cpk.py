"""Extract the files the mod rebuilds from the dumped CPKs (work/romfs/data000..data006) -> work/x.

  uv run python tools/extract_cpk.py            # default: every *_us.dat (English files)
  uv run python tools/extract_cpk.py REGEX      # only names matching REGEX

Later CPKs override earlier ones (data005 is the update content, data006 holds the extra language files).
The RomFS dump comes from tools/romfs_dump.py (needs your own NSPs and prod.keys).
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpk import CPK  # noqa: E402


def extract(pat, dst='work/x', cpks=None):
    rx = re.compile(pat)
    n = 0
    for c in cpks or ('data000', 'data001', 'data002', 'data003', 'data005', 'data006'):
        p = f'work/romfs/{c}.cpk'
        if not os.path.exists(p):
            continue
        k = CPK(p)
        for name in k.files:
            if not rx.search(name):
                continue
            out = f'{dst}/{name}'
            os.makedirs(os.path.dirname(out), exist_ok=True)
            d = k.read(name)
            assert len(d) == k.files[name][2], (name, len(d), k.files[name])
            open(out, 'wb').write(d)
            n += 1
    return n


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    pat = sys.argv[1] if len(sys.argv) > 1 else r'_us\.dat$'
    print(extract(pat), 'files -> work/x')
