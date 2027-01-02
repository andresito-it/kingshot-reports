"""Shared by make_pdf.py and build_excel.py: one battle file -> its grants, in order, and its dates."""
import datetime, re
AWARD = {'G': "General's Commendation", 'K': "Knight's Award", 'S': "Soldier's Commendation"}
CREDIT = 'kingshot-reports by andresito-it'
ABOUT = 'Generated with kingshot-reports · https://github.com/andresito-it/kingshot-reports'


def grouped(b):
    """{"G": [[tag, [[number, name], ...]], ...], ...}: the King's alliance first, then the alliances by their first award;
    inside each, the order in which they were given. Tags are case-sensitive: [ABC] and [abc] are two alliances."""
    m = re.match(r'\[([^\]]+)\]', b.get('king') or ''); king = m.group(1) if m else None; out = {}
    for a, rows in b['grants'].items():
        if a not in AWARD: raise SystemExit(f'unknown award {a!r}: use G, K or S')
        tags = list(dict.fromkeys(r[1] for r in rows))
        if king in tags: tags.remove(king); tags.insert(0, king)
        out[a] = [[t, [[r[0], r[2]] for r in rows if r[1] == t]] for t in tags]
    return out


def window(b, days):
    d = datetime.date.fromisoformat(b['castle_battle']); return d, d + datetime.timedelta(days=b.get('reign_days', days))


def missing(b, kit):
    """awards of the reign that were not given, if kit.json says how many there are"""
    have = {a: len(b['grants'].get(a, [])) for a in AWARD}; full = kit.get('awards_per_reign') or {}
    return {AWARD[a]: full[a] - have[a] for a in AWARD if full.get(a) and full[a] != have[a]}
