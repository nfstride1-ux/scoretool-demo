#!/usr/bin/env python3
"""Fails if any round type builds its OWN totals table, score-sheet block, end screen, key pad or archer chips
instead of the shared ones in shared.js (Nathe, 5 Dec 2026: "We fix one, get it perfect, then when you make another one you mess it all up again").
Static scan, no browser. A line may carry the marker  st-ok  (with a reason) for a table that is not a scoring screen."""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
# every file that draws scoring screens for a round type. app.js (Just me) is the original single-archer screen and is not scanned here.
ROUND_FILES = ['ifaa.js', 'peel.js', 'aba.js', 'casual.js', 'league.js', 'leaguetpl.js', 'lkflow.js', 'lab.js']
BANNED = [
    (r'<table class="(?:pg-tab|ad-tab|st-tot|cs-tab|lg-tab)', 'hand-built totals / sheet table (use stTot / stSheetTable / stOneSheet)'),
    (r'class="[^"]*ifaa-tot|class="row ifaa-chips|class="row pg-chips', 'round-specific totals or chips layout (use stTot / stChips)'),
    (r'class="ad-sheet"[^>]*data-', 'hand-built Score Sheet block (use stOneSheet)'),
    (r'class="ad-head"', 'hand-built Score End header (use stEndScreen)'),
    (r'class="ad-title">(?:<button[^>]*>[^<]*</button>)?Score End', 'hand-built Score End screen (use stEndScreen)'),
    (r'class="ad-pad lc-pad"', 'hand-built key pad (use stKeys)'),
    (r'class="aba-pad', 'hand-built zone pad (use stPad)'),
    (r'<th>Archer</th>', 'hand-built totals header (use stTot)'),
]
USES = {'ifaa.js': ['stTot', 'stOneSheet', 'stPad', 'stChips', 'stHead', 'stNext'], 'peel.js': ['stTot', 'stPad', 'stChips', 'stHead', 'stNext'],
        'aba.js': ['stPad'], 'casual.js': ['stTot', 'stOneSheet', 'stEndScreen', 'stKeys'], 'league.js': ['stTot', 'stKeys'],
        'leaguetpl.js': ['stOneSheet', 'stEndScreen'], 'lkflow.js': ['stOneSheet', 'stEndScreen']}
bad = []
for f in ROUND_FILES:
    p = ROOT / f
    if not p.exists(): continue
    for n, line in enumerate(p.read_text(encoding='utf-8').split('\n'), 1):
        if 'st-ok' in line: continue
        for rx, why in BANNED:
            if re.search(rx, line): bad.append(f'{f}:{n}: {why}')
for f, names in USES.items():
    src = (ROOT / f).read_text(encoding='utf-8')
    for nm in names:
        if nm + '(' not in src: bad.append(f'{f}: no longer calls shared {nm}()')
sh = (ROOT / 'shared.js').read_text(encoding='utf-8')
for nm in ['stTot', 'stSheetTable', 'stOneSheet', 'stEndScreen', 'stEndChips', 'stKeys', 'stChips', 'stHead', 'stNext', 'stPad']:
    if f'function {nm}(' not in sh: bad.append(f'shared.js: {nm} missing')
idx = (ROOT / 'index.html').read_text(encoding='utf-8')
if 'shared.js' not in idx: bad.append('index.html does not load shared.js')
elif idx.index('shared.js') > min(idx.index(x) for x in ('ifaa.js', 'peel.js', 'casual.js') if x in idx): bad.append('shared.js must load before the round files')
if bad:
    print('FAIL shared layout:'); [print('  ' + b) for b in bad]; sys.exit(1)
print(f'PASS shared layout: {len(ROUND_FILES)} round files use the shared components only')
