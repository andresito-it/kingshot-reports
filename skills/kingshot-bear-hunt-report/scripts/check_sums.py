"""Mandatory check before building anything: the listed players must add up EXACTLY to the
"Total Alliance Damage" of the in-game mail (difference 0). Never list unranked / 0-damage players.

usage:  python3 check_sums.py /home/claude/kit/history/day_YYYY-MM-DD.json
If one bear is off by exactly one player's damage, that player probably left the alliance before
the mail: keep them listed and add "excluded" to that bear (see build_excel.py).
"""
import json, sys

day = json.load(open(sys.argv[1], encoding='utf-8'))
ok = True
for b, v in sorted(day['bears'].items()):
    s = sum(int(p[2]) for p in v['players'])
    exc = int(v['excluded']['damage']) if v.get('excluded') else 0
    diff = int(v['mail_total']) - (s - exc)
    print(f"Bear {b}: {len(v['players'])} players · listed {s:,}" + (f" (-{exc:,} excluded)" if exc else "") +
          f" · mail {int(v['mail_total']):,} · difference {diff:,}")
    if diff:
        ok = False
        hit = [p[1] for p in v['players'] if int(p[2]) == -diff]
        if hit:
            print(f"   -> exactly the damage of {hit[0]}: did they leave before the mail? (use \"excluded\")")
sys.exit(0 if ok else 1)
