# Changelog

What was added or changed, newest first. Dates are YYYY-MM-DD.
To get notified of new events, click **Watch → Custom → Releases** (or **All activity**) at the top of
the repository page.

## 2026-12-11
- Bear Hunt: **guests from other alliances** (players who join your bear for a day because they could
  not do their own). Mark them with `"guest:<tag>"` in the day file (or list them in
  `config/alliance.json` → `guests`). The Excel keeps their real name, shades their row lavender with
  "GUEST · TAG" (Bear 3: alliance "TAG (guest)"), adds a legend under the table and the notes in
  Data Check and Notes & Incidents by itself, and leaves them out of Attendance, Absent & New and the
  main / farm split.
- Bear Hunt PDF: **safety checks**. It stops if a rank is missing or repeated across the screenshots,
  and warns if the rank number read in a row does not match its place (catches a wrong 4th value in
  `shots`). The OCR check is optional (`pytesseract`).
- Bear Hunt PDF: the screenshot taker's green row on 1179 × 2556 screenshots no longer leaves light
  streaks in the rank box.
- Bear Hunt: page templates should have **empty rows** (no old names, damage or rank numbers), so a
  missing row can never show an old player. Templates README and first-time setup updated; clearer
  explanation of the optional 4th value of each screenshot.

## 2026-12-04
- **New: [Player Names](kits/player-names/)** (support add-on, not an event). One shared list of who is
  who for every report: one fixed name per person, every other name they have used, farms and second
  accounts, Game ID. Templates in CSV and Excel. Recommended if you use more than one event.
- Player Names: optional lookup of unknown names on MightPulse with Claude in Chrome, with a step-by-step
  setup that also works from your phone while you are away from the computer.
- Bear Hunt: uses the Player Names list when you have it (and renames old labels in its history so one
  person is always one row); without it, nothing changes (`config/names.json`).
- This changelog and a "last update" badge on the main page.

## 2026-12-02
- Bear Hunt: **Mega Bear** (server-wide free-for-all bear): PDF and Hall of Fame Excel.
- Bear Hunt: Android screenshots (1080 × 2340) and recolouring of the screenshot taker's own row,
  including ranks 1–3.
- Credits in the generated files, Buy Me a Coffee link.
- Watermarked example PDF and cover.
- **First release: Bear Hunt report** (Trap 1, 2 and 3): skill, kit documentation, config and examples.
