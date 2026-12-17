"""Extract the English MCD text of every *_us.dat into text/en.json.

Ids: '<dat stem>/<message event name>' (+ '#<paragraph>' when a message's paragraphs differ).
Identical English text shares the first id. Every occurrence goes to work/occ.json.

Tokens in the text:
  newline          line break (one MCD line per text line)
  ' '              0x8001 space (width chosen per font at build time)
  {b:N}            0x8003 N  button icon
  {xHHHH:N}        other 0x80xx control code with its argument
Kerning is dropped (rebuilt at build time).
"""
import sys, os, glob, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dat import Dat
import mcd

SKIP_FONTS = {0, 10, 11, 17, 18, 19, 27, 28, 29}  # system (0) / CJK fonts: never translated. 23 = big title font (chapter titles)


def sources():
    out = []
    for p in sorted(glob.glob('work/x/**/*_us.dat', recursive=True), key=lambda s: s.replace('\\', '/').lower()):
        d = Dat(open(p, 'rb').read())
        for nm in d.names:
            if nm.endswith('.mcd'):
                out.append((p.replace('\\', '/'), nm))
    return out


def decode_line(m, units):
    """-> (text, set of fonts) ; text None if it contains glyphs we cannot represent"""
    s = []; fonts = collections.Counter(); i = 0; ok = True
    while i < len(units):
        c = units[i]
        if c == 0x8000:
            break
        a = units[i + 1]
        if c == 0x8001:
            s.append(' ')
        elif c == 0x8003:
            s.append('{b:%d}' % a)
        elif c >= 0x8000:
            s.append('{x%04x:%d}' % (c, a))
        else:
            f, ch, g = m.symbols[c]
            fonts[f] += 1
            if ch in (0x7b, 0x7d):
                ok = False
            s.append(chr(ch))
        i += 2
    return ''.join(s), fonts, ok


def para_text(m, pa):
    lines = []; fonts = collections.Counter(); ok = True
    for l in pa.lines:
        t, f, o = decode_line(m, l.units)
        lines.append(t); fonts.update(f); ok &= o
    return '\n'.join(lines), fonts, ok


def wanted(text, fonts):
    if not re.search('[A-Za-z]', text):
        return False
    if fonts and set(fonts) <= SKIP_FONTS:
        return False
    if any(0x3000 <= ord(c) <= 0xffef for c in text):
        return False
    return True


def main():
    # Existing en.json ids are kept forever (translations are keyed by id): texts already there keep their id, new
    # texts are appended at the end (e.g. when a font is added to the extraction later).
    en = json.load(open('text/en.json', encoding='utf-8')) if os.path.exists('text/en.json') else {}
    by_text = {v: k for k, v in en.items()}
    occ = []
    for p, nm in sources():
        m = mcd.parse(Dat(open(p, 'rb').read()).get(nm))
        names = {i: n.split(b'\0')[0].decode('cp932', 'replace') for h, i, n in m.events}
        stem = os.path.basename(p)[:-4]
        for mi, msg in enumerate(m.msgs):
            base = f'{stem}/{names.get(mi, "msg%d" % mi)}'
            for pi, pa in enumerate(msg.paras):
                text, fonts, ok = para_text(m, pa)
                if not ok or not wanted(text, fonts):
                    continue
                key = base if pi == 0 else f'{base}#{pi}'
                if text in by_text:
                    tid = by_text[text]
                else:
                    tid = key
                    if tid in en:
                        tid = f'{key}@{mi}'
                    n = mi
                    while tid in en:
                        tid = f'{key}@{n}'; n += 1
                    en[tid] = text; by_text[text] = tid
                occ.append([p, nm, mi, pi, tid, fonts.most_common(1)[0][0]])
    os.makedirs('text', exist_ok=True)
    json.dump(en, open('text/en.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(occ, open('work/occ.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(occ), 'occurrences', len(en), 'unique strings', sum(len(t) for t in en.values()), 'chars')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
