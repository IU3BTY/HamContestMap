## Ham Contest Map v1.2.0 by IU3BTY

Live contest multiplier map for **N1MM Logger+** (Windows).

### New in v1.2
- **New contests**: NAQP CW/SSB, ARRL 10 m, ARRL Sweepstakes CW/SSB, ARRL 160 m (ARRL/RAC section map), NA Sprint CW/SSB/RTTY, Russian 160 m, EA PSK63, SP DX RTTY, West Virginia QSO Party.
- **World maps**: CQ WW CW/SSB (40 CQ zones), IARU HF (90 ITU zones) and a DXCC map (340 entities) for CQ WW countries or any contest. Spots are placed from the call sign prefix (CTY file).
- **Smartphone view**: Settings → Smartphone shows a QR code; scan it and the map opens on your phone or tablet, read-only. The phone must be connected via Wi-Fi to the same network as the PC.

### Also in v1.1.1
- **9A DX Contest (Croatian DX)**: map of the 34 Croatian licence-plate areas (BJ … ZU), multipliers per band and mode, automatic detection of the N1MM+ contest *9ADX*, call history downloaded automatically and rare areas computed from it.
- Croatian letters in the exchange are accepted (ŠI, VŽ, ŽU, KŽ, PŽ).

### Install in 3 steps
1. Download **HamContestMap_v1.2.0.zip** below and **extract it** into a folder (e.g. `Documents\HamContestMap`). Do not start the program from inside the zip: QSOs and settings would be lost.
2. Start **HamContestMap.exe**.
3. Follow the **setup wizard**: language, N1MM+ check (with a one-click *Set up N1MM+ for me*, N1MM+ must be closed) and UDP test.

### Windows warnings (normal for free, unsigned programs)
- **SmartScreen** «Windows protected your PC»: click **More info → Run anyway**.
- **Firewall** prompt at first start: choose **Allow** on private networks (needed only if N1MM+ runs on another PC).
- Antivirus: the exe is built by GitHub from the public source code (see *Verify*). VirusTotal scan: VIRUSTOTAL_LINK

### Verify the download
`SHA256SUMS.txt` lists the SHA-256 of the exe and of the zip. In PowerShell: `Get-FileHash .\HamContestMap.exe -Algorithm SHA256`.
With the GitHub CLI: `gh attestation verify HamContestMap.exe --repo GITHUB_USER/HamContestMap`.

### Problems?
Settings ⚙ → N1MM+ → **Copy diagnostics** and paste it in a new *Issue* here on GitHub.

Languages: Italian, English; first drafts (corrections welcome) of Spanish, Portuguese, French, German, Japanese, Russian.

---

### Novità della v1.2
- **Nuovi contest**: NAQP CW/SSB, ARRL 10 m, ARRL Sweepstakes CW/SSB, ARRL 160 m (mappa delle sezioni ARRL/RAC), NA Sprint CW/SSB/RTTY, Russian 160 m, EA PSK63, SP DX RTTY, West Virginia QSO Party.
- **Mappe mondiali**: CQ WW CW/SSB (40 zone CQ), IARU HF (90 zone ITU) e mappa DXCC (340 entità) per i paesi del CQ WW o per qualsiasi contest. Gli spot sono posizionati dal prefisso del nominativo (file CTY).
- **Vista da smartphone**: Impostazioni → Smartphone mostra un QR code; inquadralo e la mappa si apre sul telefono o tablet, in sola lettura. Il telefono deve essere collegato via Wi-Fi alla stessa rete del PC.

### Anche nella v1.1.1
- **9A DX Contest (Croatian DX)**: mappa delle 34 zone targa croate, moltiplicatori per banda e modo, riconoscimento automatico del contest *9ADX* di N1MM+, call history scaricata da sola e zone rare calcolate da essa.

### Installazione in 3 passi
1. Scarica **HamContestMap_v1.2.0.zip** qui sotto ed **estrailo** in una cartella (es. `Documenti\HamContestMap`). Non avviare il programma dall'interno dello zip: QSO e impostazioni andrebbero persi.
2. Avvia **HamContestMap.exe**.
3. Segui la **configurazione guidata**: lingua, controllo di N1MM+ (con *Configura N1MM+ per me*, a N1MM+ chiuso) e test UDP.

Avviso SmartScreen «Windows ha protetto il PC»: **Ulteriori informazioni → Esegui comunque**. Firewall: **Consenti** sulle reti private (serve solo se N1MM+ è su un altro PC).
Problemi? ⚙ → N1MM+ → **Copia diagnostica** e incollala in una nuova *Issue*.
