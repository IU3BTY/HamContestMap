## Ham Contest Map v1.2.3 by IU3BTY

Live contest multiplier map for **N1MM Logger+** (Windows).

### New in v1.2.3
- **Grayline**: Settings → General → *Grayline day/night* shows night and the grey line (sunrise/sunset terminator) on the world maps (DXCC countries, CQ and ITU zones), updated every minute; a yellow dot marks where the Sun is at the zenith. Off by default.
- **Save the map as an image**: the 📷 button under the zoom buttons saves a PNG of the map as you see it, with the contest name, your call, the date and "I worked 98/110 provinces": ready to share on social media at the end of the contest.
- **DXLog.net support**: in the setup wizard, step 2 is now *Logger*: choose N1MM+ or DXLog.net and the UDP port (default 12060, editable). QSOs (N1MM format or DXLog's own), radio frequency and cluster spots from DXLog.net are read like those from N1MM+; the wizard reads the DXLog.net configuration, shows what is missing and **"Set up DXLog.net for me"** fixes it (QSO/radio/spot broadcast, N1MM format, *Send spots to SmartSDR*, *Receive broadcasts* for click = QSY, automatic reconnection to the cluster at start), with a backup copy; spots on DXLog's default port 13063 are received too. Click on a spot = QSY works with DXLog.net too.
- **New contests: Oceania DX CW and Oceania DX SSB** (N1MM+ and DXLog.net): prefixes as call areas (VK1-VK8, ZL1-ZL4…) and DXCC countries, per band; outside Oceania only Oceania counts and the map opens zoomed on Oceania; rare Oceania entities preset in Settings.
- **All contests recognised from DXLog.net too**: every contest has its DXLog.net name (e.g. "CQ World Wide", "9A DX", "A.R.I. International DX Contest", the QSO Parties); when DXLog uses one name for CW and SSB, the right one is chosen from the mode.
- **Several spots in one area of the map**: each click QSYs to the next spot; the order (newest → oldest or oldest → newest) is chosen in Settings → Mults Advisor.
- **Resume Log from DXLog.net**: with DXLog.net chosen as logger, «Resume Log» reads the DXLog.net log (.dxn file) and finds it by itself: the last logs opened in DXLog.net come first, then the .dxn files in Documents. QSOs already on the map are not doubled. If DXLog.net does not send the received exchange (e.g. the county in HA DX), the program reads it from the .dxn log that DXLog is writing, so the area is coloured anyway; Resume Log also completes QSOs that arrived without it. With DXLog.net running, the **category** (single/multi operator, power) and the **mode** are read from the open DXLog log, as with N1MM+ (MIXED = all modes).
- **CTY file always up to date** (Settings → Support Files, the former *Call History* tab): every week the program checks for a new version and installs it by itself (can be turned off); **Update CTY file** downloads the latest DXCC prefix file from country-files.com (AD1C), or takes the up-to-date one that N1MM+ keeps on your PC, whichever is newer; a cty.dat downloaded by hand works too. Prefixes change during the year, so spots and world maps stay right.
- Fixed: a rare error when changing contest right after a new multiplier.
- Fixed: the header now shows the logger really sending data (N1MM+ or DXLog.net) and turns yellow as soon as that program is closed.
- Fixed: "Set up N1MM+ for me" turns on *Enable Call History Lookup* again also when N1MM+ has removed the line from its settings.
- Fixed: the CTY file taken from N1MM+ (wl_cty.dat) was read only in part (many US, Canadian and Australian calls unknown); now it is read completely, every CTY file is checked with known callsigns before use, and the full file from country-files.com is preferred.
- The logger chosen in the setup wizard (N1MM+ at first start) is kept after a restart; the **Set up DXLog.net for me** button is always available, in the wizard and in Settings → Logger.
- Fixed: starting a new version while an older one was still open sometimes reopened the old one; now the old copy is always closed and replaced.

### Also in v1.2.2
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
1. Download **HamContestMap_v1.2.3.zip** below and **extract it** into a folder (e.g. `Documents\HamContestMap`). Do not start the program from inside the zip: QSOs and settings would be lost.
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

### Novità della v1.2.3
- **Grayline**: Impostazioni → Generale → *Grayline giorno/notte* mostra la notte e la linea grigia (alba/tramonto) sulle mappe del mondo (paesi DXCC, zone CQ e ITU), aggiornate ogni minuto; un punto giallo indica dove il Sole è allo zenit. Spenta all'inizio.
- **Salva la mappa come immagine**: il tasto 📷 sotto i tasti dello zoom salva un PNG della mappa come la vedi, con nome del contest, nominativo, data e "Ho collegato 98/110 province": pronta da condividere sui social a fine contest.
- **Supporto DXLog.net**: nella configurazione guidata il passo 2 ora è *Logger*: scegli N1MM+ o DXLog.net e la porta UDP (predefinita 12060, modificabile). QSO (formato N1MM o quello di DXLog), frequenza della radio e spot del cluster di DXLog.net vengono letti come quelli di N1MM+; la procedura legge la configurazione di DXLog.net, mostra cosa manca e **"Configura DXLog.net per me"** lo sistema (broadcast di QSO, radio e spot, formato N1MM, *Send spots to SmartSDR*, *Receive broadcasts* per il clic = QSY, riconnessione automatica al cluster all'avvio), con copia di sicurezza; gli spot sulla porta predefinita di DXLog 13063 arrivano comunque. Clic su uno spot = QSY funziona anche con DXLog.net.
- **Nuovi contest: Oceania DX CW e Oceania DX SSB** (N1MM+ e DXLog.net): prefissi come aree di nominativo (VK1-VK8, ZL1-ZL4…) e paesi DXCC, per banda; fuori dall'Oceania conta solo l'Oceania e la mappa parte ingrandita sull'Oceania; entità rare dell'Oceania già nelle Impostazioni.
- **Tutti i contest riconosciuti anche da DXLog.net**: ogni contest ha il suo nome DXLog.net (es. "CQ World Wide", "9A DX", "A.R.I. International DX Contest", i QSO Party); quando DXLog usa un solo nome per CW e SSB si sceglie quello giusto dal modo.
- **Più spot nella stessa zona della mappa**: ogni clic fa QSY sullo spot successivo; l'ordine (dal più recente al più vecchio o il contrario) si sceglie in Impostazioni → Aiutante Moltiplicatori.
- **Riprendi Log da DXLog.net**: con DXLog.net scelto come logger, «Riprendi Log» legge il log di DXLog.net (file .dxn) e lo trova da solo: prima gli ultimi log aperti in DXLog.net, poi i file .dxn in Documenti. I QSO già sulla mappa non vengono doppiati. Se DXLog.net non manda lo scambio ricevuto (per esempio la contea nell'HA DX), il programma lo legge dal log .dxn che DXLog sta scrivendo, quindi la zona si colora comunque; Riprendi Log completa anche i QSO arrivati senza. Con DXLog.net in funzione la **categoria** (singolo/multi operatore, potenza) e il **modo** si leggono dal log aperto in DXLog, come con N1MM+ (MIXED = tutti i modi).
- **File CTY sempre aggiornato** (Impostazioni → File di Supporto, la vecchia scheda *Call History*): ogni settimana il programma controlla se c'è una versione nuova e la installa da solo (si può disattivare); **Aggiorna file CTY** scarica il file dei prefissi DXCC più recente da country-files.com (AD1C) oppure prende quello aggiornato che N1MM+ tiene sul PC, il più nuovo dei due; va bene anche un cty.dat scaricato a mano. I prefissi cambiano durante l'anno: così spot e mappe mondiali restano giusti.
- Corretto: un raro errore cambiando contest subito dopo un nuovo moltiplicatore.
- Corretto: in alto compare il logger che manda davvero i dati (N1MM+ o DXLog.net) e il pallino diventa giallo appena quel programma viene chiuso.
- Corretto: «Configura N1MM+ per me» riattiva *Enable Call History Lookup* anche quando N1MM+ ha tolto la riga dalle sue impostazioni.
- Corretto: il file CTY preso da N1MM+ (wl_cty.dat) veniva letto solo in parte (molti nominativi USA, canadesi e australiani sconosciuti); ora si legge per intero, ogni file CTY viene provato con nominativi noti prima di usarlo e si preferisce quello completo di country-files.com.
- Il logger scelto nella configurazione guidata (N1MM+ alla prima apertura) resta anche dopo un riavvio; il pulsante **Configura DXLog.net per me** è sempre disponibile, nella procedura guidata e in Impostazioni → Logger.
- Corretto: avviando una versione nuova con quella vecchia ancora aperta, a volte restava in funzione la vecchia; ora la copia vecchia viene sempre chiusa e sostituita.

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
1. Scarica **HamContestMap_v1.2.3.zip** qui sotto ed **estrailo** in una cartella (es. `Documenti\HamContestMap`). Non avviare il programma dall'interno dello zip: QSO e impostazioni andrebbero persi.
2. Avvia **HamContestMap.exe**.
3. Segui la **configurazione guidata**: lingua, controllo di N1MM+ (con *Configura N1MM+ per me*, a N1MM+ chiuso) e test UDP.

Avviso SmartScreen «Windows ha protetto il PC»: **Ulteriori informazioni → Esegui comunque**. Firewall: **Consenti** sulle reti private (serve solo se N1MM+ è su un altro PC).
Problemi? ⚙ → N1MM+ → **Copia diagnostica** e incollala in una nuova *Issue*.
