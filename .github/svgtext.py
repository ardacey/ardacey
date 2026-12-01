"""Text -> SVG paths, so the cards render the same on every machine
(GitHub serves README SVGs as images, which can't load web fonts)."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {
    'light': os.path.join(HERE, 'fonts', 'InterDisplay-Light.otf'),
    'semibold': os.path.join(HERE, 'fonts', 'InterDisplay-SemiBold.otf'),
    'mono': os.path.join(HERE, 'fonts', 'JetBrainsMono-Regular.ttf'),
}
_cache = {}

def font(name):
    if name not in _cache:
        f = TTFont(FONTS[name])
        _cache[name] = (f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _cache[name]

def glyph(name, c):
    gs, cmap, _ = font(name)
    return gs[cmap.get(ord(c), cmap[ord('?')])]

def text_width(s, fname, size, tracking=0.0):
    upm = font(fname)[2]
    return sum(glyph(fname, c).width * size / upm + tracking * size for c in s)

def text_path(s, fname, size, x, y, tracking=0.0):
    gs, _, upm = font(fname)
    k = size / upm
    d = []
    for c in s:
        g = glyph(fname, c)
        pen = SVGPathPen(gs)
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        d.append(pen.getCommands())
        x += g.width * k + tracking * size
    return ' '.join(d)
