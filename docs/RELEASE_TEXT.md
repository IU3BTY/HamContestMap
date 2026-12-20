## Ham Contest Map v1.2.2 by IU3BTY

Live contest multiplier map for **N1MM Logger+** (Windows).

### New in v1.2.2
- **"To check" spots**: in the missing spots box, spots of stations of the host country that are not in the call history (unknown area, maybe a new multiplier) are listed in grey with "?", below the spots with a known area. Click to QSY. Switch *To check* in the box title.
- **Learning call history**: when you work a station of the host country that was not in the call history, the call is added with the area received in the exchange, so its next spot lands on the right area (Settings → Call history to turn it off).
- **Last QSOs**: column headers with widths you can drag; always the latest QSOs of the contest whatever tab is shown; *NEW* now says which multiplier it was (NEW AREA, NEW DXCC, NEW ITU + DXCC…), following the contest rules and your role.
- **Spot filters** (DXCC countries and zones tabs, world contests): *Select Continents* (WW or any mix of EU/AS/AF/NA/SA/OC) and *Select Azimuth* (50° sectors from your station, "0° or 350°" for the north), from the call prefix. Both start empty at every launch.
- **Your QTH locator** (e.g. JN65BU) in the setup wizard (step 1, checked as you type) and in Settings → Mults Advisor: the spot azimuth starts from it; it is saved with the settings.
- **Missing spots in aligned columns** (prefix, call, frequency, mode, minutes), side by side with a vertical line in a wide box; hovering a spot shows the **spotter**, the spot time (UTC), azimuth and continent.
- − / + now change the text size of the spots and Last QSOs boxes in the grid layout too; the *To check* switch has the same size as *Qsy* and *Rare*.

### Also in v1.2.1
- **Subdivisions + DXCC countries**: in contests where both count (9A DX, ARI DX, Russian DX, Ukrainian DX, YO DX, YU DX, UK/EI DX, EA RTTY, CQ 160 m, ARRL 10 m, ARRL RTTY Roundup, CQ WW RTTY, Russian WW RTTY, Ukrainian DX DIGI, UBA DX) two tabs above the map switch between the subdivisions and a **DXCC world map**, each with the number of mults worked.
- **Continent buttons** WW · EU · AS · AF · NA · SA · OC: zoom, count and missing list for that continent only.
- Countries that are not multipliers under the contest rules are grey and not counted (e.g. I/IS in ARI DX, YO in YO DX, W/VE in CQ 160).
- **CQ WW CW, SSB and RTTY** are one entry each, with tabs *CQ zones* / *DXCC countries* (RTTY also *States/provinces*); QSOs of the old separate entries are moved automatically.
- **Tabs follow your station** (DX / local): only the multipliers that count for you are shown; new local-station tabs for SP DX, PACC, ARRL DX, WAG, JIDX, LZ DX and more (DXCC countries, CQ/ITU zones).
- **New contests**: **RDA Contest** (2784 Russian districts with their borders from OpenStreetMap, missing districts in the tooltip, most wanted districts and a built-in call history of ~19,000 Russian calls), **ARI Sections Contest (HF)** (279 ARI sections, per band and mode), **EU DX Contest** (275 EU regions + DXCC countries), **WAE DX** CW/SSB/RTTY (countries + call areas W, VE, VK, ZL, ZS, JA, PY, RA8/9/0 from the call sign; European and non-European stations count different multipliers) and **SAC** Scandinavian Activity Contest (Scandinavian call areas; DXCC countries for Scandinavian stations).
- Fixed: spots in modes the contest does not allow are no longer reported (e.g. a CW spot in ARRL DX SSB).
- **Smartphone view**: the QR code now contains only the PC address.
- **Qsy advisor** for DXCC countries: after a QSO with a foreign station it shows the bands (or modes) still missing for that country; missing-country spots and the 25 most wanted entities (GDXF 2025) as rares.

### Also in v1.2
- **New contests**: NAQP CW/SSB, ARRL 10 m, ARRL Sweepstakes CW/SSB, ARRL 160 m (ARRL/RAC section map), NA Sprint CW/SSB/RTTY, Russian 160 m, EA PSK63, SP DX RTTY, West Virginia QSO Party.
- **World maps**: CQ WW CW/SSB (40 CQ zones), IARU HF (90 ITU zones) and a DXCC map (340 entities) for CQ WW countries or any contest. Spots are placed from the call sign prefix (CTY file).
- **Smartphone view**: Settings → Smartphone shows a QR code; scan it and the map opens on your phone or tablet, read-only. The phone must be connected via Wi-Fi to the same network as the PC.

### Also in v1.1.1
- **9A DX Contest (Croatian DX)**: map of the 34 Croatian licence-plate areas (BJ … ZU), multipliers per band and mode, automatic detection of the N1MM+ contest *9ADX*, call history downloaded automatically and rare areas computed from it.
- Croatian letters in the exchange are accepted (ŠI, VŽ, ŽU, KŽ, PŽ).

### Install in 3 steps
1. Download **HamContestMap_v1.2.2.zip** below and **extract it** into a folder (e.g. `Documents\HamContestMap`). Do not start the program from inside the zip: QSOs and settings would be lost.
2. Start **HamContestMap.exe**.
3. Follow the **setup wizard**: language, N1MM+ check (with a one-click *Set up N1MM+ for me*, N1MM+ must be closed) and UDP test.

### Windows warnings (normal for free, unsigned programs)
- **SmartScreen** «Windows protected your PC»: click **More info → Run anyway**.
- **Firewall** prompt at first start: choose **Allow** on private networks (needed only if N1MM+ runs on another PC).
- Antivirus: the exe is built by GitHub from the public source code (see *Verify*); you can also check it on virustotal.com.

### Verify the download
`SHA256SUMS.txt` lists the SHA-256 of the exe and of the zip. In PowerShell: `Get-FileHash .\HamContestMap.exe -Algorithm SHA256`.
With the GitHub CLI: `gh attestation verify HamContestMap.exe --repo iu3bty/HamContestMap`.

### Problems?
Settings ⚙ → N1MM+ → **Copy diagnostics** and paste it in a new *Issue* here on GitHub.

Languages: Italian, English; first drafts (corrections welcome) of Spanish, Portuguese, French, German, Japanese, Russian.

---

### Novità della v1.2.2
- **Spot "Da verificare"**: nel riquadro degli spot mancanti, sotto gli spot con la zona nota, compaiono in grigio con "?" le stazioni del paese che non sono nella call history (zona sconosciuta, forse un moltiplicatore nuovo). Clic: QSY. Interruttore *Da verificare* nel titolo del riquadro.
- **Call history che impara**: quando colleghi una stazione del paese che non era nella call history, il nominativo viene aggiunto con la zona ricevuta nello scambio, così il suo spot successivo finisce sulla zona giusta (si spegne in Impostazioni → Call history).
- **Ultimi QSO**: intestazione con colonne ridimensionabili trascinando i bordi; sempre gli ultimi QSO del contest qualunque scheda sia aperta; al posto di *NUOVO* il tipo di moltiplicatore (NEW AREA, NEW DXCC, NEW ITU + DXCC…), secondo il regolamento e il tuo ruolo.
- **Filtri degli spot** (schede Paesi DXCC e Zone, contest mondiali): *Seleziona continenti* (WW o EU/AS/AF/NA/SA/OC anche insieme) e *Seleziona azimut* (settori di 50° dalla tua stazione, "0° o 350°" per il nord), ricavati dal prefisso del nominativo. A ogni avvio partono vuoti.
- **Il tuo locatore** (es. JN65BU) nella configurazione guidata (passo 1, controllato mentre scrivi) e in Impostazioni → Aiutante Moltiplicatori: l'azimut degli spot parte da lì; resta salvato con le impostazioni.
- **Spot mancanti in colonne allineate** (sigla, nominativo, frequenza, modo, minuti), affiancati con una riga verticale se il riquadro è largo; passando il mouse su uno spot: **spotter**, ora dello spot (UTC), azimut e continente.
- − / + cambiano la dimensione del testo degli spot e degli Ultimi QSO anche con i riquadri a griglia; l'interruttore *Da verificare* ha la stessa misura di *Qsy* e *Rare*.

### Novità della v1.2.1
- **Suddivisioni + paesi DXCC**: nei contest in cui contano entrambi, sopra la mappa ci sono le schede *Suddivisioni* / *Zone* / *Paesi DXCC*, con i pulsanti dei continenti WW · EU · AS · AF · NA · SA · OC (zoom, conteggio e mancanti del solo continente).
- I paesi che per il regolamento non sono moltiplicatori sono grigi e non contano (es. I/IS nell'ARI DX, YO nello YO DX).
- **CQ WW CW, SSB e RTTY** in una voce ciascuno, con le schede *Zone CQ* / *Paesi DXCC* (RTTY anche *Stati/province*); i QSO delle vecchie voci separate vengono spostati da soli.
- **Le schede seguono la tua stazione** (DX / locale): vedi solo i moltiplicatori che contano per te.
- **Nuovi contest**: **RDA Contest** (2784 distretti russi con i loro confini da OpenStreetMap, distretti mancanti nel riquadro, distretti più ricercati e call history di circa 19.000 nominativi russi), **Contest delle Sezioni ARI (HF)** (279 sezioni, schede *Sezioni* e *Province*, file UDC/SEC per N1MM+), **EU DX Contest**, **WAE DX** CW/SSB/RTTY, **SAC** CW/SSB.
- Corretto: gli spot in modi che il contest non prevede non vengono più segnalati (es. spot CW nell'ARRL DX SSB).
- **Vista da smartphone**: il QR code ora contiene solo l'indirizzo del PC.

### Novità della v1.2
- **Nuovi contest**: NAQP CW/SSB, ARRL 10 m, ARRL Sweepstakes CW/SSB, ARRL 160 m (mappa delle sezioni ARRL/RAC), NA Sprint CW/SSB/RTTY, Russian 160 m, EA PSK63, SP DX RTTY, West Virginia QSO Party.
- **Mappe mondiali**: CQ WW CW/SSB (40 zone CQ), IARU HF (90 zone ITU) e mappa DXCC (340 entità) per i paesi del CQ WW o per qualsiasi contest. Gli spot sono posizionati dal prefisso del nominativo (file CTY).
- **Vista da smartphone**: Impostazioni → Smartphone mostra un QR code; inquadralo e la mappa si apre sul telefono o tablet, in sola lettura. Il telefono deve essere collegato via Wi-Fi alla stessa rete del PC.

### Anche nella v1.1.1
- **9A DX Contest (Croatian DX)**: mappa delle 34 zone targa croate, moltiplicatori per banda e modo, riconoscimento automatico del contest *9ADX* di N1MM+, call history scaricata da sola e zone rare calcolate da essa.

### Installazione in 3 passi
1. Scarica **HamContestMap_v1.2.2.zip** qui sotto ed **estrailo** in una cartella (es. `Documenti\HamContestMap`). Non avviare il programma dall'interno dello zip: QSO e impostazioni andrebbero persi.
2. Avvia **HamContestMap.exe**.
3. Segui la **configurazione guidata**: lingua, controllo di N1MM+ (con *Configura N1MM+ per me*, a N1MM+ chiuso) e test UDP.

Avviso SmartScreen «Windows ha protetto il PC»: **Ulteriori informazioni → Esegui comunque**. Firewall: **Consenti** sulle reti private (serve solo se N1MM+ è su un altro PC).
Problemi? ⚙ → N1MM+ → **Copia diagnostica** e incollala in una nuova *Issue*.
