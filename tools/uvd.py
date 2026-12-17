"""PlatinumGames .uvd (Bayonetta 2 UI sprite table).

Header: u32 texture count, u32 sprite count, u32 sprite table offset, u32 texture table offset.
Texture (0x24): name[32] + u32 hash.
Sprite (0x60): name[64], u32 id, u32 texture hash, f32 x, y, w, h (texels), f32 1/texW, 1/texH.
"""
import struct


class Sprite:
    __slots__ = ('name', 'id', 'tex', 'x', 'y', 'w', 'h', 'iw', 'ih', 'off')


def parse(b):
    nt, n, so, to = struct.unpack_from('<4I', b, 0)
    sprites = []
    for i in range(n):
        o = so + i * 0x60
        s = Sprite()
        s.off = o
        s.name = b[o:o + 64].split(b'\0')[0].decode('ascii')
        s.id, s.tex = struct.unpack_from('<2I', b, o + 64)
        s.x, s.y, s.w, s.h, s.iw, s.ih = struct.unpack_from('<6f', b, o + 72)
        sprites.append(s)
    # textures: from `to` to the sprite table (if after) or to the end
    end = so if so > to else len(b)
    texs = []
    o = to
    while o + 0x24 <= end:
        name = b[o:o + 32].split(b'\0')[0].decode('ascii')
        h = struct.unpack_from('<I', b, o + 32)[0]
        if not name:
            break
        texs.append((name, h))
        o += 0x24
    return sprites, texs


def set_rect(b, s, x, y, w, h):
    b = bytearray(b)
    struct.pack_into('<4f', b, s.off + 72, x, y, w, h)
    return bytes(b)
