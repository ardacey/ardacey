"""Builds assets/header.svg and assets/header-mobile.svg: name card at the top
of the README, in the same style as the project and stats cards.
Static; rerun by hand after changing the text: python .github/header/generate.py"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, '..'))
from svgtext import text_path, text_width  # noqa: E402

NAME = 'Arda Ceylan'
ROLE = 'software engineer'
TAGS = ['mobile', 'AI agents', 'full-stack']

def build(mobile=False):
    W, H, PAD = (400, 190, 24) if mobile else (830, 180, 36)
    gx, gy = (W - 60, 40) if mobile else (W - 150, 60)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<style>.glow{animation:drift 9s ease-in-out infinite alternate}'
         '@keyframes drift{from{transform:translate(0,0)}to{transform:translate(-40px,18px)}}</style>',
         '<defs>',
         '<linearGradient id="top" x1="0" x2="1"><stop offset="0" stop-color="#5ee7f2" stop-opacity="0.9"/>'
         '<stop offset="0.55" stop-color="#ff5fa2" stop-opacity="0.35"/><stop offset="1" stop-color="#ff5fa2" stop-opacity="0"/></linearGradient>',
         '<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="#5ee7f2"/><stop offset="1" stop-color="#ff5fa2"/></linearGradient>',
         '<radialGradient id="cyan"><stop offset="0" stop-color="#5ee7f2" stop-opacity="0.22"/><stop offset="1" stop-color="#5ee7f2" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="pink"><stop offset="0" stop-color="#ff5fa2" stop-opacity="0.2"/><stop offset="1" stop-color="#ff5fa2" stop-opacity="0"/></radialGradient>',
         f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>',
         '</defs>',
         f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="#11131d"/>',
         f'<g class="glow"><circle cx="{gx}" cy="{gy}" r="{150 if not mobile else 110}" fill="url(#cyan)"/>'
         f'<circle cx="{gx + 60}" cy="{gy + 90}" r="{170 if not mobile else 120}" fill="url(#pink)"/></g></g>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="#2a2f45"/>',
         f'<rect x="{PAD - 14}" y="0.5" width="{W - 2*PAD + 28}" height="1.5" fill="url(#top)"/>']
    if mobile:
        o.append(f'<path d="{text_path(NAME, "light", 36, PAD, 78)}" fill="#f4f6ff"/>')
        o.append(f'<rect x="{PAD}" y="96" width="44" height="2" rx="1" fill="url(#bar)"/>')
        o.append(f'<path d="{text_path(ROLE, "mono", 13, PAD, 130)}" fill="#5ee7f2"/>')
        o.append(f'<path d="{text_path("  /  ".join(TAGS), "mono", 12, PAD, 156)}" fill="#8b93b8"/>')
    else:
        o.append(f'<path d="{text_path(NAME, "light", 50, PAD, 92)}" fill="#f4f6ff"/>')
        o.append(f'<rect x="{PAD}" y="112" width="56" height="2" rx="1" fill="url(#bar)"/>')
        o.append(f'<path d="{text_path(ROLE, "mono", 14, PAD, 146)}" fill="#5ee7f2"/>')
        rest = '  /  ' + '  /  '.join(TAGS)
        o.append(f'<path d="{text_path(rest, "mono", 14, PAD + text_width(ROLE, "mono", 14), 146)}" fill="#8b93b8"/>')
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    for name, mobile in (('header.svg', False), ('header-mobile.svg', True)):
        with open(os.path.join(REPO, 'assets', name), 'w') as f:
            f.write(build(mobile))
