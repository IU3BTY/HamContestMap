# Ham Contest Map

🇬🇧 [English](README.md) · 🇮🇹 Italiano

**La mappa dei moltiplicatori geografici dei contest HF, collegata in tempo reale a N1MM Logger+.**
by **IU3BTY** — Valerio Spagnolo

![Ham Contest Map – tema scuro](docs/screenshot-dark.png)

Evoluzione di *Contest 40-80 Map v1.0*: stesso funzionamento, ora per più contest e con una grafica nuova
(barra in alto con il rilevamento automatico, mappa a scheda con legenda, Advisor Window, impostazioni a schede, tema scuro o chiaro).
Ogni QSO registrato in N1MM+ colora di giallo la suddivisione collegata (provincia, voivodato, cantone,
dipartimento…). Il contest e il tuo ruolo (stazione **DX** o **locale**) vengono riconosciuti da soli,
e la mappa segue il regolamento: cosa conta, per chi, per banda o anche per modo.

**Software gratuito**: niente pubblicità, niente abbonamenti, tutte le funzioni per tutti. Se ti è stato utile puoi offrire un caffè all'autore (☕ Coffee, in fondo alle Impostazioni): del tutto facoltativo.

## Guardalo in azione

![Ogni QSO registrato in N1MM+ colora la sua provincia; il nuovo moltiplicatore lampeggia in rosso](docs/img/demo-qso.gif)

*ARI 40/80: ogni QSO registrato in N1MM+ colora la sua provincia, i nuovi moltiplicatori lampeggiano in rosso, gli spot mancanti lampeggiano (clic = QSY).*

![Mappa del mondo con linea grigia e zoom per continente](docs/img/demo-world.gif)

*CQ WW: paesi DXCC con la linea grigia (giorno/notte) e i tasti WW · EU · AS … per lo zoom.*

| | |
|---|---|
| ![Spot mancanti con filtri per continente e azimut, spot "Da verificare"](docs/img/spots.png) | ![Qsy Mults: bande e modi che mancano per quel moltiplicatore](docs/img/qsy-advisor.png) |
| **Spot dei moltiplicatori mancanti**: filtri per continente e azimut, stazioni "Da verificare" non in call history | **Qsy Mults** (Advisor Window): dopo ogni QSO, le bande/modi dove quel moltiplicatore manca ancora |
| ![Contest RDA: 2784 distretti russi](docs/img/rda-districts.png) | ![Ultimi QSO con il tipo di nuovo moltiplicatore](docs/img/last-qsos.png) |
| **Contest RDA**: 2784 distretti russi | **Ultimi QSO**: NEW AREA, NEW ITU + DXCC… |
| ![Mappa salvata come immagine da condividere](docs/img/share-image.png) | ![Mappa del mondo con la linea grigia](docs/img/world-grayline.png) |
| **📷 Salva la mappa come immagine** a fine contest | **Grayline** sulle mappe del mondo |

## Avvio rapido

1. Scarica `HamContestMap_vX.Y.Z.zip` da **Releases** ed **estrailo** in una cartella (es. `Documenti\HamContestMap`):
   non avviarlo dall'interno dello zip.
2. Avvia `HamContestMap.exe` (la prima volta Windows può mostrare l'avviso SmartScreen: vedi sotto).
3. Segui la **Configurazione guidata**: lingua, controllo di N1MM+ (il pulsante **Configura N1MM+ per me**
   scrive le impostazioni giuste in N1MM+, con copia di sicurezza) e test UDP.
4. Apri N1MM+ con il contest: viene riconosciuto da solo (contest, stazione DX/locale, categoria).
5. Fai un QSO: la suddivisione si colora di giallo.

---

## Contest supportati (v1.2)

| Contest | Nome in N1MM+ | Mappa | Conta per chi è DX | Conta per chi è locale |
|---|---|---|---|---|
| ARI 40/80 | ARI-80-40 (UDC incluso) | 110 province IT | banda e modo | banda e modo |
| ARI International DX | ARIDX | 110 province IT | per banda | — (DXCC) |
| SP DX | SPDX | 16 voivodati PL | per banda | — (DXCC) |
| YO DX HF | YOHFDX | 42 judete RO | per banda | — (DXCC) |
| HA DX | HADX | 20 megye HU | per banda | per banda |
| PACC | PACC | 12 province NL | banda e modo | — (DXCC) |
| Helvetia | HELVETIA | 26 cantoni CH | per banda | per banda |
| S.M. El Rey de España CW | KINGEACW | 52 province ES + SMR | per banda | per banda |
| S.M. El Rey de España SSB | KINGEASSB | 52 province ES + SMR | per banda | per banda |
| Coupe du REF CW | REFCW | 96 dipartimenti FR + 00 + DOM/TOM | per banda | per banda |
| Coupe du REF SSB | REFSSB | 96 dipartimenti FR + 00 + DOM/TOM | per banda | per banda |
| Russian DX | RUSSIANDX | 89 oblast (lista SRR) + FJ, AN | per banda | per banda |
| Ukrainian DX | UKRAINDX | 27 oblast (lista URDXC) | per banda | — (DXCC/WAE) |
| ARRL International DX CW / SSB | ARRLDXCW / ARRLDXSSB | 48 stati USA + DC + 13 province/territori VE + LB | per banda | — (DXCC) |
| CQ WW 160 m CW / SSB | CQ160CW / CQ160SSB | 48 stati USA + DC + province VE + LB | per banda (solo 160 m) | per banda |
| JIDX CW / SSB | JIDXCW / JIDXSSB | 47 prefetture JA (numeri JARL) + 48-50 JD1 | per banda | — (DXCC + zone CQ) |
| LZ DX | LZDX | 28 distretti LZ | per banda | — (zone ITU + DXCC) |
| Portugal Day | PORTUGAL | 18 distretti CT + 30 comuni CU/CT3 | per banda | per banda |
| RAC Canada Day / Winter | RAC | 13 province/territori VE | banda e modo | banda e modo |
| YU DX | YUDX | 30 distretti YU (lista YUDXC) | per banda | — (DXCC) |
| UBA DX CW / SSB | UBACW / UBASSB | sezioni UBA, colorate sulla provincia belga | per banda | — (DXCC) |
| OK/OM DX CW / SSB | OKOMDX / UDC_OKOMDXSSB | 164 okresy OK/OM, colorati sul kraj | per banda | — (WPX/DXCC) |
| EA RTTY | EARTTY | 52 province ES + HQ (EA4URE) | per banda | per banda |
| México RTTY | XERTTY | 32 stati XE (sigle FMRE) | per banda | per banda |
| ARRL RTTY Roundup | ARRLRTTY | 48 stati + DC + province VE + LB | una volta nel contest | una volta nel contest |
| NAQP RTTY | NAQPRTTY | 50 stati + DC + province VE | per banda | per banda |
| CQ WW RTTY | CQWWRTTY | tre schede: 48 stati + province VE (QTH W/VE), 40 zone CQ, paesi DXCC | per banda | per banda |
| Russian WW RTTY | RUSDXRTTY | oblast (lista SRR) | per banda | per banda |
| Ukrainian DX DIGI | UKRAINDIGI | 27 oblast | banda e modo (RTTY/PSK) | banda e modo |
| UK/EI DX CW / SSB | UKEIDXCW / UKEIDXSSB | 155 distretti UK/EI, colorati su regione GB, contea EI, NI, isole della Corona | per banda | per banda |
| 9A DX (Croatian DX) | 9ADX | 34 zone targa 9A (aree di registrazione, NN 130/2017) | banda e modo | — (zone ITU + DXCC/WAE) |
| Worked All Germany | WAG | 24 distretti DARC (lettera del DOK) + Z (VFDB) | banda e modo | — (DXCC/WAE) |
| NAQP CW / SSB (v1.2) | NAQPCW / NAQPSSB | 50 stati + DC + province VE | per banda | per banda |
| ARRL 10 m (v1.2) | ARRL10 | 48 stati + DC + 13 VE + 32 stati XE (+ AK, HI, LB) | per modo (CW, SSB) | per modo |
| ARRL Sweepstakes CW / SSB (v1.2) | SSCW / SSSSB | 85 sezioni ARRL/RAC | una volta nel contest | una volta nel contest |
| ARRL 160 m (v1.2) | ARRL160 | sezioni ARRL/RAC | una volta nel contest | una volta nel contest |
| NA Sprint CW / SSB / RTTY (v1.2) | SPRINTCW / SPRINTSSB / SPRINTRTTY | 48 stati + DC + province VE | una volta nel contest | una volta nel contest |
| Russian 160 m (v1.2) | RUSSIAN160 | oblast (lista SRR) | per modo (CW, SSB) | per modo |
| EA PSK63 (v1.2) | EAPSK63 | 52 province ES + HQ | per banda | per banda |
| SP DX RTTY (v1.2) | SPDXRTTY | 16 voivodati PL | per banda | per banda |
| CQ WW CW / SSB | CQWWCW / CQWWSSB | due schede: 40 zone CQ, paesi DXCC (340 entità) | per banda | per banda |
| DXCC, qualsiasi contest (v1.2) | scelta a mano | 340 entità DXCC | per banda | per banda |
| WW Digi (v1.2.4) | WWDIGI | 324 campi di locator (mondo) | campi per banda | campi per banda |
| ARRL International Digital (v1.2.4) | ARRLIDC | campi di locator | — (punti per distanza) | — |
| Stew Perry (v1.2.4) | STEWPERRY | campi di locator | — (punti per distanza) | — |
| CQ WW VHF (v1.2.4) | CQWWVHF | quadrati attorno al tuo QTH | quadrati per banda | quadrati per banda |
| ARRL VHF gen / giu / set (v1.2.4) | ARRLVHFJAN / JUN / SEP | quadrati attorno al tuo QTH | quadrati per banda | quadrati per banda |
| IARU R1 VHF/UHF (v1.2.4) | VHFREG1 | quadrati attorno al tuo QTH | — (1 punto per km) | — |
| CQ WPX CW / SSB / RTTY (v1.2.4) | CQ-WPX-CW / SSB / RTTY | paesi DXCC (prefissi WPX) | prefissi, una volta | prefissi, una volta |
| All Asian CW / SSB (v1.2.4) | AACW / AASSB | paesi DXCC (prefissi asiatici) | prefissi asiatici per banda | paesi DXCC per banda |
| CQ-M (v1.2.4) | CQMDX | paesi DXCC | per banda | per banda |
| KCJ (v1.2.4) | KCJ | 47 prefetture JA | per banda | per banda |
| DARC 10 m / DARC Xmas (v1.2.4) | DARC10M / XMAS | distretti DARC (DOK) | DOK per modo / per banda | DOK per modo / per banda |
| ARRL Field Day / Winter Field Day (v1.2.4) | FD / WFD | sezioni ARRL/RAC | — (promemoria) | — |
| WAPC (v1.2.4) | WAPC | 34 province cinesi + DXCC | per banda | per banda |
| LABRE DX (v1.2.4) | LABRE_DX | 27 stati brasiliani + DXCC + HQ | per banda | per banda |
| YB DX (v1.2.5) | YBDX | aree di nominativo indonesiane (prefissi YB) + DXCC | prefissi YB e paesi DXCC per banda | tutti i prefissi e paesi DXCC per banda |
| SARTG New Year RTTY (v1.2.5) | SARTG-NY-RTTY | numeri di prefisso scandinavi (JW, JX, LA, OH, OY, OZ, SM, TF 0-9) + DXCC | per banda | per banda |
| IARU HF Championship (v1.2) | IARU | 90 zone ITU (mondo) | per banda (non per modo) | per banda |
| 43 QSO Party USA | QSOP_xx (es. QSOP_CA, QSOP_7QP, QSOP_NEWE, QSOP_WV) | contee dello stato (7QP e New England: più stati) | come da regolamento: una volta, per banda, per modo o banda e modo | — |

Nel 9A DX le zone targa sono ricostruite unendo i comuni (OpenStreetMap) secondo l'elenco ufficiale delle aree di
registrazione: i confini sono indicativi. Nel WAG i confini dei distretti DARC sono ricostruiti dai Kreise (NUTS 3) e sono indicativi. Nei contest UBA e OK/OM
il moltiplicatore è la sezione / l'okres: la mappa colora la provincia / il kraj a cui appartiene. QSO Party non inclusi
perché senza contorni pubblici delle loro aree: Hawaii, British Columbia, Ontario, Québec; NV (è comunque nel 7QP). West Virginia è aggiunto nella v1.2
(55 contee, sigle ufficiali dello sponsor). Le contee del Connecticut sono le 9 «planning region» e restano in elenco
senza contorno.

Novità v1.2.4: **21 contest nuovi (127 in tutto): WW Digi, ARRL International Digital, Stew Perry, CQ WW VHF, ARRL VHF gennaio / giugno / settembre, IARU Regione 1 VHF/UHF, CQ WPX CW / SSB / RTTY, All Asian CW / SSB, CQ-M, KCJ, DARC 10 m, DARC Xmas, ARRL Field Day, Winter Field Day, WAPC (Cina) e LABRE DX (Brasile)**; **mappe a locator** (campi del mondo e, per i contest VHF, i quadrati attorno al tuo QTH), **prefissi WPX** ricavati dal nominativo, **bande VHF/UHF** e modi FM / DIGI con categoria automatica da N1MM+ / DXLog.net, mappe di **Cina** (WAPC) e **Brasile** (LABRE DX).

Novità v1.2.5: **YB DX Contest** (grazie VR2XAB Chung), **SARTG New Year RTTY** (grazie IV3IPS Stefano), **interfaccia in arabo** da destra a sinistra (grazie Mohammad 8Z1IW, che ha anche corretto l'aggiornamento del file CTY e una chiusura improvvisa su alcuni PC Windows) mappa DXCC scelta da sola con i log DX / DXpedition e la scheda **☕ Coffee** in fondo alle Impostazioni per una donazione facoltativa con PayPal (il programma resta gratuito) il call history scaricato prima da Super Check History (poi dal sito di N1MM+), il controllo automatico degli aggiornamenti con finestra e download diretto del nuovo zip (si può spegnere) e i collegamenti a [HF Contest Hub](https://hfcontesthub.com/), il sito dell'autore con calendario, regolamenti e record dei contest. 19 contest in più (SCR, SST, SKCC, CVA e altri contest brasiliani, Russian WW MultiMode, Radio WW RTTY, Gagarin Cup, UBA ON/Spring, CNCW, Nevada QP) e altri 40 (HSC, ARRL 222 e 10 GHz, CWT, MST, CW Open, IOTA, EU HF Championship, YOTA, SCRY e altri, alcuni con la mappa DXCC generica). 5 QSO Party canadesi con mappe nuove (Atlantic Canada, British Columbia, Canadian Prairies, Ontario, Quebec) e regolamenti verificati sui siti ufficiali. Anche Hawaii QSO Party, NRAU-Baltic CW e SSB, UN DX e URC DX RTTY con mappe nuove. 198 contest in tutto.

Sempre nella v1.2.4: il **riquadro Propagazione** (aperture per banda e continente dagli spot RBN / cluster del Logger, tendenza, dB, storico, collegamento con l'Aiutante Moltiplicatori, avviso di apertura, SFI/Kp/A da NOAA, interruttore ON/OFF), **sempre in primo piano**, interfaccia in **greco**, l'**Advisor Window** (prima Aiutante Moltiplicatori) con il nuovo interruttore *Prop Msg*, confini più puliti su tutte le mappe e l'icona del programma.

v1.2.3: **grayline** (notte e linea grigia sulle mappe del mondo, Impostazioni → Generale), il tasto 📷 per **salvare la mappa come immagine** con "Ho collegato 98/110 province", pronta per i social, l'**aggiornamento del file CTY** (prefissi DXCC) automatico ogni settimana (Impostazioni → File di Supporto) e il **supporto a DXLog.net** (configurazione guidata → Logger, e «Riprendi log» dal log .dxn di DXLog.net).

Novità v1.2.2: negli spot mancanti la parte **"Da verificare"** (stazioni del paese non presenti nella call history, quindi con zona sconosciuta) e la **call history che impara** (i nominativi collegati per la prima volta vengono aggiunti con la zona ricevuta).

Suddivisioni + paesi DXCC (v1.2.1): nei contest in cui contano sia le suddivisioni sia i paesi DXCC, sopra la mappa ci sono due
schede, "Suddivisioni" e "Paesi DXCC", ciascuna con il numero di moltiplicatori collegati. La vista Paesi DXCC è la mappa
mondiale delle 340 entità con i pulsanti continente WW · EU · AS · AF · NA · SA · OC (zoom, conteggio ed elenco dei mancanti
del solo continente). I paesi che per il regolamento non sono moltiplicatori sono grigi. Dopo un QSO con una stazione straniera
l'interruttore Qsy Mults indica le bande (o i modi) che mancano per quel paese anche nella vista Suddivisioni.

| Contest | Paesi DXCC (stazione DX / locale) | Paesi esclusi |
|---|---|---|
| 9A DX | per banda e modo (+ scheda zone ITU) | — |
| ARI DX | per banda | I, IS |
| Russian DX | per banda | UA, UA9 (regolamento 2026) |
| Ukrainian DX | per banda | — (anche UR conta come paese) |
| YO DX | per banda | YO |
| YU DX | per banda | — |
| UK/EI DX CW / SSB | per banda | EI, G, GD, GI, GJ, GM, GU, GW |
| EA RTTY | per banda (lista EADX-100 ≈ DXCC) | — |
| CQ 160 m CW / SSB | per banda | K, VE (contano come stati/province) |
| ARRL 10 m | per modo | K, VE, XE, KH6, KL |
| ARRL RTTY Roundup | una volta nel contest | K, VE |
| CQ WW CW / SSB / RTTY | per banda (+ zone CQ, scheda a parte) | — |
| Russian WW RTTY | per banda | — |
| Ukrainian DX DIGI | per banda e modo | — |
| UBA DX CW / SSB | per banda | stazione DX: solo paesi UE; stazione ON: tutti |
| EU DX Contest (v1.2.1) | per banda | — (275 regioni UE nella scheda Suddivisioni) |
| SAC CW / SSB (v1.2.1) | stazione scandinava: per banda; DX: — | paesi scandinavi |

Nuovi contest v1.2.1:

| Contest | Nome in N1MM+ | Mappa | Stazione DX | Stazione locale |
|---|---|---|---|---|
| EU DX Contest | EUDX | 275 regioni UE (AT01 … SE21) + paesi DXCC | per banda | per banda |
| WAE DX CW, WAE DX SSB (due contest) | WAEDC (scelto dal modo) | paesi DXCC + aree di nominativo W, VE, VK, ZL, ZS, JA, PY, RA8/9/0 | solo paesi europei, per banda | solo fuori Europa (paesi e aree), per banda |
| WAE DX RTTY | WAEDC (modo RTTY) | come sopra | tutti, per banda | tutti, per banda |
| Oceania DX CW, Oceania DX SSB (due contest) | OCEANIA-DX-CW, OCEANIA-DX-SSB (o nome unico, scelto dal modo) | prefissi: aree di nominativo (VK1-VK8, ZL1-ZL4, W, JA…) e paesi DXCC | tutti, per banda | solo Oceania, per banda (mappa già ingrandita sull'Oceania) |
| Contest delle Sezioni ARI (HF) | SEZIONI | 279 sezioni ARI (codici ASC), colorate sulla provincia | — | per banda e modo (CW, SSB, RTTY) |
| RDA Contest | RDAC | 2784 distretti RDA con i loro confini (OpenStreetMap); città e regioni senza confini interni come forma unica | una volta nel contest | distretti una volta nel contest + paesi DXCC per banda |
| SAC CW / SSB | SAC | call-area scandinave (SM0-SM8, OH0-OH9, OJ0, LA0-9, OZ0-9, TF, OY, OX, JW, JX) | per banda | paesi DXCC non scandinavi, per banda |

Nel WAE il bonus per banda e i QTC non sono calcolati; le zone delle aree di nominativo sono indicative (conta la cifra del
nominativo, non il luogo). Nel SAC Svezia e Finlandia hanno le aree sulla mappa, gli altri paesi si colorano interi.

Vista da smartphone (v1.2): Impostazioni → Smartphone mostra un QR code; inquadrandolo la mappa si apre sul telefono o
tablet in sola lettura (niente impostazioni, QSY, import o cancellazioni). Per funzionare il telefono deve essere collegato
via Wi-Fi alla stessa rete del PC. Finché la vista è attiva chiunque sia sulla stessa rete può vedere la mappa: spegnila quando non serve.

Mappe mondiali (v1.2): nei CQ WW le zone CQ si prendono dallo scambio ricevuto (oppure dalla zona calcolata da N1MM+);
nell'IARU la zona ITU, mentre le stazioni HQ (ARI, DARC ...) non sono sulla mappa; nella mappa DXCC l'entità è quella
calcolata da N1MM+ (`countryprefix`). Per gli spot e per i QSO senza scambio entità e zona si ricavano dal prefisso
(file CTY). Nei CQ WW zone CQ e paesi DXCC/WAE sono due schede della stessa riga (le entità solo WAE IT9, IG9, GM/s, JW/b, TA1,
4U1V valgono come la loro entità DXCC). Le entità piccole sono cerchi.
Moltiplicatori rari: nella mappa DXCC sono le 25 entità più ricercate dall'Europa centrale (classifica GDXF 2025); negli altri
contest sono quelli dell'elenco del regolamento/sponsor oppure sono calcolati dalla call history (meno nominativi noti = più raro).

Call history automatica: il programma scarica il file più recente dall'archivio di N1MM+ quando apri il contest. A dicembre 2026
l'archivio non ha file per Ukrainian DX, Ukrainian DX DIGI, YU DX, Russian WW RTTY, EA PSK63, Portugal Day, CQ WW CW/SSB e per i
QSO Party USA: per questi carica un file tuo oppure generalo dal tuo log (Impostazioni → File di Supporto); senza call history i rari
vengono dall'elenco del profilo, dove c'è.

Le suddivisioni di Russian DX e Ukrainian DX seguono le liste dei rispettivi sponsor (rdxc.org e regolamento
URDXC): le mappe visualizzano i codici dei regolamenti e non esprimono posizioni sui confini.

"—" = per la stazione locale le suddivisioni non sono moltiplicatori: la mappa resta come promemoria,
con un avviso. I profili sono in [`web/profiles.json`](web/profiles.json): aggiungere un contest vuol dire
aggiungere un profilo (e una mappa, se il paese è nuovo).

## Funzionalità

Tutto quello della v1.0, più:

- **Interfaccia v1.1** – barra in alto con contest, stazione e categoria rilevati, impostazioni ⚙, stato UDP e orologio UTC; mappa in un riquadro con titolo, conteggio moltiplicatori e legenda; nuovo moltiplicatore a log = lampeggio rosso e avviso sulla mappa; suddivisioni rare con bordo tratteggiato; impostazioni a schede (Generale, N1MM+, Aiutante Moltiplicatori, Call History, Importa QSO, Info con i suggerimenti). Tema scuro blu notte o chiaro. In Impostazioni → Generale si può scegliere la skin **Classica** (la grafica della versione 1.1 originale, con tutte le funzioni nuove); la scelta resta salvata alla riapertura.
- **Contest Auto** – il riquadro *Contest* legge il contest aperto in N1MM+ e carica mappa, bande e modi giusti (contest, stazione e categoria rilevati sono anche nella barra in alto). Si può anche scegliere a mano.
- **Stazione Auto** – con il contest Auto, dal tuo nominativo (`mycall`) capisce se sei stazione DX o locale; se scegli il contest a mano scegli anche *Stazione DX* o *Stazione locale*.
- **Regola del regolamento** – il suggeritore propone solo le bande (o bande + modi) in cui la suddivisione conta ancora per quel contest e per il tuo ruolo.
- **Advisor Window** (prima Aiutante Moltiplicatori) – tre interruttori nel titolo del riquadro: *Prop Msg* (messaggi di propagazione: banda aperta verso moltiplicatori che ti mancano), *Qsy Mults* (dopo ogni QSO un pop-up con le bande/modi in cui quel moltiplicatore ti manca ancora, per chiedere il QSY) e *Rare Mults* (avviso e lampeggio sulla mappa quando un moltiplicatore raro mancante è in spot); gialli quando sono accesi.
- **Regola cambio banda** – per le categorie che la prevedono (es. multi-single HA DX: 10 minuti dal primo QSO sulla nuova banda) gli spot su altre bande mostrano 🔒 e i minuti che mancano.
- **Rare predefinite** – per ogni contest un elenco di moltiplicatori rari ricavato dai Call History N1MM+ 2026 (meno nominativi noti = più rara), usato dal suggeritore fin dal primo avvio.
- **Rarità** – per ogni suddivisione un punteggio 0–100 calcolato da quanti nominativi noti ha nella call history (pochi nominativi = rara). *Rare: Auto* usa questa statistica; *Rare: Elenco* usa la tua lista (per l'Italia resta quella della v1.0).
- **Call history automatico** – quando in N1MM+ apri un contest (escluso ARI 40/80, che ha il suo incluso), il programma cerca il file più recente nell'[archivio Call History di N1MM+](https://n1mmwp.hamdocs.com/mmfiles/categories/callhistory/), lo scarica e lo importa; ricontrolla ogni 7 giorni. Così gli spot dei moltiplicatori vengono riconosciuti ed evidenziati sulla mappa e il suggeritore funziona. Si può disattivare o forzare con *Scarica ora*; *Genera dal log* aggiunge i nominativi dei tuoi log N1MM+ passati; *Update call history* carica un tuo file.
- **Extra** – moltiplicatori senza contorno sulla mappa (F6REF «00» e DOM/TOM nella Coupe du REF, SMR nel contest spagnolo,
  Labrador «LB» in ARRL DX e CQ 160, isole JD1 in JIDX, comuni di Azzorre e Madeira nel Portugal Day).
- **Classifica online** – riquadro con i primi 10 (posizione, nominativo, punti, QSO, moltiplicatori) dalla classifica in tempo reale di [contestonlinescore.com](https://contestonlinescore.com/), per il contest aperto in N1MM+ e la tua categoria (Auto o scelti a mano); il tuo nominativo è evidenziato, anche se oltre il 10° posto. Il tasto ▴ riduce il riquadro alla sola barra del titolo (▾ lo riapre). Aggiornamento ogni ~2 minuti; il sito non ha un'API ufficiale, la pagina pubblica viene letta come da un browser.
- **Mappe incluse** nell'eseguibile, con i paesi confinanti in grigio.
- **Lingua** – Impostazioni → Generale: italiano, inglese, spagnolo, portoghese, francese, tedesco, giapponese, russo, greco, arabo (da destra a sinistra, di Mohammad 8Z1IW).
- **Tasto destro** – menu per scegliere quali riquadri vedere (anche nessuno: resta solo la mappa); ⤺ li rimostra tutti.
- **Generale** – colori per daltonici, suono del nuovo moltiplicatore, disposizioni pronte (Compatta, Classifica grande, Solo mappa).
- **Il tuo punteggio** – dal broadcast *Score* di N1MM+: nella Classifica online compari in rosso con la posizione calcolata anche se non sei sul sito.
- **Riquadri liberi ma allineati** – nel pannello (vista Laterale e Sotto) si spostano e si allargano/allungano a piacere su una griglia a colonne: posizione libera (anche lasciando spazi vuoti) ma sempre agganciata e allineata alla griglia; ogni vista ricorda la sua disposizione; il tasto ⤺ ripristina il layout originale (ordine, dimensioni, ingrandimenti, larghezza pannello).
- **Disposizione ricordata** – alla chiusura salva dimensioni e posizione della finestra (anche massimizzata), dei riquadri e del pannello; al riavvio riapre tutto com'era.

UDC e SEC: per i contest già presenti in N1MM+ non servono file aggiuntivi. Restano inclusi solo quelli
del Contest ARI 40/80 (come nella v1.0).

## Requisiti

- Windows 10 / 11 con Microsoft Edge (già presente) oppure Google Chrome.
- N1MM Logger+ con il contest da seguire.

## Installazione

1. Scarica `HamContestMap_vX.Y.Z.zip` dalla pagina **Releases** del repository.
2. Estrai la cartella dove vuoi e avvia `HamContestMap.exe`.
3. Se nella stessa cartella c'è la v1.0 (`Contest4080Map_*`), al primo avvio vengono ripresi QSO, impostazioni e call history.

### Avviso di Windows (SmartScreen)

L'exe non è firmato con un certificato di code signing a pagamento, quindi la prima volta Windows può mostrare
*"Windows ha protetto il PC"*. Clicca **Ulteriori informazioni** → **Esegui comunque**: succede solo la prima volta.
Per essere sicuro che il file sia quello originale controlla l'impronta (qui sotto): l'exe delle Release
viene compilato da GitHub da questi sorgenti. Quando il firewall di Windows lo chiede, consenti almeno le
**reti private** (serve solo se N1MM+ è su un altro PC).

### Verificare che l'exe sia originale

L'eseguibile delle Release viene **compilato da GitHub Actions** da questi sorgenti
(`.github/workflows/release.yml`). Confronta l'impronta con `SHA256SUMS.txt`
(`Get-FileHash .\HamContestMap.exe -Algorithm SHA256`) o verifica l'attestazione con
`gh attestation verify HamContestMap.exe --repo iu3bty/HamContestMap`.

## Classifica online

![Riquadro Classifica online](docs/screenshot-scores.png)

Il riquadro *Classifica online* mostra i primi 10 della classifica in tempo reale di
[contestonlinescore.com](https://contestonlinescore.com/) per il contest aperto in N1MM+ e la tua categoria
(tutti e due *Auto*, oppure scelti dalle due tendine): posizione, nominativo, punti, QSO e moltiplicatori,
aggiornati circa ogni 2 minuti.

- Il tuo nominativo è evidenziato in giallo; se sei oltre il 10° posto compare dopo "⋯" con la tua posizione.
- **Non sei sul sito?** Se il tuo logger non invia il punteggio (o non è ancora arrivato) la tua riga compare in
  **rosso** con punti, QSO e moltiplicatori presi da N1MM+ e la posizione calcolata sui punteggi online.
  Serve l'invio **Score** di N1MM+ (lo attiva la configurazione guidata).
- ▴ nel titolo riduce il riquadro (ridotto non scarica nulla); i bordi invisibili tra le colonne si trascinano
  per allargarle o stringerle.
- Il sito non ha un'API ufficiale: la pagina pubblica viene letta come da un browser, citando la fonte.

## Suggerimenti per il mouse

![Menu del tasto destro](docs/screenshot-menu.png)

- **Tasto destro** in un punto qualsiasi: scegli quali riquadri vedere. Togliendoli tutti resta solo la mappa.
- **Spostare un riquadro**: trascinalo dal titolo (⠿) nel pannello o sulla mappa; doppio clic sul titolo lo rimette nel pannello.
- **Ridimensionare**: trascina l'angolino in basso a destra (doppio clic = misura automatica). − / + cambiano la grandezza del testo.
- **Colonne delle tabelle** (Classifica online, Ultimi QSO): trascina il bordo invisibile tra due colonne (doppio clic = automatiche).
- **Mappa**: rotella del mouse per lo zoom, trascina per spostarti, doppio clic o ⟲ per la mappa intera. Clic su una suddivisione che lampeggia = QSY.
- **⤺** in alto: torna alla disposizione iniziale, compresi i riquadri nascosti.
- Impostazioni → Generale: colori per daltonici, suono del nuovo moltiplicatore, disposizioni pronte. Impostazioni → Info → Suggerimenti.

| Colori per daltonici | Tema chiaro, pannello sotto la mappa |
|---|---|
| ![Colori per daltonici](docs/screenshot-colorblind.png) | ![Tema chiaro](docs/screenshot-light.png) |

## Configurazione di N1MM+ (una volta sola)

`Config → Configure Ports, Mode Control, Winkey, etc → scheda Broadcast Data`

- attiva **Radio**, **Spots**, **Contacts** e **Score** (e, se c'è, **AppInfo**);
- indirizzo: `127.0.0.1:12060` (se c'è già un altro indirizzo, aggiungi questo separato da uno spazio);
- OK.

Poi nel menu **Config** di N1MM+ spunta **Enable Call History Lookup**: N1MM+ compila da solo la suddivisione dei nominativi noti e lo scambio arriva corretto alla mappa.

Il QSY con un clic usa la porta UDP dei comandi di N1MM+ (predefinita `13064`).
Per il Contest ARI 40/80: ⚙ → *Configurazione N1MM+ per il Contest ARI 40/80* → **⤓ Installa in N1MM+**.

### Configurazione guidata e diagnosi

Al primo avvio parte una procedura in 3 passi: **lingua**, **controllo di N1MM+** (legge `N1MM Logger.ini`: invii Contacts/Radio/Spots/Score accesi e diretti a questo programma, *Enable Call History Lookup*, porta occupata con proposta della successiva; pulsante **Configura N1MM+ per me** che scrive le impostazioni giuste con copia di sicurezza; se N1MM+ è aperto resta in attesa e configura appena viene chiuso) e **test UDP** ("Ricevuto!" appena arriva un dato; dopo 30 s i 3 motivi più probabili: Broadcast Data, firewall di Windows, porta occupata). Si riapre da ⚙ → N1MM+ → **Configurazione guidata**.

⚙ → N1MM+ mostra i problemi trovati con il rimedio, la **porta UDP** modificabile (predefinita 12060; una porta nuova viene memorizzata solo quando da N1MM+ arrivano dati su quella porta, altrimenti al riavvio resta quella di prima) e **Copia diagnostica** (versione, porta, ultimi dati ricevuti, impostazioni di N1MM+, ultime righe del registro) da incollare in una mail o in una issue su GitHub.

All'avvio il programma avvisa se è stato aperto dall'interno dello zip (cartella temporanea: i dati andrebbero persi); se la cartella dell'exe non è scrivibile salva i dati in `%LOCALAPPDATA%\HamContestMap`; se la porta 8073 è di un altro programma usa la successiva libera. Testo pronto per la pagina della Release: `docs/RELEASE_TEXT.md`.

Sicurezza e robustezza: il programma accetta comandi solo dalla propria pagina (un sito aperto nel browser non può chiuderlo, azzerare la mappa o cambiarne le impostazioni); impostazioni, call history e QSO si salvano con file temporaneo + sostituzione, così uno spegnimento improvviso non lascia file a metà; la coda UDP è ampia per reggere N1MM+ che rimanda tutto il log a raffica; "Applica" sulla stessa porta UDP non interrompe l'ascolto e una porta nuova occupata lascia attiva quella vecchia.

### Nuova versione

Il programma controlla `releases/latest` del repository GitHub (variabile `githubRepo` in `assist.go`) al massimo ogni 12 ore: se c'è una versione più nuova compare un avviso sulla mappa. Non scarica né installa nulla.

### Traduzioni

Incluse: italiano, inglese e, come **prima traduzione automatica da rivedere**, spagnolo, portoghese, francese, tedesco, giapponese, russo e greco, più l'**arabo** di Mohammad 8Z1IW, scritto da destra a sinistra (`web/lang/*.json`, incorporate nell'exe). Correzioni o lingue nuove: file JSON nella cartella `lang` accanto all'exe, partendo da `lang/template.json` (rigenerabile con `node tools/make_lang_template.js`); un file esterno con lo stesso codice sostituisce quello incluso. Le chiavi sono i testi italiani, i valori la traduzione; i testi mancanti compaiono in inglese. Correzioni da radioamatori di madrelingua sono benvenute (issue o pull request).

## Opzioni da riga di comando

| Opzione | Predefinito | Descrizione |
|---|---|---|
| `-udp` | `12060` | porta UDP su cui arrivano i broadcast di N1MM+ (di solito si cambia da ⚙ → N1MM+ → Porta UDP) |
| `-http` | `8073` | porta della pagina locale (solo 127.0.0.1) |
| `-n1mmport` | `13064` | porta UDP dei comandi di N1MM+ (QSY) |
| `-nobrowser` | – | non apre la finestra (utile per prove) |

## File creati accanto all'exe

| File | Contenuto |
|---|---|
| `HamContestMap_qso.json` | QSO ricevuti (con il contest a cui appartengono) |
| `HamContestMap_settings.json` | impostazioni |
| `HamContestMap_callhistory_<paese>.txt` | call history in uso per paese (`it`, `pl`, `ro`, `hu`, `nl`, `ch`, `es`, `fr`, `ru`, `ua`) |
| `HamContestMap_chauto.json` | stato del call history automatico (file scaricato per contest) |
| `HamContestMap.log` | registro eventi (max 2 MB) |
| `HamContestMap_udpport.txt` | porta UDP scelta nelle impostazioni e confermata da N1MM+ (assente = 12060) |
| `lang/*.json` | traduzioni aggiuntive (facoltative) |

## Compilare dai sorgenti

Serve [Go](https://go.dev/dl/) 1.27.5 o successivo (lo chiede go.mod; un Go più vecchio lo scarica da solo); nessuna dipendenza esterna.

```bash
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -H windowsgui -buildid=" -o HamContestMap.exe .
```

Le mappe dei paesi (`web/maps/*.json`) si rigenerano con `tools/build_maps.py` da Natural Earth
(serve solo a chi sviluppa; le istruzioni sono in testa al file).

### Struttura

```
main.go            server locale, ricezione UDP, archivio QSO, import ADIF
profiles.go        profili dei contest: paese, codici, regole di conteggio
live.go            contest in uso, ruolo DX/locale, banda radio, cambi di banda
spots.go           spot, call history per paese, generazione dal log, rarità, QSY
chauto.go          call history automatico dall'archivio di N1MM+
n1mmdb.go          ricerca e lettura del database di N1MM+ (Riprendi log)
dxn.go             ricerca e lettura del log .dxn di DXLog.net (Riprendi log)
n1mmsetup.go       installazione dei file del Contest ARI 40/80 in N1MM+
category.go        categoria del contest (Filtri Auto, regola cambio banda)
sqlite.go          lettore SQLite in sola lettura (Go puro, supporto WAL)
cabrillo.go        import Cabrillo
udpstatus.go       stato del Bridge UDP
cos.go             classifica online da contestonlinescore.com
launch_*.go        apertura della finestra (Edge/Chrome in modalità app)
web/index.html     interfaccia
web/profiles.json  profili dei contest
web/maps/          mappe incluse (it, pl, ro, hu, nl, ch, es, fr, ru, ua)
tools/build_maps.py  generatore delle mappe (sviluppo)
```

## Prossimi contest

Valutati per le prossime versioni: WW Digi DX (campi locatore). Non previsti: CQ WPX e All Asian (prefissi, non
geografici), ARRL Digital (locatori a 4 caratteri, troppi per una mappa leggibile).

## Licenza

Firma digitale: il progetto ha chiesto la firma gratuita a SignPath Foundation – vedi
[docs/CODE_SIGNING_POLICY.md](docs/CODE_SIGNING_POLICY.md) (cosa viene firmato, ruoli e privacy).

Rilasciato con licenza **MIT** – vedi [LICENSE](LICENSE). Mappe: react-italy-map (MIT, ISTAT) e
Natural Earth (pubblico dominio), Statistics Canada ed Elections Canada (Open Government Licence – Canada, mappe dei QSO Party canadesi) e, per la mappa 9A DX, OpenStreetMap (ODbL) – vedi [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

N1MM Logger+ è un marchio dei rispettivi autori; questo progetto non è affiliato a N1MM+, all'ARI
né agli organizzatori dei contest.

73 de **IU3BTY**
