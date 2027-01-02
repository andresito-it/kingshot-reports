"""Build index.html of the user's kit: the page they see when they open it. The SAME file in every event of the
repository; what changes is data/kit_page.json (texts of the event) of each skill. Every kit has the same sections:
steps, first message, covers, rules, your settings, Excel, common problems, check, saved, files.

usage:  python3 kit_page.py /home/claude/kit [--pdf report.pdf]   writes index.html + scripts/*.txt and prints the files to publish
        python3 kit_page.py --texts > page_texts.json             the English texts, to translate them into another language

--pdf     the PDF just delivered: its first two pages become the "Latest report" pictures (assets/)
--lang    language of the page. Without it: "page_language" of config/alliance.json, or its "reply_language".
English and Spanish are built in. Any other language: translate the VALUES of --texts (keep the keys, the <code> tags
and the {placeholders}) and save them in the kit as config/page_texts.json; it is then used every time.
Run it after every report and after any change of the kit, and publish every file it prints.
The scripts copied to the kit are only for reading: the skill always runs its own.
"""
import json, os, sys, glob, html, shutil, csv, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
UI = {'en': {
 'lang': 'en', 'eyebrow': 'Kingdom #{kingdom} · [{tag}] {name}',
 'steps': 'Steps', 'start': 'First message', 'covers': 'Covers', 'rules': 'Rules', 'settings': 'Your settings', 'excel': 'Excel', 'trouble': 'Problems', 'check': 'Check', 'saved': 'Saved', 'list': 'List', 'files': 'Files',
 'steps_h': 'Step by step', 'start_h': 'First message (new chat)', 'start_t': 'Message to copy', 'start_s': 'One line + the screenshots. Claude finds this kit by itself.', 'copy': 'Copy', 'copied': 'Copied', 'selected': 'Select and copy',
 'covers_h': 'Your covers', 'nocover': 'No cover yet', 'nocover_d': 'The prompt to make it is in the repository. Send it to Claude whenever you have it.', 'base': 'Base', 'latest': 'Latest', 'latest_h': 'Latest report', 'l1': 'Cover', 'l2': 'Next page',
 'rules_h': 'Fixed rules', 'rule': 'Rule', 'detail': 'Detail', 'settings_h': 'Your settings', 'settings_s': 'What you decided for your alliance. To change something, just tell Claude.', 'setting': 'Setting', 'value': 'Value', 'none': 'None', 'yes': 'Yes', 'no': 'No',
 'excel_h': 'The Excel, sheet by sheet', 'sheet': 'Sheet', 'content': 'What it shows', 'trouble_h': 'Common problems', 'problem': 'Problem', 'fix': 'What to do', 'check_h': 'Check before sharing',
 'saved_h': 'Saved reports', 'saved_s': 'The Excel is made from these files. To fix an old one, tell Claude what is wrong.', 'nosaved': 'Nothing saved yet.', 'date': 'Date', 'summary': 'Summary', 'players': 'players', 'legion': 'Legion', 'won': 'won', 'lost': 'lost', 'tie': 'tie',
 'list_h': 'The list', 'files_h': 'Files and scripts', 'files_s': 'Tap one to see it. Do not delete them: Claude uses the settings and what is saved. The scripts are a copy to read.', 'file': 'File', 'does': 'What it is', 'pick': 'Choose a file from the table', 'pick_s': 'It appears here.', 'loading': 'Loading…', 'failed': 'It could not be loaded.',
 'f_alliance': 'Your alliance, kingdom and language.', 'f_names': 'In-game names and the Player they belong to.', 'f_kit': 'Your settings and where the texts go on the cover.', 'f_rewards': 'Your rewards.', 'f_saved': 'One saved report.', 'f_event': 'Settings of one event.', 'f_players': 'The list of who is who.',
 'p_fit_screen': 'Adapts the screenshots of another phone.', 'p_recalc': 'Calculates the formulas and looks for errors.', 'p_make_pdf': 'Makes the PDF.', 'p_build_excel': 'Builds the Excel from what is saved.', 'p_kit_page': 'Makes this page.'},
 'es': {
 'lang': 'es', 'eyebrow': 'Reino #{kingdom} · [{tag}] {name}',
 'steps': 'Pasos', 'start': 'Frase de arranque', 'covers': 'Portadas', 'rules': 'Reglas', 'settings': 'Tus ajustes', 'excel': 'Excel', 'trouble': 'Problemas', 'check': 'Revisión', 'saved': 'Guardados', 'list': 'Lista', 'files': 'Archivos',
 'steps_h': 'Paso a paso', 'start_h': 'Frase de arranque (chat nuevo)', 'start_t': 'Mensaje para copiar', 'start_s': 'Una línea + las capturas. Claude encuentra este kit solo.', 'copy': 'Copiar', 'copied': 'Copiado', 'selected': 'Selecciona y copia',
 'covers_h': 'Tus portadas', 'nocover': 'Aún sin portada', 'nocover_d': 'El prompt para hacerla está en el repositorio. Envíasela a Claude cuando la tengas.', 'base': 'Base', 'latest': 'Último', 'latest_h': 'Último informe', 'l1': 'Portada', 'l2': 'Página siguiente',
 'rules_h': 'Reglas fijas', 'rule': 'Regla', 'detail': 'Detalle', 'settings_h': 'Tus ajustes', 'settings_s': 'Lo que decidiste para tu alianza. Para cambiar algo, díselo a Claude.', 'setting': 'Ajuste', 'value': 'Valor', 'none': 'Ninguno', 'yes': 'Sí', 'no': 'No',
 'excel_h': 'El Excel, hoja por hoja', 'sheet': 'Hoja', 'content': 'Qué contiene', 'trouble_h': 'Problemas frecuentes', 'problem': 'Problema', 'fix': 'Solución', 'check_h': 'Revisión antes de compartir',
 'saved_h': 'Informes guardados', 'saved_s': 'El Excel sale de estos archivos. Para corregir uno antiguo, dile a Claude qué está mal.', 'nosaved': 'Aún no hay nada guardado.', 'date': 'Fecha', 'summary': 'Resumen', 'players': 'jugadores', 'legion': 'Legión', 'won': 'victoria', 'lost': 'derrota', 'tie': 'empate',
 'list_h': 'La lista', 'files_h': 'Archivos y scripts', 'files_s': 'Toca uno para verlo. No los borres: Claude usa los ajustes y lo guardado. Los scripts son una copia para leer.', 'file': 'Archivo', 'does': 'Qué es', 'pick': 'Elige un archivo de la tabla', 'pick_s': 'Aparece aquí.', 'loading': 'Cargando…', 'failed': 'No se pudo cargar.',
 'f_alliance': 'Tu alianza, tu reino y el idioma.', 'f_names': 'Nombres del juego y el Player de cada uno.', 'f_kit': 'Tus ajustes y dónde va cada texto en la portada.', 'f_rewards': 'Tus recompensas.', 'f_saved': 'Un informe guardado.', 'f_event': 'Ajustes de un evento.', 'f_players': 'La lista de quién es quién.',
 'p_fit_screen': 'Adapta las capturas de otro móvil.', 'p_recalc': 'Calcula las fórmulas y busca errores.', 'p_make_pdf': 'Hace el PDF.', 'p_build_excel': 'Hace el Excel con lo guardado.', 'p_kit_page': 'Hace esta página.'}}
E = lambda v: html.escape(str(v))


def num(v): return f'{v:,}' if isinstance(v, (int, float)) else E(v)


def show(v, T):
    if v is None or v == [] or v == {} or v == '': return T['none']
    if isinstance(v, bool): return T['yes'] if v else T['no']
    if isinstance(v, list): return ' / '.join(E(x) for x in v) if all(isinstance(x, (int, float)) for x in v) else ', '.join(E(x) for x in v)
    return num(v)


# one line per saved file: (date, summary). A new event adds its own reader here; without one, only the date is shown.
def r_week(d, T, tag):
    done = [x for x in d.get('days', []) if x.get('rows')]
    top = max(d['total'], key=lambda r: r[3]) if d.get('total') else None
    return E(d.get('range') or d.get('dates', '')), ' · '.join(E(x.get('stage', '')) for x in done) + (f' — #1 {E(top[2])} ({num(top[3])})' if top else '')
def r_garrison(d, T, tag):
    return E(d['date']), ' · '.join(f'{E(b["name"])} ({len(b.get("players", []))} {T["players"]})' for b in d.get('buildings', []))
def r_swordland(d, T, tag):
    out = []
    for n, l in sorted(d.get('legions', {}).items()):
        p = l.get('points')
        if p and len(p) == 2: out.append(f'{T["legion"]} {n}: {num(p[0])} – {num(p[1])} ({T["won"] if p[0] > p[1] else T["lost"] if p[0] < p[1] else T["tie"]})')
    return E(d['date']), f'{E(str(d.get("event", "")).title())}' + (' · ' if out else '') + ' · '.join(out)
def r_tri(d, T, tag):
    out = []
    for n, l in sorted(d.get('legions', {}).items()):
        al = [a for a in l.get('alliances', []) if isinstance(a, dict)]
        pts = lambda a: a.get('points') or 0
        me = next((a for a in al if a.get('tag') == tag), None)
        if me: out.append(f'{T["legion"]} {n}: #{1 + sum(pts(a) > pts(me) for a in al)} · {num(pts(me))}')
        else: out.append(f'{T["legion"]} {n}')
    return E(d['date']), ' · '.join(out)
def r_edition(d, T, tag):
    pod = ', '.join(E(r[0]) for r in d.get('personal', [])[:3])
    return f'{E(d["start"])} → {E(d.get("end", ""))}', f'#{E(d.get("alliance_rank", "?"))} · {num(d.get("alliance_points", ""))} · {pod}'
def r_stage(d, T, tag):
    pod = ', '.join(E(r[1]) for r in d.get('rows', [])[:3])
    return E(d.get('date') or 'Total'), (E(d.get('stage', '')) + ' — ' if d.get('stage') else '') + pod
def r_awards(d, T, tag):
    g = d.get('grants', {}); first = ', '.join(E(r[2]) for r in g.get('G', []))
    return E(d['castle_battle']), ' · '.join(x for x in (E(d.get('king', '')), ' / '.join(str(len(g.get(a, []))) for a in 'GKS'), first) if x)
READ = {'awards': r_awards, 'week': r_week, 'garrison': r_garrison, 'swordland': r_swordland, 'tri': r_tri, 'edition': r_edition, 'stage': r_stage}


def texts(kit, ev, lang):
    p = os.path.join(kit, 'config', 'page_texts.json'); en = {**UI['en'], **ev['en']}
    if os.path.exists(p): return {**en, **json.load(open(p, encoding='utf-8'))}
    l = (lang or 'English').strip().lower()
    if l.startswith(('es', 'span', 'cast')): return {**en, **UI['es'], **ev['es']}
    if not l.startswith('en'): print(f'WARNING: no built-in page texts for "{lang}": page in English until config/page_texts.json is added (see --texts)')
    return en


def latest(kit, pdf):
    """first two pages of the delivered PDF -> assets/latest_1.jpg, latest_2.jpg (only the top of a long page)"""
    from PIL import Image
    tmp = '/tmp/_kitpdf'; os.makedirs(os.path.join(kit, 'assets'), exist_ok=True)
    for f in glob.glob(tmp + '*'): os.remove(f)
    try: subprocess.run(['pdftoppm', '-r', '60', '-l', '2', '-png', pdf, tmp], check=True)
    except (OSError, subprocess.CalledProcessError): print('WARNING: the PDF could not be drawn: page without the latest report'); return
    for i, f in enumerate(sorted(glob.glob(tmp + '*.png')), 1):
        im = Image.open(f).convert('RGB'); im = im.crop((0, 0, im.width, min(im.height, int(im.width * 1.6))))
        im.thumbnail((640, 1100)); im.save(os.path.join(kit, 'assets', f'latest_{i}.jpg'), quality=85)


def build(kit, lang=None, pdf=None):
    if pdf: latest(kit, pdf)
    ev = json.load(open(os.path.join(SKILL, 'data', 'kit_page.json'), encoding='utf-8'))
    has = lambda p: os.path.exists(os.path.join(kit, p))
    rd = lambda p, d=None: json.load(open(os.path.join(kit, p), encoding='utf-8')) if has(p) else d
    ls = lambda p: sorted(os.path.relpath(f, kit).replace(os.sep, '/') for f in glob.glob(os.path.join(kit, p), recursive=True) if os.path.isfile(f))
    cfg = rd('config/alliance.json', {}); al = cfg.get('alliance', {}); k = rd('kit.json', {}); tag = al.get('tag', '')
    T = texts(kit, ev, lang or cfg.get('page_language') or cfg.get('reply_language'))
    title = ev['kit'] + (f' [{tag}]' if tag else ''); eyebrow = T['eyebrow'] if tag else T.get('eyebrow_plain', 'Kingshot')
    for a, b in (('kingdom', al.get('kingdom', '')), ('tag', tag), ('name', al.get('name', ''))): eyebrow = eyebrow.replace('{' + a + '}', E(b))
    os.makedirs(os.path.join(kit, 'scripts'), exist_ok=True)
    scripts = sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(HERE, '*.py')))
    for s in scripts: shutil.copy(os.path.join(HERE, s + '.py'), os.path.join(kit, 'scripts', s + '.py.txt'))
    steps = lambda rows: '<ol class="steps">' + ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in rows) + '</ol>'
    table = lambda h, rows: '<div class="tablewrap"><table><tr>' + ''.join(f'<th>{x}</th>' for x in h) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{"<strong>" + c + "</strong>" if i == 0 else c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</table></div>'
    def fig(src, tg, t, desc=''):
        im = f'<div class="img"><img src="{E(src)}" alt="{t}" loading="lazy"></div>' if src else ''
        return f'<figure class="card">{im}<figcaption><span class="tag">{tg}</span><strong>{t}</strong>{desc}</figcaption></figure>'
    S = {}
    S['steps'] = f'<p class="sub">{T["steps_s"]}</p>' + steps(T['step_list'])
    S['start'] = f'<details class="code" open><summary><strong>{T["start_t"]}</strong><span>{T["start_s"]}</span></summary><div class="codewrap"><button class="copy" data-target="p1" type="button">{T["copy"]}</button><pre id="p1" class="wrapit">{T["start_msg"]}</pre></div></details>'
    if ev.get('covers'):
        cv = [f for g in ev['covers'] for f in ls(g) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))][:12]
        figs = [fig(f, T['base'], E(os.path.splitext(os.path.basename(f))[0].replace('_', ' ')), f'<code>{E(f)}</code>') for f in cv] or [fig('', T['base'], T['nocover'], f'<span>{T["nocover_d"]}</span>')]
        S['covers'] = f'<p class="sub">{T["covers_s"]}</p><div class="grid">{"".join(figs)}</div>'
        lt = [fig(p, T['latest'], T[t]) for p, t in (('assets/latest_1.jpg', 'l1'), ('assets/latest_2.jpg', 'l2')) if has(p)]
        if lt: S['covers'] += f'<h3>{T["latest_h"]}</h3><div class="grid">{"".join(lt)}</div>'
    S['rules'] = table((T['rule'], T['detail']), T['rule_list'])
    if ev.get('settings'):
        rows = []
        for i, path in enumerate(ev['settings']):
            v = k
            for q in path.split('.'): v = v.get(q) if isinstance(v, dict) else None
            rows.append((T['setting_list'][i], show(v, T)))
        S['settings'] = f'<p class="sub">{T["settings_s"]}</p>' + table((T['setting'], T['value']), rows)
    if T.get('sheet_list'): S['excel'] = (f'<p class="sub">{T["excel_s"]}</p>' if T.get('excel_s') else '') + table((T['sheet'], T['content']), T['sheet_list'])
    S['trouble'] = table((T['problem'], T['fix']), T['trouble_list'])
    S['check'] = steps(T['check_list'])
    files = [[p, T[t]] for p, t in (('config/alliance.json', 'f_alliance'), ('config/names.json', 'f_names'), ('kit.json', 'f_kit'), ('players.csv', 'f_players')) if has(p)]
    files += [[p, T['f_rewards']] for p in ls('data/*.json')] + [[p, T['f_event']] for p in ls('events/*/event.json')]
    if ev.get('saved'):
        rows = []
        for g in ev['saved']:
            for p in reversed(ls(g['files'])):
                files.append([p, T['f_saved']])
                try: a, b = READ[g['read']](rd(p), T, tag)
                except Exception as x: a, b = E(os.path.splitext(os.path.basename(p))[0].split('_', 1)[-1]), ''; print(f'  note: {p} without summary ({x!r})')
                rows.append((a, b))
        S['saved'] = f'<p class="sub">{T["saved_s"]}</p>' + table((T['date'], T['summary']), rows) if rows else f'<p class="sub">{T["nosaved"]}</p>'
    if ev.get('list') and has(ev['list']):
        R = list(csv.reader(open(os.path.join(kit, ev['list']), encoding='utf-8-sig')))
        S['list'] = f'<p class="sub">{len(R) - 1} {T["players"]}</p>' + table([E(c) for c in R[0]], [[E(c) for c in r] for r in R[1:] if any(r)])
    files += [['scripts/' + s + '.py.txt', T.get('p_' + s, '')] for s in scripts]
    S['files'] = f'<p class="sub">{T["files_s"]}</p><div class="tablewrap"><table id="kitlist"><tr><th>{T["file"]}</th><th>{T["does"]}</th></tr></table></div><details class="code" id="kitview"><summary><strong id="kittitle">{T["pick"]}</strong><span id="kitdesc">{T["pick_s"]}</span></summary><div class="codewrap"><button class="copy" data-target="kitcode" type="button">{T["copy"]}</button><pre id="kitcode"></pre></div></details>'
    order = [s for s in ('steps', 'start', 'list', 'covers', 'rules', 'settings', 'excel', 'trouble', 'check', 'saved', 'files') if s in S]
    body = f'<header><span class="eyebrow">{eyebrow}</span><h1>{E(title)}</h1><p class="lede">{T["lede"]}</p><nav>{"".join(f"""<a href="#{s}">{T[s]}</a>""" for s in order)}</nav></header>\n' + \
        ''.join(f'<section id="{s}"><h2>{T[s + "_h"]}</h2>{S[s]}</section>\n' for s in order)
    tpl = open(os.path.join(SKILL, 'data', 'kit_page.html'), encoding='utf-8').read()
    js = json.dumps({'files': files, **{q: T[q] for q in ('copy', 'copied', 'selected', 'loading', 'failed')}}, ensure_ascii=False).replace('<', '\\u003c')
    for a, b in (('%LANG%', T['lang']), ('%TITLE%', E(title)), ('%BODY%', body), ('%DATA%', js)): tpl = tpl.replace(a, b)
    open(os.path.join(kit, 'index.html'), 'w', encoding='utf-8').write(tpl)
    out = [p for p in ls('**/*') if '__pycache__' not in p]
    print('kit page:', T['lang'], '| files to publish:', ', '.join(out))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda n: a[a.index(n) + 1] if n in a else None
    if a and a[0] == '--texts':
        ev = json.load(open(os.path.join(SKILL, 'data', 'kit_page.json'), encoding='utf-8')); print(json.dumps({**UI['en'], **ev['en']}, ensure_ascii=False, indent=1))
    else: build(a[0], opt('--lang'), opt('--pdf'))
