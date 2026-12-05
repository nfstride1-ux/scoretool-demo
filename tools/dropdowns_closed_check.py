#!/usr/bin/env python3
"""Standing rule (Nathe, 5 Dec 2026): every dropdown, <details> and accordion starts CLOSED.

Fails if the app source (root and test/) brings back <details open>, a ' open' ternary, el.open = true,
or setAttribute('open'). Only a section the user opened (kept across a re-render), a deep link to one
section, or printing may open one, and that line must carry an "allow-open:" comment saying why.
Runs from tools/safety_smoke_test.py on every pull request.
"""
import pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
PATTERNS = [
    re.compile(r'<details\b[^>`]*\sopen\b'),
    re.compile(r"""\?\s*['"]\s*open['"]\s*:\s*(''|"")"""),   # cond ? ' open' : ''  (not 'open' as a value)
    re.compile(r'\.open\s*=\s*(true|!0|1)\b'),
    re.compile(r"""setAttribute\(\s*['"]open['"]"""),
    re.compile(r"""toggleAttribute\(\s*['"]open['"]"""),
]
SKIP = ('tools/', 'qa/', 'pr/', 'vendor/', 'node_modules/', 'docs/', 'shots-', 'supabase/')


def hits():
    files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True).stdout.split()
    out = []
    for f in files:
        if f.startswith(SKIP) or not f.endswith(('.js', '.html')) or f.endswith('.test.js'):
            continue
        try:
            text = (ROOT / f).read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        if 'open' not in text:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if 'open' in line and 'allow-open:' not in line and any(p.search(line) for p in PATTERNS):
                out.append(f'{f}:{i}')
    return out


if __name__ == '__main__':
    h = hits()
    print(('FAIL dropdowns start closed: ' + ', '.join(h[:12])) if h else 'PASS dropdowns start closed')
    sys.exit(1 if h else 0)
