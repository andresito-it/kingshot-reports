"""Build index.html of the user's kit: the page they see when they open "Bear Hunt Kit [TAG]".

usage:  python3 kit_page.py /home/claude/kit            writes index.html + scripts/*.txt and prints the files to publish
        python3 kit_page.py --texts > page_texts.json   the English texts, to translate them into another language

Language of the page: "page_language" of config/alliance.json, or "reply_language" if it is missing.
English and Spanish are built in. Any other language: translate the VALUES of --texts (keep the keys, the <code>
tags and the {placeholders}) and save them in the kit as config/page_texts.json; it is then used every time.
Run it after every bear and after any change of the kit, and publish every file it prints.
The scripts copied to the kit are only for reading: the skill always runs its own.
"""
import json, os, sys, glob, html, shutil, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
SCRIPTS = ['bear_pdf', 'make_template', 'build_excel', 'recalc', 'check_sums', 'stamp', 'recolor_own_row', 'covered_row',
           'rebuild_rows', 'build_mega_excel', 'kit_page']
SECTIONS = ('steps', 'start', 'covers', 'templates', 'rules', 'guests', 'tiers', 'excel', 'trouble', 'check', 'days', 'files')
EN = {
 'lang': 'en', 'eyebrow': 'Kingdom #{kingdom} · [{tag}] {name}',
 'lede': 'Everything fixed for your <strong>Bear Hunt</strong> reports: covers, page templates, rules, settings and every day saved. You send the screenshots of each bear and get its PDF, and the cumulative Excel when the day is complete.',
 'n_steps': 'A day', 'n_start': 'First message', 'n_covers': 'Covers', 'n_templates': 'Templates', 'n_rules': 'Rules', 'n_guests': 'Guests', 'n_tiers': 'Tiers', 'n_excel': 'Excel', 'n_trouble': 'Problems', 'n_check': 'Check', 'n_days': 'Days', 'n_files': 'Files',
 'steps_h': 'A Bear Hunt day', 'steps_s': 'One PDF per bear as soon as it arrives; the Excel when all the bears of the day are in. Loose files, always in English.',
 's1': 'Take the screenshots', 's1d': 'The Bear Hunt mail (Rallies and Total Alliance Damage) and the Damage Ranking from #1 to the last ranked player. Let them overlap a little.',
 's2': 'Send them in a new chat', 's2d': 'With the message below, one bear at a time and in any order. Claude finds this kit by itself.',
 's3': 'Claude checks the sum', 's3d': 'The damage of all the players must add up exactly to the total of the mail.',
 's4': 'Get the PDF of the bear', 's4d': 'Cover with the date and the ranking as one long page. The bear is saved here, so the next one can be done in another chat.',
 's5': 'Answer the names', 's5d': 'Claude asks once, at the end, about names it has not seen: a new player, or someone who changed name.',
 's6': 'Get the Excel', 's6d': 'With the last bear of the day: ranking, history, attendance, absent and new players.',
 'start_h': 'First message (new chat)', 'start_t': 'Message to copy', 'start_s': 'One line + the mail + the ranking. Change the number of the bear.', 'start_msg': 'Bear {bear} of today', 'copy': 'Copy', 'copied': 'Copied', 'selected': 'Select and copy',
 'covers_h': 'Empty covers', 'covers_s': 'Without a date: it is written on them every time, in the position saved in <code>kit.json</code>.',
 'nocover': 'No cover yet', 'nocover_d': 'A plain cover with your alliance and the date is used. Send Claude an empty cover whenever you have one.', 'cover_d': 'Empty cover; the date is written by the script.', 'tag_base': 'Base',
 'tpl_h': 'Templates of page 2', 'tpl_s': 'Header of each trap and empty rows. The rows of your screenshots are pasted on top and the page grows or shrinks to the players of the day: the number of rows in the file name is not a limit.',
 'tpl_d': 'Header + {n} empty rows.', 'ex_h': 'Latest report', 'ex_cover': 'Cover', 'ex_top': 'Start of the ranking', 'tag_last': 'Latest', 'game_trap': 'In the game it is Trap {n}.',
 'cards_d': 'In <code>templates/medal_cards/</code> there are empty gold, silver and bronze rows, used when your own green row is in the top 3.',
 'rules_h': 'Rules of the report', 'rule': 'Rule', 'detail': 'Detail',
 'r1': 'Players listed', 'r1d': 'Never unranked players or 0 damage. The bottom bar of whoever takes the screenshot is not shown.',
 'r2': 'Sum = mail', 'r2d': 'Exact. If only one listed player is missing from the total, they left before the mail: they stay listed, with a note.',
 'r3': 'Own account', 'r3d': 'Never highlighted: the green row gets its normal colour.',
 'r4': 'Names', 'r4d': 'One person = one Player, whatever name they use in the game. Names that look alike are never merged without asking.',
 'r5': 'Date', 'r5d': 'The one of the mail, not the day you send it.',
 'r6': 'Traps', 'r7': 'Two alliances', 'r7d': 'Bear 3 is played in [{farm}]: every player is marked as [{tag}] or [{farm}] in the Excel.',
 'guests_h': 'Guests from another alliance', 'guests_s': 'Players who join your bear for a day because they could not do their own. They stay listed, because they count in the mail total.',
 'g1': 'Name', 'g1d': 'Their real name, as always.', 'g2': 'Excel', 'g2d': 'Lavender row with "GUEST · TAG", a note in Data Check and in Notes &amp; Incidents, and out of Attendance and Absent &amp; New.', 'g3': 'Known guests', 'none': 'None yet.', 'where': 'Where', 'how': 'How',
 'tiers_h': 'Damage tiers', 'tiers_s': 'The game’s own ladder. The rewards of each one are in the Tier Rewards sheet.',
 'excel_h': 'Cumulative Excel', 'excel_s': 'One workbook that grows with every day: <code>{prefix}_&lt;date&gt;.xlsx</code>. It is always rebuilt from the days saved here.', 'sheet': 'Sheet', 'content': 'What it shows',
 'x1': 'Ranking of the latest event: % of the total, comparison with the previous one, movement and tier.', 'x2': 'One row per day: players, rallies, damage and averages of each bear, with charts.', 'x3': 'How often each player takes part, first and last time, total, average and best damage.', 'x4': 'The damage tiers of the game and what each one gives.', 'x5': 'One row per player and one column per event.', 'x6': 'Who was in the previous event and not in this one, and who is new or back.', 'x7': 'Optional: every in-game name and its Player.', 'x8': 'Listed damage against the mail, and the notes of each day.',
 'trouble_h': 'Common problems', 'problem': 'Problem', 'fix': 'What to do',
 't1': 'The sum does not match the mail', 't1d': 'A digit was misread or a screenshot is missing. Send the missing part of the ranking.',
 't2': 'A game message covers a row', 't2d': 'Send another screenshot if you still can. If not, Claude rebuilds the row.',
 't3': 'Someone in the mail is not in the ranking', 't3d': 'They left the alliance before the screenshot. The rank and damage of the mail are used.',
 't4': 'Another phone', 't4d': 'The first time, Claude measures where the rows are on your screenshots and saves that size.',
 'check_h': 'Check before sharing', 'c1': 'Date and trap', 'c1d': 'The cover shows the day of the mail and the right bear.', 'c2': 'Ranking', 'c2d': 'From #1 to the last player, with no repeated or cut rows, and nobody in green.', 'c3': 'Names', 'c3d': 'The Excel shows each player under their usual name.',
 'days_h': 'Days saved', 'day': 'Day', 'players': 'Players', 'total': 'Total damage', 'podium': 'Podium', 'nodays': 'No days saved yet.',
 'files_h': 'Files and scripts', 'files_s': 'Tap one to see it. Do not delete them: Claude uses the settings and the days. The scripts are a copy to read.', 'file': 'File', 'does': 'What it is', 'pick': 'Choose a file from the table', 'pick_s': 'It appears here.', 'loading': 'Loading…', 'failed': 'It could not be loaded.',
 'f_alliance': 'Your alliance, kingdom, traps and language.', 'f_names': 'In-game names and the Player they belong to.', 'f_kit': 'Position of the date on the cover and settings of the PDF.', 'f_day': 'The bears of one day.', 'f_mega': 'One Mega Bear.',
 'p_bear_pdf': 'Makes the PDF of a bear in one command.', 'p_make_template': 'Makes the empty page of a trap from your screenshots.', 'p_build_excel': 'Builds the Excel from the saved days.', 'p_recalc': 'Calculates the formulas and looks for errors.', 'p_check_sums': 'Checks that the players add up to the mail.', 'p_stamp': 'Writes the date on the cover.', 'p_recolor_own_row': 'Gives your green row its normal colour.', 'p_covered_row': 'Rebuilds a row covered by a game message.', 'p_rebuild_rows': 'Rebuilds the row of a player who already left.', 'p_build_mega_excel': 'Mega Bear Hall of Fame.', 'p_kit_page': 'Makes this page.',
}
ES = {
 'lang': 'es', 'eyebrow': 'Reino #{kingdom} · [{tag}] {name}',
 'lede': 'Todo lo fijo para hacer tus informes de <strong>Bear Hunt</strong>: portadas, plantillas, reglas, ajustes y todos los días guardados. Envías las capturas de cada bear y sale su PDF, y el Excel acumulado cuando el día está completo.',
 'n_steps': 'Flujo del día', 'n_start': 'Frase de arranque', 'n_covers': 'Portadas', 'n_templates': 'Plantillas', 'n_rules': 'Reglas', 'n_guests': 'Invitados', 'n_tiers': 'Tiers', 'n_excel': 'Excel', 'n_trouble': 'Problemas', 'n_check': 'Revisión', 'n_days': 'Días', 'n_files': 'Archivos',
 'steps_h': 'Flujo de un día', 'steps_s': 'Un PDF por bear en cuanto llega; el Excel cuando están todos los bears del día. Archivos sueltos, siempre en inglés.',
 's1': 'Haz las capturas', 's1d': 'El correo del Bear Hunt (Rallies y Total Alliance Damage) y el Damage Ranking desde el #1 hasta el último jugador con puesto. Que se solapen un poco.',
 's2': 'Envíalas en un chat nuevo', 's2d': 'Con la frase de abajo, un bear cada vez y en cualquier orden. Claude encuentra este kit solo.',
 's3': 'Claude comprueba la suma', 's3d': 'El daño de todos los jugadores tiene que dar exactamente el total del correo.',
 's4': 'Recibe el PDF del bear', 's4d': 'Portada con la fecha y el ranking en una sola página larga. El bear queda guardado aquí, y el siguiente se puede hacer en otro chat.',
 's5': 'Responde a los nombres', 's5d': 'Claude pregunta una vez, al final, por los nombres que no conoce: un jugador nuevo o alguien que se cambió el nombre.',
 's6': 'Recibe el Excel', 's6d': 'Con el último bear del día: ranking, histórico, asistencia, ausentes y nuevos.',
 'start_h': 'Frase de arranque (chat nuevo)', 'start_t': 'Mensaje para copiar', 'start_s': 'Una línea + el correo + el ranking. Cambia el número del bear.', 'start_msg': 'Bear {bear} de hoy', 'copy': 'Copiar', 'copied': 'Copiado', 'selected': 'Selecciona y copia',
 'covers_h': 'Portadas vacías', 'covers_s': 'Sin fecha: se escribe encima cada vez, en la posición guardada en <code>kit.json</code>.',
 'nocover': 'Aún sin portada', 'nocover_d': 'Se usa una portada sencilla con tu alianza y la fecha. Envía a Claude una portada vacía cuando la tengas.', 'cover_d': 'Portada vacía; la fecha la escribe el script.', 'tag_base': 'Base',
 'tpl_h': 'Plantillas de la página 2', 'tpl_s': 'Cabecera de cada trap y filas vacías. Encima se pegan las filas de tus capturas, y la página se alarga o se recorta según los jugadores del día: el número de filas del nombre no es un límite.',
 'tpl_d': 'Cabecera + {n} filas vacías.', 'ex_h': 'Último informe', 'ex_cover': 'Portada', 'ex_top': 'Principio del ranking', 'tag_last': 'Último', 'game_trap': 'En el juego es la Trap {n}.',
 'cards_d': 'En <code>templates/medal_cards/</code> están las filas vacías de oro, plata y bronce, que se usan cuando tu fila verde está en el top 3.',
 'rules_h': 'Reglas del informe', 'rule': 'Regla', 'detail': 'Detalle',
 'r1': 'Jugadores listados', 'r1d': 'Nunca sin puesto ni con 0 de daño. La barra de abajo de quien hace la captura no sale.',
 'r2': 'Suma = correo', 'r2d': 'Exacta. Si falta justo el daño de un jugador listado, se fue antes del correo: se deja listado, con una nota.',
 'r3': 'Cuenta propia', 'r3d': 'Nunca se resalta: la fila verde pasa a su color normal.',
 'r4': 'Nombres', 'r4d': 'Una persona = un Player, use el nombre que use en el juego. Los nombres parecidos nunca se juntan sin preguntar.',
 'r5': 'Fecha', 'r5d': 'La del correo, no la del día en que lo envías.',
 'r6': 'Traps', 'r7': 'Dos alianzas', 'r7d': 'El Bear 3 se juega en [{farm}]: en el Excel cada jugador lleva [{tag}] o [{farm}].',
 'guests_h': 'Invitados de otra alianza', 'guests_s': 'Jugadores que vienen un día porque no pueden hacer su oso. Se quedan en la lista, porque cuentan en el total del correo.',
 'g1': 'Nombre', 'g1d': 'Su nombre real, el de siempre.', 'g2': 'Excel', 'g2d': 'Fila en lila con «GUEST · TAG», nota en Data Check y en Notes &amp; Incidents, y fuera de Attendance y de Absent &amp; New.', 'g3': 'Invitados conocidos', 'none': 'Ninguno todavía.', 'where': 'Dónde', 'how': 'Cómo',
 'tiers_h': 'Escalera de tiers', 'tiers_s': 'La del propio juego. Lo que da cada uno está en la hoja Tier Rewards.',
 'excel_h': 'Excel acumulado', 'excel_s': 'Un libro que crece cada día: <code>{prefix}_&lt;fecha&gt;.xlsx</code>. Siempre se rehace a partir de los días guardados aquí.', 'sheet': 'Hoja', 'content': 'Qué contiene',
 'x1': 'Ranking del último evento: % del total, comparación con el anterior, movimiento y tier.', 'x2': 'Una fila por día: jugadores, rallies, daño y medias de cada bear, con gráficos.', 'x3': 'Cuánto participa cada jugador, primera y última vez, daño total, medio y mejor.', 'x4': 'Los tiers de daño del juego y lo que da cada uno.', 'x5': 'Una fila por jugador y una columna por evento.', 'x6': 'Quién estaba en el evento anterior y no en este, y quién es nuevo o vuelve.', 'x7': 'Opcional: cada nombre del juego y su Player.', 'x8': 'El daño listado frente al correo, y las notas de cada día.',
 'trouble_h': 'Problemas frecuentes', 'problem': 'Problema', 'fix': 'Solución',
 't1': 'La suma no cuadra con el correo', 't1d': 'Se leyó mal una cifra o falta una captura. Envía el trozo del ranking que falte.',
 't2': 'Un aviso del juego tapa una fila', 't2d': 'Envía otra captura si aún puedes. Si no, Claude rehace la fila.',
 't3': 'Alguien del correo no sale en el ranking', 't3d': 'Salió de la alianza antes de la captura. Valen el puesto y el daño del correo.',
 't4': 'Otro móvil', 't4d': 'La primera vez, Claude mide dónde están las filas en tus capturas y guarda ese tamaño.',
 'check_h': 'Revisión antes de compartir', 'c1': 'Fecha y trap', 'c1d': 'La portada muestra el día del correo y el bear correcto.', 'c2': 'Ranking', 'c2d': 'Del #1 al último jugador, sin filas repetidas ni cortadas, y nadie en verde.', 'c3': 'Nombres', 'c3d': 'El Excel muestra a cada jugador con su nombre de siempre.',
 'days_h': 'Días guardados', 'day': 'Día', 'players': 'Jugadores', 'total': 'Daño total', 'podium': 'Podio', 'nodays': 'Aún no hay días guardados.',
 'files_h': 'Archivos y scripts', 'files_s': 'Toca uno para verlo. No los borres: Claude usa los ajustes y los días. Los scripts son una copia para leer.', 'file': 'Archivo', 'does': 'Qué es', 'pick': 'Elige un archivo de la tabla', 'pick_s': 'Aparece aquí.', 'loading': 'Cargando…', 'failed': 'No se pudo cargar.',
 'f_alliance': 'Tu alianza, tu reino, los traps y el idioma.', 'f_names': 'Nombres del juego y el Player de cada uno.', 'f_kit': 'Posición de la fecha en la portada y ajustes del PDF.', 'f_day': 'Los bears de un día.', 'f_mega': 'Un Mega Bear.',
 'p_bear_pdf': 'Hace el PDF de un bear en un comando.', 'p_make_template': 'Hace la página vacía de un trap con tus capturas.', 'p_build_excel': 'Hace el Excel con los días guardados.', 'p_recalc': 'Calcula las fórmulas y busca errores.', 'p_check_sums': 'Comprueba que los jugadores suman el total del correo.', 'p_stamp': 'Escribe la fecha en la portada.', 'p_recolor_own_row': 'Pasa tu fila verde a su color normal.', 'p_covered_row': 'Rehace una fila tapada por un aviso del juego.', 'p_rebuild_rows': 'Rehace la fila de un jugador que ya se fue.', 'p_build_mega_excel': 'Hall of Fame del Mega Bear.', 'p_kit_page': 'Hace esta página.',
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
    has = lambda p: os.path.exists(os.path.join(kit, p))
    ls = lambda p: sorted(os.path.relpath(f, kit).replace(os.sep, '/') for f in glob.glob(os.path.join(kit, p)))
    cfg = rd('config/alliance.json', {}); al = cfg.get('alliance', {}); k = rd('kit.json', {}); farm = cfg.get('farm_alliance') or None
    T = dict(texts(kit, cfg.get('page_language') or cfg.get('reply_language')))
    e = lambda v: html.escape(str(v))
    traps = {b: m for b, m in (cfg.get('traps') or {}).items() if not b.startswith('_')} or {'1': 'Capped', '2': 'Capped'}
    gt = cfg.get('game_trap') or {}
    fill = {'kingdom': e(al.get('kingdom', '')), 'tag': e(al.get('tag', '')), 'name': e(al.get('name', '')), 'farm': e((farm or {}).get('tag', '')),
            'prefix': e(k.get('file_prefix', 'Bear_Hunt_Event')), 'bear': sorted(traps)[0]}
    for q in ('eyebrow', 'excel_s', 'start_msg', 'r7d'):
        for a, b in fill.items(): T[q] = T[q].replace('{' + a + '}', b)
    os.makedirs(os.path.join(kit, 'scripts'), exist_ok=True)
    for s in SCRIPTS: shutil.copy(os.path.join(HERE, s + '.py'), os.path.join(kit, 'scripts', s + '.py.txt'))
    tiers = rd('data/tier_rewards.json') or json.load(open(os.path.join(SKILL, 'data', 'tier_rewards.json'), encoding='utf-8'))
    def bear_name(f):
        t = os.path.basename(f).split('_')[1]
        if t == 'mega': return 'Mega Bear', ''
        n = t.replace('trap', ''); m = traps.get(n)
        return f'Bear {n}' + (f' ({e(m)})' if m else ''), (T['game_trap'].replace('{n}', e(gt[n])) + ' ' if n in gt else '')
    def fig(src, tag, title, desc='', cls=''):
        im = f'<div class="img{cls}"><img src="{e(src)}" alt="{title}" loading="lazy"></div>' if src else ''
        code = f'<code>{e(src)}</code>' if src and tag == T['tag_base'] else ''
        return f'<figure class="card">{im}<figcaption><span class="tag">{tag}</span><strong>{title}</strong>' + (f'<span>{desc}</span>' if desc else '') + code + '</figcaption></figure>'
    covers = [fig(f, T['tag_base'], bear_name(f)[0], bear_name(f)[1] + T['cover_d']) for f in ls('covers/cover_*')] or [fig('', T['tag_base'], T['nocover'], T['nocover_d'])]
    tpls = [fig(f, T['tag_base'], bear_name(f)[0], bear_name(f)[1] + T['tpl_d'].replace('{n}', os.path.basename(f).rsplit('_', 1)[1].split('rows')[0]), ' tall') for f in ls('templates/page_*rows.*')]
    last = [fig(p, T['tag_last'], T[a]) for p, a in (('assets/latest_cover.jpg', 'ex_cover'), ('assets/latest_top.jpg', 'ex_top')) if has(p)]
    steps = lambda ids: '<ol class="steps">' + ''.join(f'<li><strong>{T[i]}</strong><span>{T[i + "d"]}</span></li>' for i in ids) + '</ol>'
    table = lambda h, rows: '<div class="tablewrap"><table><tr>' + ''.join(f'<th>{x}</th>' for x in h) + '</tr>' + ''.join(rows) + '</table></div>'
    pair = lambda a, b: f'<tr><td><strong>{a}</strong></td><td>{b}</td></tr>'
    trap_txt = ' · '.join(f'Bear {b}' + (f' = {e(m)}' if m else '') + (f' (Trap {e(gt[b])})' if b in gt else '') for b, m in sorted(traps.items()))
    rules = [pair(T[r], T[r + 'd']) for r in ('r1', 'r2', 'r3', 'r4', 'r5')] + [pair(T['r6'], trap_txt)] + ([pair(T['r7'], T['r7d'])] if farm and '3' in traps else [])
    kn = ', '.join(f'{e(p)} [{e(t)}]' for p, t in (cfg.get('guests') or {}).items()) or T['none']
    names_sheet = cfg.get('names_sheet', 'auto') is True or (cfg.get('names_sheet', 'auto') == 'auto' and has('config/names.json'))
    bears = ' / '.join(sorted(traps))
    sheets = [(f'Bear {bears}', 'x1'), ('Executive Summary', 'x2'), ('Attendance', 'x3')] + ([('Tier Rewards', 'x4')] if k.get('rewards_sheet', True) else []) + \
             [(f'Hist Bear {bears}', 'x5'), ('Absent &amp; New', 'x6')] + ([('Names', 'x7')] if names_sheet else []) + [('Data Check · Notes &amp; Incidents', 'x8')]
    chips = ''.join(f'<span>{e(r[2])}</span>' for r in sorted(tiers['rows'], key=lambda r: -int(r[0])))      # column 3 = report tier
    days = []; files = [['config/alliance.json', T['f_alliance']]] + ([['config/names.json', T['f_names']]] if has('config/names.json') else []) + ([['kit.json', T['f_kit']]] if has('kit.json') else [])
    for p in reversed(ls('history/day_*.json')):
        d = rd(p); files.append([p, T['f_day']])
        for b, v in sorted(d['bears'].items()):
            pod = ' · '.join(e(r[1]) for r in sorted(v['players'], key=lambda r: -int(r[2]))[:3])
            days.append(f'<tr><td class="num">{d["date"]}</td><td>Bear {b}</td><td class="num">{len(v["players"])}</td><td class="num">{v["rallies"]}</td><td class="num">{int(v["mail_total"]):,}</td><td>{pod}</td></tr>')
    files += [[p, T['f_mega']] for p in reversed(ls('history_mega/mega_*.json'))] + [['scripts/' + s + '.py.txt', T['p_' + s]] for s in SCRIPTS]
    nav = ''.join(f'<a href="#{i}">{T["n_" + i]}</a>' for i in SECTIONS)
    name = f'Bear Hunt Kit [{fill["tag"]}]'
    sec = lambda i, h, s, b: f'<section id="{i}"><h2>{h}</h2>' + (f'<p class="sub">{s}</p>' if s else '') + b + '</section>\n'
    body = f'<header><span class="eyebrow">{T["eyebrow"]}</span><h1>{name}</h1><p class="lede">{T["lede"]}</p><nav>{nav}</nav></header>\n' + \
        sec('steps', T['steps_h'], T['steps_s'], steps(['s1', 's2', 's3', 's4', 's5', 's6'])) + \
        sec('start', T['start_h'], '', f'<details class="code" open><summary><strong>{T["start_t"]}</strong><span>{T["start_s"]}</span></summary><div class="codewrap"><button class="copy" data-target="p1" type="button">{T["copy"]}</button><pre id="p1" class="wrapit">{T["start_msg"]}</pre></div></details>') + \
        sec('covers', T['covers_h'], T['covers_s'], f'<div class="grid">{"".join(covers)}</div>') + \
        sec('templates', T['tpl_h'], T['tpl_s'], f'<div class="grid">{"".join(tpls)}</div>' + (f'<p class="sub">{T["cards_d"]}</p>' if ls('templates/medal_cards/*.png') else '') + (f'<h3>{T["ex_h"]}</h3><div class="grid">{"".join(last)}</div>' if last else '')) + \
        sec('rules', T['rules_h'], '', table((T['rule'], T['detail']), rules)) + \
        sec('guests', T['guests_h'], T['guests_s'], table((T['where'], T['how']), [pair(T['g1'], T['g1d']), pair(T['g2'], T['g2d']), pair(T['g3'], kn)])) + \
        sec('tiers', T['tiers_h'], T['tiers_s'], f'<div class="chips">{chips}</div>') + \
        sec('excel', T['excel_h'], T['excel_s'], table((T['sheet'], T['content']), [pair(a, T[b]) for a, b in sheets])) + \
        sec('trouble', T['trouble_h'], '', table((T['problem'], T['fix']), [pair(T[t], T[t + 'd']) for t in ('t1', 't2', 't3', 't4')])) + \
        sec('check', T['check_h'], '', steps(['c1', 'c2', 'c3'])) + \
        sec('days', T['days_h'], '', table((T['day'], 'Bear', T['players'], 'Rallies', T['total'], T['podium']), days) if days else f'<p class="sub">{T["nodays"]}</p>') + \
        sec('files', T['files_h'], T['files_s'], f'<div class="tablewrap"><table id="kitlist"><tr><th>{T["file"]}</th><th>{T["does"]}</th></tr></table></div><details class="code" id="kitview"><summary><strong id="kittitle">{T["pick"]}</strong><span id="kitdesc">{T["pick_s"]}</span></summary><div class="codewrap"><button class="copy" data-target="kitcode" type="button">{T["copy"]}</button><pre id="kitcode"></pre></div></details>')
    tpl = open(os.path.join(SKILL, 'data', 'kit_page.html'), encoding='utf-8').read()
    js = json.dumps({'files': files, **{q: T[q] for q in ('copy', 'copied', 'selected', 'loading', 'failed')}}, ensure_ascii=False).replace('<', '\\u003c')
    for a, b in (('%LANG%', T['lang']), ('%TITLE%', name), ('%BODY%', body), ('%DATA%', js)): tpl = tpl.replace(a, b)
    open(os.path.join(kit, 'index.html'), 'w', encoding='utf-8').write(tpl)
    out = [p for p in ls('*') + ls('*/*') + ls('*/*/*') if os.path.isfile(os.path.join(kit, p)) and '__pycache__' not in p]
    print('kit page:', T['lang'], '| files to publish:', ', '.join(out))
    return out


if __name__ == '__main__':
    if sys.argv[1] == '--texts': print(json.dumps(EN, ensure_ascii=False, indent=1))
    else: build(sys.argv[1])
