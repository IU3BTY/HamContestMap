Ham Contest Map v1.1 by IU3BTY
Real-time map of the geographic multipliers of HF contests, linked to N1MM Logger+.
(Italian guide: LEGGIMI.txt)

QUICK START (5 steps)
  1. Extract the zip to a folder (e.g. Documents\HamContestMap): do not
     start the program from inside the zip.
  2. Start HamContestMap.exe (if Windows shows "Windows protected your PC":
     More info -> Run anyway; the exe is not code-signed).
  3. Follow the Guided setup: language, N1MM+ check (the "Set up N1MM+ for
     me" button writes the right settings, with a backup copy) and UDP test.
  4. Open N1MM+ with your contest: contest, DX/local station and category
     are detected automatically.
  5. Log a QSO: the subdivision turns yellow on the map.

N1MM+ SETTINGS (once; the Guided setup checks them for you)
  Config -> Configure Ports, Mode Control, Winkey, etc -> Broadcast Data tab
  - tick Radio, Spots, Contacts and Score
  - address: 127.0.0.1:12060 (if another address is there, add this one
    separated by a space)
  - then in N1MM+ Config tick "Enable Call History Lookup".

MOUSE TIPS
  - Right click anywhere: choose which boxes to show (none = map only).
  - Drag a box by its title (⠿) in the panel or onto the map; double click
    on the title puts it back in the panel.
  - Drag the bottom-right corner to resize; double click on it = automatic.
    The - / + buttons change the text size.
  - Tables (Online scores, Last QSOs): drag the invisible border between two
    columns; double click on it = automatic columns.
  - Map: mouse wheel to zoom, drag to move, double click or ⟲ for the whole
    map. Click on a blinking subdivision = QSY in N1MM+.
  - ⤺ at the top restores the original layout, hidden boxes included.
  - Settings (⚙) -> General: language, skin, theme, colour-blind colours,
    new multiplier sound, ready-made layouts. Settings -> Info -> Tips.

MULTS ADVISOR (two switches in the box title, yellow when on)
  - Qsy: after each QSO a pop-up shows the bands/modes where that
    multiplier is still missing, so you can ask for a QSY.
  - Rare: alert and blinking map when a rare missing multiplier is spotted.

IF SOMETHING DOES NOT WORK
  Settings (⚙) -> N1MM+ shows the problems found and the fix.
  "Copy diagnostics" copies a report to paste into an e-mail or a GitHub
  issue: https://github.com/iu3bty/HamContestMap/issues
  Windows firewall: allow at least private networks when asked.

FILES CREATED NEXT TO THE EXE
  HamContestMap_qso.json (QSOs), HamContestMap_settings.json (settings),
  HamContestMap_callhistory_*.txt, HamContestMap.log (log, max 2 MB).

Licence: MIT (LICENSE.txt). Online scores are read from the public pages of
contestonlinescore.com and belong to their authors.
