Ham Contest Map v1.2.5 by IU3BTY
Real-time map of the geographic multipliers of HF contests, linked to N1MM Logger+.
(Italian guide: LEGGIMI.txt)
FREE program (MIT licence): no ads, no subscriptions.
If you find it useful you can buy the author a coffee: Settings -> Coffee.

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

NEW IN v1.2.5
- YB DX Contest (Indonesia, SSB) - thanks to VR2XAB Chung: from outside
  Indonesia the Indonesian prefixes (YB, YC, YD, YE, YF, YG, YH, 7A-7I,
  8A-8I with the digit: YB1AR/2 = YB2) and the DXCC countries count, per
  band; Indonesian stations count every prefix and the DXCC countries.
- SARTG New Year RTTY (1 January, 80/40 m) - thanks to IV3IPS Stefano:
  prefix numbers JW, JX, LA, OH, OY, OZ, SM, TF (0-9) and the DXCC
  countries outside Scandinavia, per band, for everyone.
- Arabic interface, right to left - thanks to Mohammad 8Z1IW for the
  translation and all the files.
- With the contest on Auto, a DX or DXpedition log opened in N1MM+ /
  DXLog.net selects "DXCC countries (any contest)" by itself.
- Fixed (by 8Z1IW): the CTY update reads the new cty files completely
  ("# RELEASE ..." lines hid part of them) and an older file never
  replaces the built-in table.
- Fixed (by 8Z1IW): on some Windows PCs the program exited right after
  starting while its window was still open.
- Coffee: at the bottom of Settings, the "Coffee" tab lets anyone who
  wants buy the author a coffee with PayPal (2, 5, 10 euros or any
  amount). Optional: the program stays free.
- HF Contest Hub (https://hfcontesthub.com/), the author's website: the
  globe button next to the contest opens that contest's page (calendar,
  rules and records; only for contests that have a page there) in your
  browser; Settings -> Info.
- Automatic update check (Settings -> Info, on by default, your choice
  is kept): at start a window tells you about a new version and
  "Download" opens the zip of the release directly. Off: it is checked
  only when you press "Check for updates".
- Automatic call history: first source Super Check History
  (supercheckhistory.com, the N1MM file of the contest), second the
  N1MM+ website. Support Files shows which source was used.
- 19 more contests: ARRL School Club Roundup, K1USN SST and SST Open, SKCC Weekend Sprintathon (US states, Canadian provinces and DXCC countries); CVA DX CW and SSB, 2 de Julho, Batalha Naval do Riachuelo, CBSB, Farroupilha, LABRE QRS 10m, Maratona QRS 10m CW (Brazilian states); Russian WW MultiMode and Radio WW RTTY (Russian regions + DXCC); Gagarin Cup (ITU zones); UBA ON and UBA Spring (UBA sections); CNCW (Italian provinces); Nevada QSO Party (new map of the 17 counties).
- 40 more contests: HSC CW (DXCC countries per band); ARRL 222 MHz and Up and 10 GHz and Up (grid squares); and, with the generic DXCC map as a reminder because their multipliers are not geographic (callsigns, licence years, ages, IOTA…): 10-10 QSO Party, A1CLUB AWT, BCC QP, Eclipse QP, FOC Bill Windle, NTC QP, CWops CW Open and Mini-CWT, FISTS, HA3NS Sprint, ICWC MST, RTTYOps Sprint, Weekly RTTY Test, ARRL EME, EU HF Championship, Istra Open, PA Beker CW and SSB, RSGB IOTA, SSB Liga, Tesla HF, UKEICC 80m, KT Prvenstvo Srbije, YU KTM, Russian Cup, RAEM, UA1DZ Memorial, Batavia, Bekasi Merdeka, Cisadane, CQ World Scout, Ham Spirit, IG-RY, SCRY, WW Argentina DX, WW PMC, YOTA.
- 5 Canadian QSO Parties, each with its own new map, N1MM+ recognition, Super Check History call history and the HF Contest Hub button (group Canadian QSO Parties in the list): Atlantic Canada (47 NS/NB/PE counties and NL divisions, per band), British Columbia (43 federal districts 2023, per band and mode), Canadian Prairies (65 federal districts 2023 of AB/SK/MB, per band), Ontario (50 counties/districts, per band) and Quebec (17 administrative regions, per band).
- Rules checked on the official websites for the new contests: bands, modes, multipliers and rules links fixed. Some move to a better map: grid squares for Eclipse QP, RTTYOps Sprint, UKEICC 80m, WW Argentina DX and ARRL EME; ITU zones for Ham Spirit; WPX prefixes for Batavia and Bekasi Merdeka; states/provinces + DXCC for FISTS; Brazilian states for CQ World Scout. K1USN SST now counts multipliers per band as the rules say.
- 5 more contests with new maps: Hawaii QSO Party (the 14 HIQP districts, per band), NRAU-Baltic CW and SSB (123 Nordic and Baltic counties/regions, per band; Greenland is reduced and moved), UN DX (Kazakhstan KDA districts plus DXCC countries, per band; old J.. and V.. codes also colour the right district) and URC DX RTTY (the 1157 URC territories, per band; borders are approximate because the list gives only one point per territory).
- Built with Go 1.27.5 (before: Go 1.24.7, no longer updated): the program includes the latest security fixes of the Go libraries (web server, network, files).
- 198 contests in all.

NEW IN v1.2.4
- Fixed: changing contest switches the Propagation table to that contest's
  bands at once (WARC, 6 m and 2 m too); Prop Msg also works on the DXCC
  countries and Zones tabs and in WPX contests.
- The "Mults Advisor" box is now the "Advisor Window"; its switches are
  "Qsy Mults" and "Rare Mults", and the new "Prop Msg" switch turns the
  propagation messages in the box on or off (on at first; your choice is
  kept at the next start).
- 21 new contests (127 in all), each checked against its official rules
  (bands, modes, multipliers, DX or local station):
    grid locator: WW Digi, ARRL International Digital, Stew Perry,
      CQ WW VHF, ARRL VHF January / June / September, IARU Region 1
      VHF/UHF;
    WPX prefixes: CQ WPX CW / SSB / RTTY, All Asian CW / SSB;
    countries: CQ-M;
    others: KCJ (JA prefectures), DARC 10 m and DARC Xmas (DOKs),
      ARRL Field Day and Winter Field Day (ARRL/RAC sections), WAPC
      (34 Chinese provinces + DXCC), LABRE DX (27 Brazilian states +
      DXCC + HQ).
- Locator maps: WW Digi, ARRL Digital and Stew Perry use a world map of
  the 324 grid fields. VHF contests use a map of the grid squares around
  your QTH (25 x 19 squares centred on your locator, Settings -> Mults
  Advisor), with borders and coasts; squares further away still count.
  Nearest missing squares first; distance in km in the tooltip.
- WPX prefixes from the call as in the rules (PA/N8BJQ -> PA0,
  K1ABC/4 -> K4, /P /M /QRP ignored). New call-area world map: the area
  of the prefix digit lights up (IT9 -> I9 Sicily, K1ABC/4 -> W4; areas
  in 50 countries from the official plans, other countries whole); spots of new prefixes light
  up their area. All Asian: outside Asia only Asian prefixes count, Asian
  stations count DXCC countries (role from your call, automatic).
- VHF/UHF bands (6 m ... 3 cm) and FM / DIGI modes: with UDP on and the
  contest recognised, the Logger category (2M FM, 6M FT8, 432 CW...)
  shows only that band and mode.
- WARC bands on the generic DXCC map.
- Propagation box: openings by band and continent counted from the RBN /
  cluster spots sent by the Logger (N1MM+ or DXLog.net). Each DX station
  counts once per band in the last 15 minutes: green = open (5+
  stations), yellow = marginal, empty = no spots. By default only
  spotters on your continent count (what can be heard where you are).
  The ▶ row is your radio band; click a cell to light up on the map the
  zones/countries heard on that band. SFI, Kp and A index from NOAA every
  30 minutes and your next sunrise/sunset from your locator. The ON/OFF
  switch in the title shrinks the box to one line and stops everything
  (no counting, no Internet). Settings -> Propagation: NOAA, counting
  window, threshold, spotters (my continent / all). An empty cell does
  not always mean a closed band: maybe nobody transmits from there.
  Also: trend arrow (last 15 min vs the 15 before), average RBN signal in
  dB, 2-3 hour history per band, openings towards missing multipliers in
  the Advisor Window, a click on a cell filters the missing spots (chip
  with X to remove it) and an optional opening alert (off by default).
  With the filter on, the missing spots list uses the contest's per-band
  rule, like the Advisor and the alert: it shows the spots of that band
  and continent that you still need on that band.
  Lower «open» threshold on 160 and 80 m (2 stations by default, 5 on
  the other bands). With the «Colour-blind» colours the box uses blue for
  «open» and orange for «marginal», like the map. Hidden with the right
  click (or «Map only») the box stops: no counting and no NOAA. In
  Settings -> Propagation on/off, NOAA, window and thresholds stay in
  view; the rest is under «Advanced».
  «SSB contest: lower thresholds» (on by default): applies only when the
  contest category is SSB (or the contest is SSB only). There are no RBN
  skimmers on phone and spots come only from the cluster: the thresholds
  drop (5 -> 3, on 160 and 80 m 2 -> 1) and the box shows «SSB: cluster
  spots only, no dB». With CW, RTTY or MIXED it does nothing.
- New world-map logo. Box controls (⠿ − +) appear only when the mouse is
  over the box (always visible on phones). Uniform titles.
- Always on top: Settings -> General -> "Always on top" keeps the window
  above the others, Logger included.
- Greek interface too (first draft to be reviewed).

NEW IN v1.2.3
- Grayline: Settings -> General -> "Grayline day/night" shows night and
  the grey line (sunrise/sunset) on the world maps (DXCC countries, CQ
  and ITU zones), updated every minute; a yellow dot marks where the Sun
  is at the zenith. Off by default.
- Save the map as an image: the camera button under the zoom buttons
  saves a PNG of the map as you see it, with contest, call, date and
  "I worked 98/110 provinces", ready to share at the end of the contest.
- DXLog.net support: setup wizard step 2 is now "Logger": choose
  N1MM+ or DXLog.net and the UDP port (default 12060, editable).
  "Set up DXLog.net for me" writes the settings below by itself
  (DXLog.net closed, backup copy made).
  In DXLog.net: Options -> Configure Network: QSO, radio and spot
  broadcast to 127.0.0.1:12060; Options -> Broadcast: QSOs, Use N1MM
  QSO format, Radio information; Options -> DX Cluster: Send spots to
  SmartSDR; Options -> Enable Network.
- "Resume log from DXLog.net": with DXLog.net chosen as logger,
  "Resume log" reads the DXLog.net log (.dxn file) and finds it by
  itself: the last logs opened in DXLog.net first, then the .dxn files
  in Documents. QSOs already on the map are not doubled.
  If DXLog.net does not send the received exchange (e.g. the county in
  HA DX), the program reads it from the .dxn log DXLog is writing.
  Category (single/multi operator, power) and mode are read
  automatically from the log open in DXLog.net (MIXED = all modes).
- CTY file (DXCC prefixes) kept up to date by itself: every week the
  program checks for a new version and installs it (Settings ->
  Support Files, can be turned off). With one click "Update CTY file" downloads the latest file from country-files.com
  (AD1C) or takes the one N1MM+ keeps up to date, whichever is newer
  ("Load file" for a cty.dat downloaded by hand). Saved as
  HamContestMap_cty.dat next to the exe.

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
  off in Settings -> Support Files. A wrong exchange in the log puts the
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
  in the setup wizard, step 1, or Settings -> Advisor Window; it is saved) or the country of your call (N1MM+ or the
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
- Qsy Mults: after a QSO with a foreign station the "DXCC country"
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
  Oceania DX CW and SSB (October, two weekends): multipliers are the
    prefixes, once per band; on the map they are the call areas (VK1-VK8,
    ZL1-ZL4, W1-W0, JA...) and DXCC countries. Station outside Oceania:
    only QSOs with Oceania count (the map opens zoomed on Oceania);
    station in Oceania: everything. Works with N1MM+ and DXLog.net (CW or
    SSB picked from the mode).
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
    it from your log (Settings -> Support Files).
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
