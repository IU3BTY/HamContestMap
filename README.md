# Ham Contest Map

🇬🇧 English · 🇮🇹 [Italiano](README.it.md)

**A real-time map of the geographic multipliers of HF contests, linked live to N1MM Logger+.**
by **IU3BTY** — Valerio Spagnolo

![Ham Contest Map – dark theme](docs/screenshot-dark.png)

Every QSO you log in N1MM+ colours the subdivision you worked (province, voivodeship, canton,
département, state, county…) in yellow. The contest and your role (**DX** or **local** station) are
detected automatically, and the map follows the rules: what counts, for whom, per band or per band and mode.
Windows, one executable, no installation, MIT licence.

**Free software**: no ads, no subscriptions, every feature for everyone. If it helped you, you can buy the author a coffee (☕ Coffee, at the bottom of Settings): completely optional.

Interface languages: English, Italian, Spanish, Portuguese, French, German, Japanese, Russian, Greek, Arabic
(Spanish to Greek are first drafts: corrections from native-speaking hams are welcome; Arabic, right to left, by Mohammad 8Z1IW).

## See it in action

![Every QSO logged in N1MM+ colours its province; a new multiplier flashes red](docs/img/demo-qso.gif)

*ARI 40/80: each QSO logged in N1MM+ lights up its province, new multipliers flash red, missing spots blink (click = QSY).*

![World map with grey line and continent zoom](docs/img/demo-world.gif)

*CQ WW: DXCC countries with the grey line (day/night) and the WW · EU · AS … zoom buttons.*

| | |
|---|---|
| ![Missing spots with continent and azimuth filters, "To check" spots](docs/img/spots.png) | ![Qsy Mults: bands and modes still missing for that multiplier](docs/img/qsy-advisor.png) |
| **Spots of missing multipliers**: continent and azimuth filters, "To check" stations not in the call history | **Qsy Mults** (Advisor Window): after each QSO, the bands/modes where that multiplier is still missing |
| ![RDA contest: 2784 Russian districts](docs/img/rda-districts.png) | ![Last QSOs with the type of new multiplier](docs/img/last-qsos.png) |
| **RDA contest**: 2784 Russian districts | **Last QSOs**: NEW AREA, NEW ITU + DXCC… |
| ![Map saved as an image to share](docs/img/share-image.png) | ![World map with grey line](docs/img/world-grayline.png) |
| **📷 Save the map as an image** at the end of the contest | **Grayline** on the world maps |

## Quick start

1. Download `HamContestMap_vX.Y.Z.zip` from **Releases** and **extract it** to a folder
   (e.g. `Documents\HamContestMap`). Do not run it from inside the zip.
2. Start `HamContestMap.exe` (Windows may show a SmartScreen warning the first time: see below).
3. Follow the **Guided setup**: language, N1MM+ check (the **Set up N1MM+ for me** button writes the right
   settings into N1MM+, with a backup copy) and a UDP test.
4. Open N1MM+ with your contest: it is recognised automatically.
5. Log a QSO: the subdivision turns yellow.

## Windows SmartScreen warning

The exe is not signed with a paid code-signing certificate, so the first time Windows may show
*"Windows protected your PC"*. Click **More info** → **Run anyway**. It happens only once.
To be sure the file is the original one, check its fingerprint (see *Verify the exe* below):
the exe in the Releases is built by GitHub from these sources.
When Windows Firewall asks, allow at least **private networks** (needed only if N1MM+ runs on another PC).

## N1MM+ settings (once)

`Config → Configure Ports, Mode Control, Winkey, etc → Broadcast Data tab`

- tick **Radio**, **Spots**, **Contacts** and **Score**;
- address: `127.0.0.1:12060` (if there is already another address, add this one separated by a space);
- OK. Then in N1MM+ **Config** tick **Enable Call History Lookup**.

The guided setup checks all of this for you. One-click QSY uses the N1MM+ command port (default `13064`).

## Supported contests

ARI 40/80, ARI International DX, SP DX, YO DX HF, HA DX, PACC, Helvetia, S.M. El Rey de España CW/SSB,
Coupe du REF CW/SSB, Russian DX, Ukrainian DX, ARRL International DX CW/SSB, CQ WW 160 m CW/SSB,
JIDX CW/SSB, LZ DX, Portugal Day, RAC Canada Day/Winter, YU DX, UBA DX CW/SSB, OK/OM DX CW/SSB,
UK/EI DX CW/SSB, Worked All Germany, 9A DX (Croatian DX), 43 US QSO Parties (counties), and the RTTY contests EA RTTY,
México RTTY, ARRL RTTY Roundup, NAQP RTTY, CQ WW RTTY, Russian WW RTTY, Ukrainian DX DIGI.
New in v1.2: NAQP CW/SSB, ARRL 10 m, ARRL Sweepstakes CW/SSB, ARRL 160 m, NA Sprint CW/SSB/RTTY, Russian 160 m,
EA PSK63, SP DX RTTY, West Virginia QSO Party and the world maps: CQ WW CW/SSB (40 CQ zones), IARU HF (90 ITU zones)
and a DXCC map (340 entities) for CQ WW countries or any contest.
New in v1.2.4: WW Digi, ARRL International Digital, Stew Perry (world grid-field map), CQ WW VHF, ARRL VHF January/June/September, IARU Region 1 VHF/UHF (grid squares around your QTH), CQ WPX CW/SSB/RTTY, All Asian CW/SSB (WPX prefixes), CQ-M, KCJ, DARC 10 m, DARC Xmas, ARRL Field Day, Winter Field Day, WAPC (China) and LABRE DX (Brazil).
New in v1.2.5: YB DX (Indonesia, thanks VR2XAB Chung) and SARTG New Year RTTY (thanks IV3IPS Stefano); with *Auto*, a DX or DXpedition log selects the DXCC map.
Also new: a **smartphone view** (Settings → Smartphone, QR code): the map on your phone or tablet, read-only; the phone must be on the same Wi-Fi network as the PC.
New in v1.2.4: **21 new contests (127 in all): WW Digi, ARRL International Digital, Stew Perry, CQ WW VHF, ARRL VHF January / June / September, IARU Region 1 VHF/UHF, CQ WPX CW / SSB / RTTY, All Asian CW / SSB, CQ-M, KCJ, DARC 10 m, DARC Xmas, ARRL Field Day, Winter Field Day, WAPC (China) and LABRE DX (Brazil)**; **locator maps** (world grid fields, and the grid squares around your QTH for VHF contests), **WPX prefixes** worked out from the call, **VHF/UHF bands** and FM / DIGI modes with automatic category from N1MM+ / DXLog.net, maps of **China** (WAPC) and **Brazil** (LABRE DX).

New in v1.2.5: **YB DX Contest** (thanks VR2XAB Chung), **SARTG New Year RTTY** (thanks IV3IPS Stefano), **Arabic interface** written right to left (thanks Mohammad 8Z1IW, who also fixed the CTY update and an early exit on some Windows PCs), the DXCC map chosen by itself for DX / DXpedition logs, and a **☕ Coffee** tab at the bottom of Settings for an optional PayPal donation (the program stays free), call history downloaded first from Super Check History (then the N1MM+ website), an automatic update check with a window and a direct download of the new zip (can be turned off), and links to [HF Contest Hub](https://hfcontesthub.com/), the author's website with the contest calendar, rules and records. 19 more contests (SCR, SST, SKCC, CVA and other Brazilian contests, Russian WW MultiMode, Radio WW RTTY, Gagarin Cup, UBA ON/Spring, CNCW, Nevada QP) and 40 more (HSC, ARRL 222 and 10 GHz, CWT, MST, CW Open, IOTA, EU HF Championship, YOTA, SCRY and others, some with the generic DXCC map). 5 Canadian QSO Parties with new maps (Atlantic Canada, British Columbia, Canadian Prairies, Ontario, Quebec) and rules checked on the official websites. Also Hawaii QSO Party, NRAU-Baltic CW and SSB, UN DX and URC DX RTTY with new maps. 198 contests in all.

Also new in v1.2.4: the **Propagation box** (openings by band and continent from the RBN / cluster spots of your Logger, trend, dB, history, link with the Mults Advisor, opening alert, NOAA SFI/Kp/A, ON/OFF switch), **always on top**, **Greek** interface, the **Advisor Window** (formerly Mults Advisor) with the new *Prop Msg* switch, cleaner borders on every map and the program icon.

v1.2.3: **grayline** (night and grey line on the world maps, Settings → General), the 📷 button to **save the map as an image** with "I worked 98/110 provinces", ready for social media, **one-click update of the CTY file** (DXCC prefixes, automatic every week, Settings → Support Files) and **DXLog.net support** (setup wizard → Logger, and «Resume log» from the DXLog.net .dxn log).
New in v1.2.2: **"To check" spots** (stations of the host country not in the call history, so with an unknown area, listed under the missing spots) and a **learning call history** (calls worked for the first time are added with the area received).
New in v1.2.1: **subdivisions + DXCC countries**. In contests where both count (9A DX, ARI DX, Russian DX, Ukrainian DX, YO DX,
YU DX, UK/EI DX, EA RTTY, CQ 160 m, ARRL 10 m, ARRL RTTY Roundup, CQ WW RTTY, Russian WW RTTY, Ukrainian DX DIGI, UBA DX)
two tabs above the map switch between the subdivisions and a DXCC world map, with continent zoom buttons WW · EU · AS · AF · NA · SA · OC.
Countries that are not multipliers under the rules are grey; the Qsy Mults switch also warns about missing bands for a DXCC country.
CQ WW CW, SSB and RTTY are now one entry each with tabs (CQ zones, DXCC countries and, for RTTY, W/VE states/provinces).
Also new in v1.2.1: **RDA Contest** (2784 Russian districts with their borders from OpenStreetMap, most wanted districts, built-in call history), **ARI Sections Contest** (279 ARI section codes, per band and mode), **EU DX Contest** (275 EU regions + DXCC countries), **WAE DX** CW/SSB/RTTY (countries and the call areas
W, VE, VK, ZL, ZS, JA, PY, RA from the call sign) and **SAC** Scandinavian Activity Contest (Scandinavian call areas; DXCC
countries for Scandinavian stations).
The full table (N1MM+ contest name, map, what counts for DX and local stations) is in the
[Italian README](README.it.md#contest-supportati-v12). Contest profiles live in [`web/profiles.json`](web/profiles.json).

## Features

- **Auto contest and station** – reads the contest open in N1MM+ and your call (`mycall`): loads the right map,
  bands and modes, and knows if you are a DX or a local station. You can also choose by hand.
- **Rules-aware** – the map and the advisor follow the contest rules (once, per band, per band and mode) and the
  band-change rule of your category (🔒 with the minutes left).
- **Advisor Window** – *Prop Msg*: propagation messages (band open to multipliers you still need); *Qsy Mults*: after each QSO a pop-up shows the bands/modes where that multiplier is still missing,
  so you can ask for a QSY; *Rare Mults*: alert and blinking map when a rare missing multiplier is spotted.
  One click on a spot or a blinking subdivision = QSY in N1MM+.
- **Rarity** – a 0–100 score per subdivision from the call history; N1MM+ call history files are downloaded
  and installed automatically.
- **Online scores** – top 10 from [contestonlinescore.com](https://contestonlinescore.com/) for your contest and
  category; your call is highlighted, and if you are not on the site your score from N1MM+ is shown in red with
  the calculated position.
- **Free layout** – drag boxes by their title, resize them from the corner, everything snaps to a grid;
  right click anywhere to choose which boxes to show (none = map only); ⤺ restores everything.
- **Looks** – Modern or Classic skin, dark or light theme, colour-blind palette, new-multiplier sound,
  ready-made layouts (Compact, Large scores, Map only).
- **Help when something is wrong** – connection status (green / yellow waiting / red error), diagnostics with the fix,
  *Copy diagnostics* to paste into an e-mail or a GitHub issue, update notice from GitHub Releases.

## Online scores

![Online scores box](docs/screenshot-scores.png)

The *Online scores* box shows the top 10 of the live scoreboard of [contestonlinescore.com](https://contestonlinescore.com/)
for the contest open in N1MM+ and your category (both *Auto*, or chosen from the two drop-down lists):
rank, call, score, QSOs and multipliers, refreshed about every 2 minutes.

- Your call is highlighted in yellow; if you are below 10th place it is shown after "⋯" with your rank.
- **Not on the site?** If your logger does not send the score (or it has not arrived yet), your row appears
  in **red** with score, QSOs and multipliers taken from N1MM+ and the rank calculated from the online scores.
  This needs the **Score** broadcast in N1MM+ (the guided setup turns it on).
- ▴ in the title collapses the box (nothing is downloaded while it is collapsed); drag the invisible borders
  between columns to resize them.
- The site has no official API: the public page is read like a browser does, with credit to the source.

## Mouse tips

![Right-click menu](docs/screenshot-menu.png)

- **Right click** anywhere: choose which boxes to show. Turn them all off and only the map remains.
- **Move a box**: drag it by its title (⠿) in the panel or onto the map; double click on the title puts it back.
- **Resize**: drag the bottom-right corner (double click = automatic). − / + change the text size.
- **Table columns** (Online scores, Last QSOs): drag the invisible border between two columns (double click = automatic).
- **Map**: mouse wheel to zoom, drag to move, double click or ⟲ for the whole map. Click on a blinking subdivision = QSY.
- **⤺** at the top: back to the original layout, hidden boxes included.
- Settings → General: colour-blind colours, new multiplier sound, ready-made layouts. Settings → Info → Tips.

| Colour-blind palette | Light theme, panel below the map |
|---|---|
| ![Colour-blind palette](docs/screenshot-colorblind.png) | ![Light theme](docs/screenshot-light.png) |

## Verify the exe

Release executables are **built by GitHub Actions** from these sources (`.github/workflows/release.yml`).
Compare the hash with `SHA256SUMS.txt` (`Get-FileHash .\HamContestMap.exe -Algorithm SHA256`) or verify the
attestation with `gh attestation verify HamContestMap.exe --repo iu3bty/HamContestMap`.

## Build from source

Go 1.27.5 or later (go.mod asks for it; older Go downloads it by itself), no external dependencies:

```bash
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -H windowsgui -buildid=" -o HamContestMap.exe .
```

## Translations

Built-in translations are in `web/lang/*.json`. To fix one or add a language, put a JSON file in a `lang`
folder next to the exe, starting from `lang/template.json` (keys are the Italian texts, values the translation;
missing texts are shown in English). Arabic (`ar.json`) switches the page to right-to-left. Pull requests and issues are welcome.

## Code signing policy

The project is applying for free code signing from SignPath Foundation: see [docs/CODE_SIGNING_POLICY.md](docs/CODE_SIGNING_POLICY.md)
(what is signed, team roles and privacy).

## Licence

**MIT** – see [LICENSE](LICENSE). Maps: react-italy-map (MIT, ISTAT), Natural Earth (public domain), Statistics Canada and Elections Canada (Open Government Licence – Canada, Canadian QSO Party maps) and, for the 9A DX map, OpenStreetMap contributors (ODbL) –
see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Online scores are read from the public pages of
contestonlinescore.com and belong to their authors.
