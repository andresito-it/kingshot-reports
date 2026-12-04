# Optional: looking up unknown names on MightPulse (tested Dec 2026)

[MightPulse](https://mightpulse.com) is a free, unofficial site that tracks Kingshot players per kingdom.
For a name that is not in the list it can give the player's **Game ID**, current name, alliance and
**old names** (Record tab). This step is optional: it needs the **Claude in Chrome** extension
(paid Claude plans) and it may stop working if the site changes. Without it, just ask the user.

Only look up the unknown names of the report in hand, never sweep a whole kingdom, and **never write
anything to the list before the user confirms**. Use the kingdom number of `config/alliance.json`
(`alliance.kingdom`) wherever `KINGDOM` appears below.

## Before starting
1. Ask once: "Do you have Chrome open with the Claude extension? I can look the new names up on MightPulse."
2. If yes, check it really answers: load the Claude in Chrome tools, list the tabs and open a new tab.
   If it does not answer, say so in one line and ask about the names directly.

## The one rule: JavaScript only
MightPulse has a live map and its pages **never finish loading**. Tools that wait for the page
(get_page_text, read_page, find, screenshot) time out even though the page looks fine.
- Open pages with `navigate` only; read with `javascript_tool` (`document.body.innerText`, sliced);
  click with `javascript_tool` (find the element by its text, `.click()`).
- Do not put long waits inside a script that triggers a navigation: click first, read in a separate call.
- The site may be in English or Spanish (or another language): never switch it. The scripts accept
  English and Spanish labels; if a label is not found, read `document.body.innerText` once, use the
  real wording and tell the user.
- Close the tabs you opened at the end.

## 1. Search a player
The search lives on the home page (`/search` is a 404). `navigate` to `https://mightpulse.com/`,
wait ~5 s, then one `javascript_tool` call (replace KINGDOM and the names):
```js
const setv=(el,v)=>{const s=Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el),'value').set; s.call(el,v); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true}));};
const btn=(...ts)=>[...document.querySelectorAll('button,a,[role=tab]')].find(e=>ts.includes((e.innerText||'').trim()));
const need=(el,what)=>{if(!el) throw new Error('not found: '+what); return el;};
need(btn('Search','Buscar'),'Search').click(); await new Promise(r=>setTimeout(r,2000));
need(btn('Players','Jugadores'),'Players').click(); need(btn('One kingdom','Un reino'),'One kingdom').click(); await new Promise(r=>setTimeout(r,500));
const kin=need(document.querySelector('input[placeholder="Kingdom"],input[placeholder="Reino"],input[placeholder*="ingdom"],input[placeholder*="eino"]'),'kingdom input'); setv(kin,'KINGDOM');
const nameInput=()=>[...kin.closest('form')?.querySelectorAll('input')||document.querySelectorAll('input')].find(i=>i!==kin && i.type!=='hidden');
const run=async term=>{const q=need(nameInput(),'name input'); setv(q,term); q.closest('form').requestSubmit(); let t='',i=-1; for(let k=0;k<4&&i<0;k++){await new Promise(r=>setTimeout(r,2500)); t=document.body.innerText; i=t.search(/\d+ (results?|resultados?)|No results|Sin resultados|No hay resultados/i);} return term+' => '+(i<0?'(no result count found)':t.slice(i,i+400).replace(/\n+/g,' | '));};
[await run('NAME_1'), await run('NAME_2')].join('\n')
```
Inputs are React inputs: setting `.value` alone does nothing; use the native setter + `input` event as
above. Each result reads `Name | ID xxxxxxxxx K<kingdom> <TC> | [TAG] Alliance · power`.
- The search only knows the **current** name: an old name gives "No results". Partial names work;
  with fancy characters, search a plain piece of the name. Searching a Game ID also works.
- Never press "Deep Search" (it queries the game).

## 2. Who is it
- Compare the Game ID with the **Game ID** column of the list: same ID = same person, whatever the name.
- If the ID is not in the list, open the player's page (click the result), then in a separate call
  open the **Record** tab (Spanish: *Historial*) and read the name changes (`NAME` / `NOMBRE`, `Old → New`):
```js
const b=[...document.querySelectorAll('button,a,[role=tab]')].find(e=>['Record','Registro','Historial'].includes((e.innerText||'').trim())); if(!b) throw new Error('Record tab not found'); b.click(); await new Promise(r=>setTimeout(r,4000));
[...document.body.innerText.matchAll(/(\d\d\/\d\d\/\d{4}[^\n]*)\n(?:[^\n]*\n){0,12}?(?:NAME|NOMBRE)\n([^\n]*)/g)].map(m=>m[1]+' : '+m[2]).join('\n') || 'no name changes'
```
  If an old name is in the list, that is the person.

## 3. Plan B: alliance member list
If the search finds nothing, `navigate` to `https://mightpulse.com/KINGDOM/<TAG>` (the report's alliance
first). Member rows read `R4 / Name / ID xxxxxxxxx / TC · power`.

## 4. Propose, then wait
Propose every result in ONE message: `name → Player` with the reason (same Game ID; Record shows
`Old → New` on <date>; found among [TAG] members), plus the names not found. Apply nothing until the
user confirms. If Chrome stops answering or a step fails twice, say so and ask about the names.
