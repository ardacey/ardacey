"""Builds assets/stats/hours.svg: when in the day I commit (Ankara time), from my
own commits in my public repositories over the last 12 months.
Runs daily from .github/workflows/stats.yml, after generate.py.

Env:
  GITHUB_TOKEN  token for the GitHub API
  STATS_USER    GitHub user (default: ardacey)
  STATS_DEMO    render with made-up numbers, for local previews
"""
import json, os, random, sys, urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, '..'))
from svgtext import text_path, text_width  # noqa: E402

USER = os.environ.get('STATS_USER', 'ardacey')
TZ = timezone(timedelta(hours=3))  # Europe/Istanbul, no DST
W, H, PAD = 804, 190, 22
BUCKETS = [  # (name, hours)
    ('night owl', [22, 23, 0, 1, 2, 3, 4]),
    ('early bird', [5, 6, 7, 8, 9, 10]),
    ('daytime coder', [11, 12, 13, 14, 15, 16, 17]),
    ('evening coder', [18, 19, 20, 21]),
]

def api(path):
    req = urllib.request.Request('https://api.github.com' + path, headers={
        'Accept': 'application/vnd.github+json', 'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN']})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch():
    since = (datetime.now(timezone.utc) - timedelta(days=365)).strftime('%Y-%m-%dT%H:%M:%SZ')
    hours = [0] * 24
    repos = [r for r in api(f'/users/{USER}/repos?type=owner&per_page=100')
             if not r['fork'] and r['name'].lower() != USER.lower()]  # profile repo is mostly bots
    for r in repos:
        page = 1
        while True:
            try:
                batch = api(f'/repos/{r["full_name"]}/commits?author={USER}&since={since}&per_page=100&page={page}')
            except urllib.error.HTTPError as e:
                if e.code == 409:  # empty repository
                    break
                raise
            for c in batch:
                when = datetime.fromisoformat(c['commit']['author']['date'].replace('Z', '+00:00'))
                hours[when.astimezone(TZ).hour] += 1
            if len(batch) < 100:
                break
            page += 1
    return hours

def demo():
    random.seed(4)
    shape = [6, 4, 2, 1, 0, 0, 0, 0, 1, 2, 3, 4, 3, 4, 5, 6, 5, 4, 5, 7, 9, 11, 12, 10]
    return [max(0, v * 3 + random.randint(-2, 3)) for v in shape]

def label(o, s, x, y, color='#8b93b8', size=10.5, anchor='start'):
    if anchor == 'end':
        x -= text_width(s, 'mono', size)
    o.append(f'<path d="{text_path(s, "mono", size, x, y)}" fill="{color}"/>')

def card(hours):
    total = sum(hours)
    kind = max(BUCKETS, key=lambda b: sum(hours[h] for h in b[1]))[0]
    peak = max(range(24), key=lambda h: hours[h])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<defs><linearGradient id="top" x1="0" x2="1">'
         '<stop offset="0" stop-color="#5ee7f2" stop-opacity="0.9"/>'
         '<stop offset="0.55" stop-color="#ff5fa2" stop-opacity="0.35"/>'
         '<stop offset="1" stop-color="#ff5fa2" stop-opacity="0"/></linearGradient></defs>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" fill="#11131d" stroke="#2a2f45"/>',
         f'<rect x="{PAD}" y="0.5" width="{W - 2*PAD}" height="1.5" fill="url(#top)"/>']
    label(o, 'WHEN I CODE', PAD, 30, '#5ee7f2', 11)
    label(o, 'commits by hour, ankara time', W - PAD, 30, anchor='end')
    o.append(f'<path d="{text_path(kind, "light", 26, PAD, 72)}" fill="#f4f6ff"/>')
    label(o, f'busiest hour {peak:02d}:00  ·  {total} commits in the last 12 months', PAD, 94)
    # 24 bars
    top_h, base = 52, 158
    bw = (W - 2 * PAD) / 24
    hi = max(hours) or 1
    for h, v in enumerate(hours):
        bh = 3 + top_h * v / hi
        color = '#ff5fa2' if h == peak else '#5ee7f2'
        o.append(f'<rect x="{PAD + h * bw + 2:.1f}" y="{base - bh:.1f}" '
                 f'width="{bw - 4:.1f}" height="{bh:.1f}" rx="2" fill="{color}" fill-opacity="{0.3 + 0.6 * v / hi:.2f}"/>')
    for h in (0, 6, 12, 18):
        label(o, f'{h:02d}', PAD + h * bw + 2, base + 18, size=9.5)
    label(o, '24', W - PAD, base + 18, size=9.5, anchor='end')
    o.append('</svg>')
    return '\n'.join(o)

def main():
    if os.environ.get('STATS_DEMO'):
        hours = demo()
    else:
        try:
            hours = fetch()
        except Exception as e:  # keep yesterday's card rather than breaking the README
            print(f'GitHub API failed, leaving the hours card unchanged: {e}', file=sys.stderr)
            return
    if not sum(hours):
        print('no commits found, leaving the hours card unchanged', file=sys.stderr)
        return
    with open(os.path.join(REPO, 'assets', 'stats', 'hours.svg'), 'w') as f:
        f.write(card(hours))
    print('hours', hours)

if __name__ == '__main__':
    main()
