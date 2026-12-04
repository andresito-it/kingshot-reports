#!/usr/bin/env python3
"""Player Names: one list of who is who, shared by every Kingshot report.

The list is a table (players.csv, or the same columns in .xlsx / a Claude Sheet):

  Player | Other in-game names | Alliance | Kingdom | Account | Last seen | Seen in | Notes | Game ID

- Player             the stable name of the person. Every report shows this name.
- Other in-game names every name this person has used, separated by ", " (themes, jokes, old names).
- Account            Main, Farm or Alt.   Game ID  the in-game ID (the safest proof it is the same person).

Commands
  python3 players.py check   players.csv                      # problems in the list (duplicates, empty Player…)
  python3 players.py lookup  players.csv "Name 1" "Name 2"    # in-game name -> Player (or NOT FOUND)
  python3 players.py map     players.csv names.json           # write {"players": {in-game: Player}} for scripts
  python3 players.py convert names.json players.csv           # first time: old names.json -> players.csv
  python3 players.py relabel players.csv history_dir          # rename old Player labels in history JSON files

Matching is exact on the visible characters (tag removed, spaces trimmed). Two names that only look
alike are never merged: that is a question for the user.
"""
import csv, json, os, re, sys, glob

COLS = ["Player", "Other in-game names", "Alliance", "Kingdom", "Account",
        "Last seen", "Seen in", "Notes", "Game ID"]
TAG = re.compile(r'^\s*\[[^\]]*\]\s*')


def key(name):
    """Name as compared: tag removed, spaces collapsed. Characters are kept exactly."""
    return re.sub(r'\s+', ' ', TAG.sub('', str(name or ''))).strip()


def load(path):
    rows = []
    if path.lower().endswith('.csv'):
        with open(path, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                rows.append({c: (r.get(c) or '').strip() for c in COLS})
    elif path.lower().endswith('.xlsx'):
        import openpyxl
        ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
        head = [str(c.value or '').strip() for c in ws[1]]
        for vals in ws.iter_rows(min_row=2, values_only=True):
            r = dict(zip(head, vals))
            rows.append({c: ('' if r.get(c) is None else str(r.get(c)).strip()) for c in COLS})
    else:
        raise SystemExit('players list must be .csv or .xlsx')
    rows = [r for r in rows if r['Player']]
    for r in rows:
        r['Game ID'] = r['Game ID'].lstrip("'")
    return rows


def names_of(r):
    out = [r['Player']] + [n.strip() for n in r['Other in-game names'].split(', ') if n.strip()]
    return out


def index(rows):
    idx = {}
    for i, r in enumerate(rows):
        for n in names_of(r):
            idx.setdefault(key(n), set()).add(i)
    return idx


def lookup(rows, name, idx=None):
    """Return (Player, row) or (None, None) if unknown, ('?', [rows]) if the name is in two rows."""
    idx = idx or index(rows)
    hit = idx.get(key(name), set())
    if len(hit) == 1:
        r = rows[next(iter(hit))]
        return r['Player'], r
    if len(hit) > 1:
        return '?', [rows[i] for i in sorted(hit)]
    return None, None


def save(rows, path):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in COLS})


def check(rows):
    problems = []
    seen = {}
    for i, r in enumerate(rows, start=2):
        if r['Account'] and r['Account'] not in ('Main', 'Farm', 'Alt'):
            problems.append(f'row {i}: Account should be Main, Farm or Alt ({r["Account"]})')
        for n in names_of(r):
            k = key(n)
            if k in seen and seen[k] != r['Player']:
                problems.append(f'row {i}: "{n}" is also a name of {seen[k]} - which one is it?')
            seen.setdefault(k, r['Player'])
    ids = {}
    for i, r in enumerate(rows, start=2):
        if r['Game ID']:
            if r['Game ID'] in ids:
                problems.append(f'row {i}: Game ID {r["Game ID"]} is also in row {ids[r["Game ID"]]} (same person twice?)')
            ids[r['Game ID']] = i
    return problems


def convert(names_json, out_csv):
    """Old Bear Hunt config/names.json -> players.csv (one row per Player)."""
    d = json.load(open(names_json, encoding='utf-8'))
    by = {}
    for ingame, player in d.get('players', {}).items():
        by.setdefault(player, [])
        if ingame != player:
            by[player].append(ingame)
    farms = set(d.get('farm_players', []))
    rows = []
    for p, other in by.items():
        rows.append({'Player': p, 'Other in-game names': ', '.join(other),
                     'Account': 'Farm' if p in farms else 'Main'})
    for a, b in d.get('lookalikes', []):
        for r in rows:
            if r['Player'] == a: r['Notes'] = (r.get('Notes', '') + f' Not {b} (different player).').strip()
            if r['Player'] == b: r['Notes'] = (r.get('Notes', '') + f' Not {a} (different player).').strip()
    save(rows, out_csv)
    return rows


def relabel(rows, history_dir):
    """Rename old Player labels in the history files to the list's Player.
    History rows are [in-game name, Player, ...] under a "players" key (every kit of this repository
    uses that layout). The Player is resolved from the old label first, then from the in-game name;
    names the list does not know are left as they are."""
    idx = index(rows)
    changed = 0

    def walk(x):
        nonlocal changed
        if isinstance(x, dict):
            for k, v in x.items():
                if k == 'players' and isinstance(v, list):
                    for row in v:
                        if isinstance(row, list) and len(row) >= 2 and isinstance(row[1], str):
                            p, _ = lookup(rows, row[1], idx)
                            if not p or p == '?':
                                p, _ = lookup(rows, row[0], idx)
                            if p and p != '?' and p != row[1]:
                                row[1] = p; changed += 1
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    for f in sorted(glob.glob(os.path.join(history_dir, '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        before = changed
        walk(d)
        if changed != before:
            json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('relabelled', os.path.basename(f), changed - before)
    return changed


def main(a):
    if len(a) < 3:
        print(__doc__); return 1
    cmd = a[1]
    if cmd == 'convert':
        rows = convert(a[2], a[3]); print(f'{len(rows)} players written to {a[3]}'); return 0
    rows = load(a[2])
    if cmd == 'check':
        p = check(rows)
        print('\n'.join(p) if p else f'OK - {len(rows)} players, no problems')
        return 1 if p else 0
    if cmd == 'lookup':
        idx = index(rows)
        for n in a[3:]:
            p, r = lookup(rows, n, idx)
            if p == '?':
                print(f'{n} -> IN TWO ROWS: {", ".join(x["Player"] for x in r)} (ask the user)')
            else:
                print(f'{n} -> {p if p else "NOT FOUND"}')
        return 0
    if cmd == 'map':
        m = {}
        for r in rows:
            for n in names_of(r):
                m.setdefault(key(n), r['Player'])
        json.dump({'players': m}, open(a[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{len(m)} names -> {len(rows)} players written to {a[3]}'); return 0
    if cmd == 'relabel':
        print(f'{relabel(rows, a[3])} labels changed'); return 0
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
