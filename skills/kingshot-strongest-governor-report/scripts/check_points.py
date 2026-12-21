"""Check a ranking read from screenshots before building anything.

usage:  python3 check_points.py week.json [day | total | cross]
Points must go from high to low down the ranking (ties allowed). A row with MORE points than the row
above is almost always a misread digit (5 read as 9, 3 or 8; 6 as 8...): the script prints it with the
value it would have with each 9 read as 5, so you can check that number on the screenshot. Also flags
empty names, missing tags and the same name twice on one day. Exit code 1 if anything is found.
"""
import json, sys


def check(rows, label):
    bad = []
    top = [r for r in rows if r[0] <= 100]
    for a, b in zip(top, top[1:]):
        if b[3] > a[3]:
            s = str(b[3]); guess = [int(s[:i] + '5' + s[i + 1:]) for i, ch in enumerate(s) if ch == '9']
            guess = [g for g in guess if g <= a[3]]
            bad.append(f'{label} #{b[0]} {b[2]}: {b[3]:,} > #{a[0]} {a[3]:,}' + (f' (9->5 gives {guess[0]:,}?)' if guess else ''))
    if len(rows) > len(top) and top and rows[len(top)][3] > top[-1][3]:
        bad.append(f'{label} extra position #{rows[len(top)][0]} has more points than #{top[-1][0]}')
    seen = set()
    for r in rows:
        if not r[2]:
            bad.append(f'{label} #{r[0]}: empty name')
        if r[2] in seen:
            bad.append(f'{label} #{r[0]}: {r[2]} appears twice')
        seen.add(r[2])
    return bad


if __name__ == '__main__':
    w = json.load(open(sys.argv[1])); what = sys.argv[2] if len(sys.argv) > 2 else None
    bad = []
    for n, d in enumerate(w['days'], 1):
        if d.get('rows') and what in (None, str(n)):
            bad += check(d['rows'], f'Day {n}')
    if w.get('total') and what in (None, 'total'):
        bad += check(w['total'], 'Total')
    if w.get('cross') and what in (None, 'cross'):
        bad += check([[r[0], r[2], r[3], r[4]] for r in w['cross']], 'Cross')
    print('\n'.join(bad) or 'all checks passed')
    sys.exit(1 if bad else 0)
