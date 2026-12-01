"""Builds the two small status pills next to the music pill:
  assets/now/building.svg  what I'm working on, from public GitHub activity
  assets/now/weather.svg   current weather in Ankara (Open-Meteo, no key needed)
Runs hourly from .github/workflows/music.yml. Same look as assets/music.svg.

Env:
  GITHUB_TOKEN  token for the GitHub API (optional, raises the rate limit)
  NOW_USER      GitHub user (default: ardacey)
  NOW_DEMO      "repo name|weather code|temperature|is_day" to render without calling any API
"""
import json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
USER = os.environ.get('NOW_USER', 'ardacey')
H = 52
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
LAT, LON = 39.93, 32.86  # Ankara

def get_json(url, auth=False):
    req = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json'})
    if auth and os.environ.get('GITHUB_TOKEN'):
        req.add_header('Authorization', 'Bearer ' + os.environ['GITHUB_TOKEN'])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

# ---------- data ----------
def building():
    """(label, repo name) from public activity only; private repos never show up."""
    now = datetime.now(timezone.utc)
    repos = [r for r in get_json(f'https://api.github.com/users/{USER}/repos?type=owner&sort=pushed&per_page=50', True)
             if not r['fork'] and not r['archived'] and r['name'].lower() != USER.lower()]
    if not repos:
        return None
    names = {r['full_name']: r for r in repos}
    pushes = {}
    for ev in get_json(f'https://api.github.com/users/{USER}/events/public?per_page=100', True):
        when = datetime.fromisoformat(ev['created_at'].replace('Z', '+00:00'))
        if ev['type'] == 'PushEvent' and ev['repo']['name'] in names and now - when <= timedelta(days=7):
            pushes[ev['repo']['name']] = pushes.get(ev['repo']['name'], 0) + 1
    if pushes:  # most pushes this week, ties go to the latest push
        top = max(pushes, key=lambda n: (pushes[n], names[n]['pushed_at']))
        return 'currently building', names[top]['name']
    latest = repos[0]
    pushed = datetime.fromisoformat(latest['pushed_at'].replace('Z', '+00:00'))
    return ('currently building' if now - pushed <= timedelta(days=30) else 'latest project'), latest['name']

def weather():
    """(code, temperature, is_day) right now in Ankara."""
    c = get_json(f'https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}'
                 '&current=temperature_2m,weather_code,is_day&timezone=Europe/Istanbul')['current']
    return c['weather_code'], c['temperature_2m'], bool(c['is_day'])

# ---------- drawing ----------
def pill(w, label, value, icon, style=''):
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}">',
        f'<style>{style}</style>' if style else '',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{H-1}" rx="{H/2 - 0.5}" fill="#11131d" stroke="#2a2f45"/>',
        icon,
        f'<text x="50" y="21" font-family="{MONO}" font-size="10" fill="#8b93b8">{escape(label)}</text>',
        f'<text x="50" y="39" font-family="{FONT}" font-size="14" fill="#e6e9f5">{value}</text>',
        '</svg>'])

def clip(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + '…'

def building_svg(label, name):
    pretty = name.replace('-', ' ').replace('_', ' ').strip()
    style = ('.ping{animation:ping 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}'
             '@keyframes ping{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(3);opacity:0}}')
    icon = ('<circle class="ping" cx="26" cy="26" r="4" fill="#5ee7f2"/>'
            '<circle cx="26" cy="26" r="4" fill="#5ee7f2"/>')
    return pill(215, label, escape(clip(pretty, 18)), icon, style)

WEATHER = [  # (WMO codes, words, icon kind)
    ((0,), 'clear', 'clear'), ((1, 2), 'partly cloudy', 'partly'), ((3,), 'cloudy', 'cloud'),
    ((45, 48), 'fog', 'fog'), ((51, 53, 55, 56, 57), 'drizzle', 'rain'),
    ((61, 63, 65, 66, 67, 80, 81, 82), 'rain', 'rain'), ((71, 73, 75, 77, 85, 86), 'snow', 'snow'),
    ((95, 96, 99), 'thunderstorm', 'storm'),
]
CLOUD = 'M17 31a5 5 0 0 1 1-9.9 7 7 0 0 1 13.4 1.4A4.3 4.3 0 0 1 35 31z'

def weather_icon(kind, day):
    sun = ('<g class="spin"><circle cx="26" cy="26" r="5" fill="#ffa45c"/>' +
           ''.join(f'<rect x="25.2" y="15" width="1.6" height="4" rx=".8" fill="#ffa45c" transform="rotate({a} 26 26)"/>'
                   for a in range(0, 360, 45)) + '</g>')
    moon = ('<mask id="m"><rect width="52" height="52" fill="#fff"/><circle cx="30" cy="22" r="6" fill="#000"/></mask>'
            '<circle cx="26" cy="26" r="7" fill="#c3c8dc" mask="url(#m)"/>')
    sky = sun if day else moon
    cloud = f'<path d="{CLOUD}" fill="#8b93b8"/>'
    if kind == 'clear':
        return sky
    if kind == 'partly':
        return (f'<g transform="translate(-4 -5) scale(.85)" transform-origin="26 26">{sky}</g>'
                f'<path d="{CLOUD}" fill="#8b93b8" transform="translate(2 4)"/>')
    if kind == 'cloud':
        return cloud
    if kind == 'fog':
        return ''.join(f'<rect class="drift" style="animation-delay:{i * .6}s" x="{16 + i * 2}" y="{20 + i * 5}" '
                       f'width="{20 - i * 2}" height="2" rx="1" fill="#8b93b8"/>' for i in range(3))
    if kind == 'rain':
        drops = ''.join(f'<rect class="fall" style="animation-delay:{d}s" x="{x}" y="32" width="1.6" height="5" rx=".8" fill="#5ee7f2"/>'
                        for x, d in ((20, 0), (25.5, .4), (31, .8)))
        return f'<g transform="translate(0 -4)">{cloud}</g>{drops}'
    if kind == 'snow':
        flakes = ''.join(f'<circle class="fall" style="animation-delay:{d}s" cx="{x}" cy="33" r="1.4" fill="#e6e9f5"/>'
                         for x, d in ((20, 0), (26, .6), (32, 1.2)))
        return f'<g transform="translate(0 -4)">{cloud}</g>{flakes}'
    return (f'<g transform="translate(0 -4)">{cloud}</g>'
            '<path class="flash" d="M26 29l-3 6h3l-1.5 5 5-7h-3l1.5-4z" fill="#ffa45c"/>')

def weather_svg(code, temp, day):
    words, kind = next(((w, k) for codes, w, k in WEATHER if code in codes), ('—', 'cloud'))
    style = ('.spin{animation:spin 24s linear infinite;transform-box:fill-box;transform-origin:center}'
             '@keyframes spin{to{transform:rotate(360deg)}}'
             '.fall{animation:fall 1.6s linear infinite}'
             '@keyframes fall{0%{transform:translateY(-3px);opacity:0}30%{opacity:1}100%{transform:translateY(6px);opacity:0}}'
             '.drift{animation:drift 3s ease-in-out infinite alternate}'
             '@keyframes drift{to{transform:translateX(3px)}}'
             '.flash{animation:flash 3s infinite}'
             '@keyframes flash{0%,80%,100%{opacity:1}85%{opacity:.2}90%{opacity:1}93%{opacity:.3}}')
    value = f'{round(temp)}°C<tspan fill="#8b93b8">  ·  {words}</tspan>'
    return pill(200, 'ankara right now', value, weather_icon(kind, day), style)

def write(name, svg):
    out = os.path.join(REPO, 'assets', 'now')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), 'w') as f:
        f.write(svg)

def main():
    demo = os.environ.get('NOW_DEMO')
    if demo:
        name, code, temp, day = demo.split('|')
        write('building.svg', building_svg('currently building', name))
        write('weather.svg', weather_svg(int(code), float(temp), day == '1'))
        return
    # each pill keeps its last version if its API fails
    try:
        b = building()
        if b:
            write('building.svg', building_svg(*b))
            print('building:', b)
    except Exception as e:
        print(f'GitHub API failed, keeping the building pill: {e}', file=sys.stderr)
    try:
        w = weather()
        write('weather.svg', weather_svg(*w))
        print('weather:', w)
    except Exception as e:
        print(f'Open-Meteo failed, keeping the weather pill: {e}', file=sys.stderr)

if __name__ == '__main__':
    main()
