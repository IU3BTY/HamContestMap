Ham Contest Map v1.2.2 by IU3BTY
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

NEW IN v1.2.2
- "To check" in the missing spots box: below the spots with a known area,
  spots of stations of the host country that are not in the call history
  (unknown area, maybe a new multiplier) are listed in grey with "?".
  Click to QSY. Only when something is still missing and you have not
  worked that station on that band/mode; at most 10, newest first. Switch
  "To check" in the box title.
- Learning call history: when you work a station of the host country that
  was not in the call history, the call is added with the area received
  in the exchange (small notice), so its next spot lands on the right
  area. File HamContestMap_callhistory_<map>.txt next to the exe. Turn it
  off in Settings -> Call history. A wrong exchange in the log puts the
  wrong area in the file: fix it there.
- Last QSOs: column headers; drag a column border to change its width
  (double click: automatic again). Always shows the latest QSOs of the
  contest whatever tab or filter is chosen, and instead of "NEW" tells
  which multiplier the QSO was the first of, following the rules and your
  role: NEW AREA, NEW DXCC, NEW ITU + DXCC ...
- Missing spots in aligned columns; in a wide box they sit side by side
  with a vertical line between them, otherwise one scrolling column.
- Hovering a spot shows who spotted it (Spotter) and the spot time (UTC).
- Spot filters (alone or together): "Select Continents" (WW = all, or any
  combination of EU AS AF NA SA OC) and "Select Azimuth" (50°...300°,
  50° sectors centred on the value, e.g. 50° = 25°-75°; "0° or 350°" =
  325°-25°), worked out from
  the call prefix (CTY file) and your position: your QTH locator (asked
  in the setup wizard, step 1, or Settings -> Mults Advisor; it is saved) or the country of your call (N1MM+ or the
  logged QSOs). Shown only in the DXCC countries and zones tabs and in world
  contests, not for subdivisions.

NEW IN v1.2.1
- Subdivisions + DXCC countries: in contests where both the host
  country's subdivisions and DXCC countries are multipliers, two tabs
  appear above the map: "Subdivisions" (provinces, counties, oblasts...)
  and "DXCC countries", each with the number of mults already worked
  (with the active band/mode filters). The chosen tab is remembered.
- DXCC countries view: world map with 340 entities, coloured when worked
  under the contest rule (per band, per band and mode, per mode or once).
  Countries that are not multipliers under the rules are grey and not
  counted (e.g. Italy and Sardinia in ARI DX, Romania in YO DX, USA and
  Canada in CQ 160 m).
- CQ WW CW, CQ WW SSB and CQ WW RTTY are now one entry each (the old
  "CQ WW CW/SSB · DXCC" and "CQ WW RTTY (zones)" entries are merged):
  CQ WW CW and SSB have the tabs "CQ zones" and "DXCC countries"; CQ WW
  RTTY has three: "States/provinces", "CQ zones" and "DXCC countries".
  QSOs saved under the old entries move to the new ones by themselves.
- Continent buttons WW · EU · AS · AF · NA · SA · OC: zoom to the
  continent; "Mults" and the missing list show only that continent.
- Qsy advisor: after a QSO with a foreign station the "DXCC country"
  pop-up shows the missing bands (or modes) even in the Subdivisions view.
- Missing DXCC country spots; the 25 most wanted (GDXF 2025) are marked
  as rare (rare list kept apart from the subdivisions one).
- Contests with both tabs: 9A DX, ARI DX, Russian DX, Ukrainian DX,
  YO DX, YU DX, UK/EI DX CW and SSB, EA RTTY, CQ 160 m CW and SSB,
  ARRL 10 m, ARRL RTTY Roundup, CQ WW RTTY, Russian WW RTTY,
  Ukrainian DX DIGI, UBA DX CW and SSB (DX station: only European Union
  countries; Belgian station: all countries).
- New contests:
  EU DX Contest (February): 275 European Union regions (AT01 ... SE21,
    from the exchange) + DXCC countries, per band, with both tabs.
    Azores, Madeira and Canaries are insets near the coast; overseas
    regions (FR14-FR20, NL13) are in the Extra list.
  WAE DX CW and SSB: European station = non-European countries and the
    call areas W1-W0, VE1-VE0, VK1-VK8, ZL1-ZL4, ZS1-ZS6, JA0-JA9, PY1-PY9,
    RA8/RA9/RA0 (from the digit of the call: K1ABC/4 counts W4, VO1 counts
    VE1); non-European station = European countries. Countries that do
    not count for your role are grey.
  WAE DX CW, WAE DX SSB and WAE RTTY are three separate contests: with
    WAEDC open in N1MM+ the program picks the one of the mode in use.
  WAE DX RTTY: everybody counts all countries and call areas.
    Band bonus and QTCs are not calculated (the map shows multipliers
    only). Call-area boundaries are indicative: the digit counts, not the
    place; RA8 is in the Extra list.
  ARI Sections Contest (HF, June): 279 ARI sections (ASC codes A01 ...
    X01, from the exchange); each section counts once per band in CW, SSB
    and RTTY (RTTY 10-80 m only). The map colours the section's province
    (home section, not the QTH).
    Two tabs: "Sections" (one dot per section, on its town) and
    "Provinces" (the section's province).
    N1MM+ files: folder "N1MM+ configurazione ARI SEZIONI" (UDC + SEC).
  RDA Contest (August, CW and SSB, 160-10 m without WARC): 2784 RDA
    districts (codes like TB02; "TB-02" works too), once per contest. The
    map shows the district borders inside the regions. Cities split into
    several districts (Novosibirsk, Samara, ...), Moscow, St. Petersburg,
    Sevastopol and the DO, LU, HE, ZP regions are a single shape: coloured
    from the first district worked, fuller as you work more; hover to see
    worked and missing districts. A few districts without a border (16)
    are not on the map but count and are in the missing list. Borders come
    from OpenStreetMap, matched automatically by name: a few districts may
    be misplaced. Rare: the 166 districts of the "Most wanted RDA" list
    of rdaward.ru (TOP-100 by rating and by last QSO), marked with a star.
    Built-in call history: about 19,000 Russian calls with their district
    (RDA database of rdaward.org), so spots of Russian stations land on
    the right district (file HamContestMap_callhistory_rda.txt).
    Russian station: also DXCC
    countries per band (DXCC countries tab). District list from
    rdaward.org; deleted districts don't count.
  SAC, Scandinavian Activity Contest CW and SSB: non-Scandinavian station
    = Scandinavian call areas per band (SM0-SM8, OH0-OH9, OJ0, LA, OZ, TF,
    OY, OX, JW, JX with the digit; no digit, e.g. LA/G3XYZ, counts as
    area 0); Scandinavian station = non-Scandinavian DXCC countries (the
    DXCC countries tab opens by itself). Sweden and Finland show their
    areas on the map; for the other countries the digit is not a place
    and the whole country is coloured.
- Rare multipliers for these contests (indicative list, no public call
  history): EU DX = overseas regions, islands and small regions; SAC =
  OJ0, OH0, SM1, SM8, JX, JW, OX, OY; WAE = the 25 GDXF entities + 1A,
  R1FJ, JX, OJ0, SV/a, HV, T7, JW and VE0, VE8, VK8.
- Tabs follow your station (DX station / Local station): only the
  multipliers that count for you are shown above the map; with one type
  only, that is the map (e.g. Italian station in ARI DX = DXCC countries;
  DX station in SP DX = voivodeships). New tabs for local stations:
  SP DX, PACC, ARRL DX, WAG (DXCC countries); JIDX (CQ zones +
  countries); LZ DX (ITU zones + countries); Portugal Day and XE RTTY.
  For everybody: 9A DX (ITU zones too), King of Spain, HA DX, OK/OM DX,
  Russian WW RTTY, Ukrainian DX DIGI, Russian 160 m, SP DX RTTY.
- Spots and rares only in the contest's modes: even with "ALL" selected a
  CW spot no longer shows up in an SSB-only contest (and vice versa).
- Limits: ARRL 10 m also counts ITU regions, PACC also counts call
  areas (not shown); EA RTTY uses the EADX-100 list (the map shows DXCC entities,
  almost the same); in Russian DX European and Asiatic Russia do not
  count as countries (2026 rules), Kaliningrad does.

NEW IN v1.2
  - New contests: NAQP CW and SSB, ARRL 10 m (US states, VE provinces and
    Mexican XE states, per mode), ARRL Sweepstakes CW and SSB and ARRL 160 m
    (ARRL/RAC section map), NA Sprint CW/SSB/RTTY, Russian 160 m, EA PSK63,
    SP DX RTTY, West Virginia QSO Party (55 counties).
  - World maps: CQ WW CW and SSB (40 CQ zones, per band), IARU HF
    Championship (90 ITU zones, per band; HQ stations are not on the map),
    and a DXCC map (340 entities): "CQ WW CW/SSB · DXCC" for CQ WW
    countries, or "DXCC" for any contest (choose it by hand). The entity
    is the one computed by N1MM+; small entities are circles; WAE-only
    entities count as their DXCC entity. Continent outlines on top.
  - Spots and QSOs without exchange on world maps: entity and zone come
    from the call sign prefix (CTY file included).
  - Missing multipliers listed in numeric order (zone 1, 2 ... 10).
  - DXCC map: the 25 most wanted entities from Central Europe (GDXF 2025
    ranking) are marked as rare.
  - Automatic call history: for Ukrainian DX, Ukrainian DX DIGI, YU DX,
    Russian WW RTTY, EA PSK63, Portugal Day, CQ WW CW/SSB and the QSO
    Parties the N1MM+ archive has no file today: load your own or build
    it from your log (Settings -> Call History).
  - Map on your smartphone or tablet: Settings -> Smartphone -> "Enable
    the smartphone view" and scan the QR code with the camera. For it to
    work, the phone must be connected via Wi-Fi to the same network as the
    PC (the first time, allow private networks in the Windows firewall).
    Read-only: the phone shows map, multipliers and spots and cannot
    change anything. Anyone on the same Wi-Fi network can see the map while
    the view is on: turn it off when you do not need it.

NEW IN v1.1.1
  - New contest: 9A DX Contest (Croatian DX), third weekend of December.
    Map of the 34 Croatian licence-plate areas, rebuilt from the official
    list of registration areas (Narodne novine 130/2017). Multipliers per
    band and mode; detected automatically from the N1MM+ contest 9ADX;
    call history downloaded automatically; rare areas computed from it.
    Area borders are approximate (OpenStreetMap data, ODbL).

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
