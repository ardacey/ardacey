"""Builds the project cards (assets/cards/*.svg) and the stack cards
(assets/stack/*.svg). Static; edit the data below and rerun:
    python .github/cards/generate.py
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, '..'))
from svgtext import text_path, text_width  # noqa: E402

PROJECTS = {
    'lexo': dict(
        label='2025', title='Lexo', link=True,
        desc='Real-time 1v1 word game. FastAPI and WebSockets on the server, '
             'a React Native app on the phone.',
        tags=['React Native', 'FastAPI', 'WebSockets', 'PostgreSQL']),
    'gait-analysis': dict(
        label='2025', title='Gait Analysis', link=True,
        desc='Gait analysis for rehab: HRNet pose estimation on an HPC cluster, '
             'an ST-GCN classifier running in the browser.',
        tags=['React', 'PyTorch', 'ONNX Runtime', 'SLURM']),
    'ustasiyiz': dict(
        label='2025', title='Ustasiyiz', link=False,
        desc='Job planning and appointments for tradespeople, with job reports '
             'generated right on the phone.',
        tags=['Kotlin', 'Jetpack Compose', 'Firebase']),
    'audify': dict(
        label='2025', title='Audify', link=True,
        desc='Turns images and videos into music that fits their mood, using a '
             'LangGraph agent pipeline.',
        tags=['LangGraph', 'Streamlit', 'Multimodal']),
}

STACK = {
    'stack-backend': [('BACKEND', ['Java', 'Spring Boot', 'FastAPI', 'RabbitMQ', 'Kafka']),
                      ('DATA', ['MongoDB', 'PostgreSQL', 'ClickHouse'])],
    'stack-mobile-ml': [('MOBILE', ['React Native', 'Kotlin', 'Jetpack Compose']),
                        ('ML & TOOLS', ['PyTorch', 'LangGraph', 'Docker', 'TypeScript'])],
}

W, PAD = 400, 22
ARROW = ('M375.859375 30.953125V23.75H368.65625V24.703125H371.8515625C372.65625 24.703125 373.53125 24.671875 '
         '374.34375 24.6328125C374.0 24.953125 373.6640625 25.2734375 373.3359375 25.6015625L367.4453125 '
         '31.4921875L368.1171875 32.1640625L374.0078125 26.2734375C374.3359375 25.9453125 374.65625 25.609375 '
         '374.9765625 25.265625C374.9375 26.078125 374.90625 26.953125 374.90625 27.7578125V30.953125Z')

def frame(h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">',
            '<defs><linearGradient id="top" x1="0" x2="1">'
            '<stop offset="0" stop-color="#5ee7f2" stop-opacity="0.9"/>'
            '<stop offset="0.55" stop-color="#ff5fa2" stop-opacity="0.35"/>'
            '<stop offset="1" stop-color="#ff5fa2" stop-opacity="0"/></linearGradient></defs>',
            f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="10" fill="#11131d" stroke="#2a2f45"/>',
            f'<rect x="{PAD}" y="0.5" width="{W - 2*PAD}" height="1.5" fill="url(#top)"/>']

def wrap(s, fname, size, max_w):
    lines, line = [], ''
    for word in s.split():
        trial = (line + ' ' + word).strip()
        if text_width(trial, fname, size) > max_w and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]

def project_card(name, p):
    o = frame(168)
    o.append(f'<path d="{text_path(p["label"], "mono", 11, PAD, 30)}" fill="#5ee7f2"/>')
    if p['link']:
        o.append(f'<path d="{ARROW}" fill="#8b93b8"/>')
    o.append(f'<path d="{text_path(p["title"], "semibold", 20, PAD, 60)}" fill="#f4f6ff"/>')
    lines = wrap(p['desc'], 'light', 13.5, W - 2 * PAD)
    if len(lines) > 2:
        sys.exit(f'{name}: description needs {len(lines)} lines, shorten it')
    for i, line in enumerate(lines):
        o.append(f'<path d="{text_path(line, "light", 13.5, PAD, 86 + 19 * i)}" fill="#c3c8dc"/>')
    x = PAD
    for tag in p['tags']:
        w = text_width(tag, 'mono', 10.5) + 16
        if x + w > W - PAD:
            sys.exit(f'{name}: tags do not fit on one line')
        o.append(f'<rect x="{x:.1f}" y="133" width="{w:.1f}" height="19" rx="9.5" fill="#5ee7f2" '
                 'fill-opacity="0.06" stroke="#5ee7f2" stroke-opacity="0.35"/>')
        o.append(f'<path d="{text_path(tag, "mono", 10.5, x + 8, 146)}" fill="#8fd9e6"/>')
        x += w + 8
    o.append('</svg>')
    return '\n'.join(o)

def layout_stack(groups):
    """[(kind, args)] and the card height."""
    items, y = [], 30
    for label, pills in groups:
        items.append(('label', label, PAD, y))
        x, py = PAD, y + 14
        for pill in pills:
            w = text_width(pill, 'light', 14) + 22
            if x + w > W - PAD:
                x, py = PAD, py + 35
            items.append(('pill', pill, x, py, w))
            x += w + 8
        y = py + 27 + 35
    return items, y - 35 + 22

def stack_card(groups, h):
    items, _ = layout_stack(groups)
    o = frame(h)
    for it in items:
        if it[0] == 'label':
            o.append(f'<path d="{text_path(it[1], "mono", 11, it[2], it[3])}" fill="#5ee7f2"/>')
        else:
            _, pill, x, y, w = it
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="27" rx="13.5" fill="#171a28" stroke="#2f3550"/>')
            o.append(f'<path d="{text_path(pill, "light", 14, x + 11, y + 18.5)}" fill="#e6e9f5"/>')
    o.append('</svg>')
    return '\n'.join(o)

def main():
    for sub in ('cards', 'stack'):
        os.makedirs(os.path.join(REPO, 'assets', sub), exist_ok=True)
    for name, p in PROJECTS.items():
        with open(os.path.join(REPO, 'assets', 'cards', name + '.svg'), 'w') as f:
            f.write(project_card(name, p))
    h = max(layout_stack(g)[1] for g in STACK.values())  # same height side by side
    for name, groups in STACK.items():
        with open(os.path.join(REPO, 'assets', 'stack', name + '.svg'), 'w') as f:
            f.write(stack_card(groups, h))

if __name__ == '__main__':
    main()
