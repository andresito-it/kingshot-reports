"""Build index.html of the user's kit: the page they see when they open "Tech Contribution Kit [TAG]".

usage:  python3 kit_page.py /home/claude/kit            writes index.html + scripts/*.txt and prints the files to publish
        python3 kit_page.py --texts > page_texts.json   the English texts, to translate them into another language

Language of the page: "page_language" of config/alliance.json, or "reply_language" if it is missing.
English and Spanish are built in. Any other language: translate the VALUES of --texts (keep the keys, the <code>
tags and the {placeholders}) and save them in the kit as config/page_texts.json; it is then used every week.
run_week.py calls build() at the end of every week, so the page always shows the latest week.
The scripts copied to the kit are only for reading: the skill always runs its own.
"""
import json, os, sys, glob, html, shutil, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
SCRIPTS = ['run_week', 'mail_stitch', 'build_excel', 'recalc', 'tech_pdf', 'stamp', 'kit_page']
EN = {
 'lang': 'en', 'eyebrow': 'Kingdom #{kingdom} · [{tag}] {name}',
 'lede': 'Weekly report <strong>Weekly Alliance Tech Contribution</strong>: you send the screenshots of the mail and get the cumulative Excel and the PDF. This page keeps your cover, your weeks and your settings.',
 'n_steps': 'Steps', 'n_start': 'First message', 'n_pdf': 'PDF', 'n_excel': 'Excel', 'n_rules': 'Rules', 'n_check': 'Check', 'n_weeks': 'Weeks', 'n_files': 'Files',
 'steps_h': 'Steps every week', 'steps_s': 'Only the ranking of the mail (fixed data). Two loose files with the same name: <code>{prefix}_&lt;dates&gt;</code>. The reports are in English.',
 's1': 'Open the mail on Monday', 's1d': 'The game sends it when the week ends. The report covers Monday to Sunday before the date of the mail.',
 's2': 'Take the screenshots', 's2d': 'From "No. 1" down to the last player and the "Expires in" line. Let them overlap; the order does not matter.',
 's3': 'Send them in a new chat', 's3d': 'With the message below. Claude finds this kit by itself.',
 's4': 'Answer the names', 's4d': 'Claude asks once, at the end, about names it has not seen: a new player, or someone who changed name.',
 's5': 'Get the PDF and the Excel', 's5d': 'Claude saves the week here, so the next report continues from it.',
 'start_h': 'First message (new chat)', 'start_t': 'Message to copy', 'start_s': 'One line + the screenshots of the mail.', 'start_msg': 'Weekly tech of last week', 'copy': 'Copy', 'copied': 'Copied', 'selected': 'Select and copy',
 'pdf_h': 'PDF', 'pdf_s': 'Page 1: the cover with the dates. Page 2: the ranking of the mail as one long page, as wide as the cover.',
 'cover': 'Your cover', 'cover_d': 'Without a date: the dates are written on it every week.', 'nocover': 'No cover yet', 'nocover_d': 'A plain cover with your alliance and the dates is used. Send Claude an empty cover whenever you have one.',
 'ex_cover': 'Latest cover', 'ex_top': 'It starts at "No. 1"', 'ex_top_d': 'No phone bar and no mail header.', 'ex_bot': 'It ends at the last player', 'ex_bot_d': 'No "Delete" button.', 'tag_base': 'Base', 'tag_last': 'Latest week', 'tag_p2': 'Page 2',
 'excel_h': 'Cumulative Excel', 'excel_s': 'One workbook that grows every week. It is always rebuilt from the weeks saved here.', 'sheet': 'Sheet', 'content': 'What it shows',
 'x1': 'The ranking of the week: rank, Player, in-game name, points, rewards, comparison with the previous appearance, weeks in the ranking and streak.',
 'x2': 'One row per player: weeks at #1, Top 3, Top 10 and Top 25, best and average rank, points, gems and coins, streaks.',
 'x3': 'Records of weeks in a row, and the streaks that are still running.', 'x4': 'Rank and points per week of 8 players.', 'x5': 'One row per week: total, average, #1 and #2, last place, who enters and leaves.', 'x6': 'Every player in every week.', 'x7': 'Optional: every in-game name and its Player.',
 'rules_h': 'Fixed rules', 'rank': 'Rank', 'gems': 'Gems', 'coins': 'Coins',
 'r1': 'One person = one Player, whatever name they use in the game that week.', 'r2': 'Names that look alike are never merged without asking.', 'r3': 'Your own row is never highlighted.', 'r4': 'A week that is not comparable can be left out of the statistics: just tell Claude.',
 'check_h': 'Check before sharing', 'c1': 'Dates', 'c1d': 'The cover shows the Monday and the Sunday of that week.', 'c2': 'Ranking', 'c2d': 'The page goes from "No. 1" to the last player, with no arrows or marks.', 'c3': 'Names', 'c3d': 'The Excel shows each player under their usual name.',
 'weeks_h': 'Weeks saved', 'week': 'Week', 'players': 'Players', 'podium': 'Podium', 'notcounted': 'not counted',
 'files_h': 'Files and scripts', 'files_s': 'Tap one to see it. Do not delete them: Claude uses the settings and the weeks. The scripts are a copy to read.', 'file': 'File', 'does': 'What it is', 'pick': 'Choose a file from the table', 'pick_s': 'It appears here.', 'loading': 'Loading…', 'failed': 'It could not be loaded.',
 'f_alliance': 'Your alliance, kingdom and language.', 'f_names': 'In-game names and the Player they belong to.', 'f_kit': 'Position of the dates on the cover and settings of the PDF.', 'f_week': 'One week of the ranking.',
 'p_run_week': 'The whole week in one command.', 'p_mail_stitch': 'Joins the screenshots and avoids the arrows of the mail.', 'p_build_excel': 'Builds the Excel from the saved weeks.', 'p_recalc': 'Calculates the formulas and looks for errors.', 'p_tech_pdf': 'Makes the PDF.', 'p_stamp': 'Writes the dates on the cover.', 'p_kit_page': 'Makes this page.',
}
ES = {
 'lang': 'es', 'eyebrow': 'Reino #{kingdom} · [{tag}] {name}',
 'lede': 'Informe semanal <strong>Weekly Alliance Tech Contribution</strong>: envías las capturas del correo y salen el Excel acumulado y el PDF. Esta página guarda tu portada, tus semanas y tus ajustes.',
 'n_steps': 'Pasos', 'n_start': 'Frase de arranque', 'n_pdf': 'PDF', 'n_excel': 'Excel', 'n_rules': 'Reglas', 'n_check': 'Revisión', 'n_weeks': 'Semanas', 'n_files': 'Archivos',
 'steps_h': 'Pasos de cada semana', 'steps_s': 'Solo el ranking del correo (datos fijos). Dos archivos sueltos con el mismo nombre: <code>{prefix}_&lt;fechas&gt;</code>. Los informes van en inglés.',
 's1': 'Abre el correo el lunes', 's1d': 'El juego lo envía al acabar la semana. El informe es de lunes a domingo antes de la fecha del correo.',
 's2': 'Haz las capturas', 's2d': 'Desde «No. 1» hasta el último jugador y la línea «Expires in». Que se solapen un poco; el orden da igual.',
 's3': 'Envíalas en un chat nuevo', 's3d': 'Con la frase de abajo. Claude encuentra este kit solo.',
 's4': 'Responde a los nombres', 's4d': 'Claude pregunta una vez, al final, por los nombres que no conoce: un jugador nuevo o alguien que se cambió el nombre.',
 's5': 'Recibe el PDF y el Excel', 's5d': 'Claude guarda la semana aquí, y el siguiente informe continúa desde ella.',
 'start_h': 'Frase de arranque (chat nuevo)', 'start_t': 'Mensaje para copiar', 'start_s': 'Una línea + las capturas del correo.', 'start_msg': 'Weekly tech de la semana pasada', 'copy': 'Copiar', 'copied': 'Copiado', 'selected': 'Selecciona y copia',
 'pdf_h': 'PDF', 'pdf_s': 'Página 1: la portada con las fechas. Página 2: el ranking del correo en una sola página larga, del ancho de la portada.',
 'cover': 'Tu portada', 'cover_d': 'Sin fecha: las fechas se escriben encima cada semana.', 'nocover': 'Aún sin portada', 'nocover_d': 'Se usa una portada sencilla con tu alianza y las fechas. Envía a Claude una portada vacía cuando la tengas.',
 'ex_cover': 'Última portada', 'ex_top': 'Empieza en «No. 1»', 'ex_top_d': 'Sin barra del móvil ni cabecera del correo.', 'ex_bot': 'Termina en el último jugador', 'ex_bot_d': 'Sin el botón «Delete».', 'tag_base': 'Base', 'tag_last': 'Última semana', 'tag_p2': 'Página 2',
 'excel_h': 'Excel acumulado', 'excel_s': 'Un libro que crece cada semana. Siempre se rehace a partir de las semanas guardadas aquí.', 'sheet': 'Hoja', 'content': 'Qué contiene',
 'x1': 'El ranking de la semana: puesto, Player, nombre en el juego, puntos, recompensas, comparación con la última aparición, semanas en el ranking y racha.',
 'x2': 'Una fila por jugador: semanas en #1, Top 3, Top 10 y Top 25, mejor puesto y puesto medio, puntos, gemas y monedas, rachas.',
 'x3': 'Récords de semanas seguidas y las rachas que siguen activas.', 'x4': 'Puesto y puntos por semana de 8 jugadores.', 'x5': 'Una fila por semana: total, media, #1 y #2, último puesto, quién entra y quién sale.', 'x6': 'Todos los jugadores en todas las semanas.', 'x7': 'Opcional: cada nombre del juego y su Player.',
 'rules_h': 'Reglas fijas', 'rank': 'Puesto', 'gems': 'Gemas', 'coins': 'Monedas',
 'r1': 'Una persona = un Player, use el nombre que use en el juego esa semana.', 'r2': 'Los nombres parecidos nunca se juntan sin preguntar.', 'r3': 'Tu fila nunca se resalta.', 'r4': 'Una semana que no sea comparable se puede dejar fuera de las estadísticas: díselo a Claude.',
 'check_h': 'Revisión antes de compartir', 'c1': 'Fechas', 'c1d': 'La portada muestra el lunes y el domingo de esa semana.', 'c2': 'Ranking', 'c2d': 'La página va de «No. 1» al último jugador, sin flechas ni manchas.', 'c3': 'Nombres', 'c3d': 'El Excel muestra a cada jugador con su nombre de siempre.',
 'weeks_h': 'Semanas guardadas', 'week': 'Semana', 'players': 'Jugadores', 'podium': 'Podio', 'notcounted': 'no cuenta',
 'files_h': 'Archivos y scripts', 'files_s': 'Toca uno para verlo. No los borres: Claude usa los ajustes y las semanas. Los scripts son una copia para leer.', 'file': 'Archivo', 'does': 'Qué es', 'pick': 'Elige un archivo de la tabla', 'pick_s': 'Aparece aquí.', 'loading': 'Cargando…', 'failed': 'No se pudo cargar.',
 'f_alliance': 'Tu alianza, tu reino y el idioma.', 'f_names': 'Nombres del juego y el Player de cada uno.', 'f_kit': 'Posición de las fechas en la portada y ajustes del PDF.', 'f_week': 'Una semana del ranking.',
 'p_run_week': 'La semana entera en un comando.', 'p_mail_stitch': 'Une las capturas y evita las flechas del correo.', 'p_build_excel': 'Hace el Excel con las semanas guardadas.', 'p_recalc': 'Calcula las fórmulas y busca errores.', 'p_tech_pdf': 'Hace el PDF.', 'p_stamp': 'Escribe las fechas en la portada.', 'p_kit_page': 'Hace esta página.',
}


def texts(kit, lang):
    p = os.path.join(kit, 'config', 'page_texts.json')
    if os.path.exists(p): return {**EN, **json.load(open(p, encoding='utf-8'))}
    l = (lang or 'English').strip().lower()
    if l.startswith(('es', 'span', 'cast')): return ES
    if not l.startswith('en'): print(f'WARNING: no built-in page texts for "{lang}": page in English until config/page_texts.json is added (see --texts)')
    return EN


def build(kit):
    rd = lambda p, d=None: json.load(open(os.path.join(kit, p), encoding='utf-8')) if os.path.exists(os.path.join(kit, p)) else d
    cfg = rd('config/alliance.json', {}); al = cfg.get('alliance', {}); k = rd('kit.json', {})
    T = dict(texts(kit, cfg.get('page_language') or cfg.get('reply_language')))
    e = lambda v: html.escape(str(v))
    fill = {'kingdom': e(al.get('kingdom', '')), 'tag': e(al.get('tag', '')), 'name': e(al.get('name', '')),
            'prefix': e(k.get('file_prefix', 'Weekly_Alliance_Tech_Contribution'))}
    for q in ('eyebrow', 'steps_s'):
        for a, b in fill.items(): T[q] = T[q].replace('{' + a + '}', b)
    os.makedirs(os.path.join(kit, 'scripts'), exist_ok=True)
    for s in SCRIPTS: shutil.copy(os.path.join(HERE, s + '.py'), os.path.join(kit, 'scripts', s + '.py.txt'))
    rw = rd('data/rewards.json') or json.load(open(os.path.join(SKILL, 'data', 'rewards.json'), encoding='utf-8'))
    has = lambda p: os.path.exists(os.path.join(kit, p))
    covers = sorted(glob.glob(os.path.join(kit, 'covers', 'cover_tech_*')))
    def fig(src, tag, title, desc=''):
        im = f'<div class="img"><img src="{e(src)}" alt="{e(title)}" loading="lazy"></div>' if src else ''
        return f'<figure class="card">{im}<figcaption><span class="tag">{tag}</span><strong>{title}</strong>' + (f'<span>{desc}</span>' if desc else '') + '</figcaption></figure>'
    figs = [fig('covers/' + os.path.basename(covers[0]), T['tag_base'], T['cover'], T['cover_d']) if covers else fig('', T['tag_base'], T['nocover'], T['nocover_d'])]
    for p, tag, a, b in (('assets/latest_cover.jpg', 'tag_last', 'ex_cover', None), ('assets/latest_top.jpg', 'tag_p2', 'ex_top', 'ex_top_d'), ('assets/latest_bottom.jpg', 'tag_p2', 'ex_bot', 'ex_bot_d')):
        if has(p): figs.append(fig(p, T[tag], T[a], T[b] if b else ''))
    steps = lambda ids: '<ol class="steps">' + ''.join(f'<li><strong>{T[i]}</strong><span>{T[i + "d"]}</span></li>' for i in ids) + '</ol>'
    sheets = [('Latest Ranking', 'x1'), ('Hall of Fame', 'x2'), ('Streaks', 'x3'), ('Charts', 'x4'), ('Weekly Summary', 'x5'), ('Rank / Points History', 'x6'), ('Names', 'x7')]
    weeks = ''; files = [['config/alliance.json', T['f_alliance']]]
    if has('config/names.json'): files.append(['config/names.json', T['f_names']])
    files.append(['kit.json', T['f_kit']])
    for p in sorted(glob.glob(os.path.join(kit, 'history', 'week_*.json')), reverse=True):
        w = json.load(open(p, encoding='utf-8')); s = dt.date.fromisoformat(w['start']); z = s + dt.timedelta(days=6)
        pod = ' · '.join(e(r[2] if len(r) > 2 else r[0]) for r in w['top'][:3])
        weeks += f'<tr><td class="num">{s} → {z}</td><td class="num">{len(w["top"])}</td><td>{pod}{" (" + T["notcounted"] + ")" if w.get("excluded") else ""}</td></tr>'
        files.append(['history/' + os.path.basename(p), T['f_week']])
    files += [['scripts/' + s + '.py.txt', T['p_' + s]] for s in SCRIPTS]
    rng = lambda r: f'#{r["from"]}' if r['from'] == r['to'] else f'#{r["from"]}–{r["to"]}'
    rew = ''.join(f'<tr><td>{rng(r)}</td><td class="num">{r["gems"]:,}</td><td class="num">{r["coins"]:,}</td></tr>' for r in rw['rewards'])
    nav = ''.join(f'<a href="#{i}">{T["n_" + i]}</a>' for i in ('steps', 'start', 'pdf', 'excel', 'rules', 'check', 'weeks', 'files'))
    name = f'Tech Contribution Kit [{fill["tag"]}]'
    body = f'''<header><span class="eyebrow">{T['eyebrow']}</span><h1>{name}</h1><p class="lede">{T['lede']}</p><nav>{nav}</nav></header>
<section id="steps"><h2>{T['steps_h']}</h2><p class="sub">{T['steps_s']}</p>{steps(['s1', 's2', 's3', 's4', 's5'])}</section>
<section id="start"><h2>{T['start_h']}</h2><details class="code" open><summary><strong>{T['start_t']}</strong><span>{T['start_s']}</span></summary><div class="codewrap"><button class="copy" data-target="p1" type="button">{T['copy']}</button><pre id="p1" class="wrapit">{T['start_msg']}</pre></div></details></section>
<section id="pdf"><h2>{T['pdf_h']}</h2><p class="sub">{T['pdf_s']}</p><div class="grid">{''.join(figs)}</div></section>
<section id="excel"><h2>{T['excel_h']}</h2><p class="sub">{T['excel_s']}</p><div class="tablewrap"><table><tr><th>{T['sheet']}</th><th>{T['content']}</th></tr>{''.join(f'<tr><td><strong>{a}</strong></td><td>{T[b]}</td></tr>' for a, b in sheets)}</table></div></section>
<section id="rules"><h2>{T['rules_h']}</h2><div class="tablewrap"><table><tr><th>{T['rank']}</th><th>{T['gems']}</th><th>{T['coins']}</th></tr>{rew}</table></div><ul class="l">{''.join(f'<li>{T[r]}</li>' for r in ('r1', 'r2', 'r3', 'r4'))}</ul></section>
<section id="check"><h2>{T['check_h']}</h2>{steps(['c1', 'c2', 'c3'])}</section>
<section id="weeks"><h2>{T['weeks_h']}</h2><div class="tablewrap"><table><tr><th>{T['week']}</th><th>{T['players']}</th><th>{T['podium']}</th></tr>{weeks}</table></div></section>
<section id="files"><h2>{T['files_h']}</h2><p class="sub">{T['files_s']}</p><div class="tablewrap"><table id="kitlist"><tr><th>{T['file']}</th><th>{T['does']}</th></tr></table></div>
<details class="code" id="kitview"><summary><strong id="kittitle">{T['pick']}</strong><span id="kitdesc">{T['pick_s']}</span></summary><div class="codewrap"><button class="copy" data-target="kitcode" type="button">{T['copy']}</button><pre id="kitcode"></pre></div></details></section>'''
    tpl = open(os.path.join(SKILL, 'data', 'kit_page.html'), encoding='utf-8').read()
    js = json.dumps({'files': files, **{q: T[q] for q in ('copy', 'copied', 'selected', 'loading', 'failed')}}, ensure_ascii=False).replace('<', '\\u003c')
    for a, b in (('%LANG%', T['lang']), ('%TITLE%', name), ('%BODY%', body), ('%DATA%', js)): tpl = tpl.replace(a, b)
    open(os.path.join(kit, 'index.html'), 'w', encoding='utf-8').write(tpl)
    out = sorted(os.path.relpath(p, kit).replace(os.sep, '/') for p in glob.glob(os.path.join(kit, '**', '*'), recursive=True) if os.path.isfile(p))
    print('kit page:', T['lang'], '| files to publish:', ', '.join(out))
    return out


if __name__ == '__main__':
    if sys.argv[1] == '--texts': print(json.dumps(EN, ensure_ascii=False, indent=1))
    else: build(sys.argv[1])
