# Componenti di terze parti

## Confini delle province italiane (`web/maps/it.json`)

I contorni delle province e delle aree confinanti sono stati ricavati dal pacchetto
**react-italy-map** 1.2.2 di Angelo Cipullo — https://github.com/angelocipullo/react-italy-map
(confini ISTAT 2025), distribuito con la seguente licenza:

```
MIT License

Copyright (c) 2026 Angelo Cipullo

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Fonte dei confini amministrativi: **ISTAT** – Istituto Nazionale di Statistica.

Modifiche rispetto all'originale: coordinate scalate, etichette con le sigle
automobilistiche, il codice `CI` mostrato come `SU`.

## File UDC per N1MM+ (`N1MM+ configurazione ARI 40-80/ARI-80-40.udc`)

User Defined Contest "ARI 80/40 Contest" per N1MM Logger+, autore **Les, G4OGB**
(rev. 1.0.0, 2026-12-07), incluso così com'è per comodità degli utenti di N1MM+.
Tutti i diritti restano al suo autore.

## N1MM Logger+

N1MM Logger+ è un programma di terze parti (https://n1mmwp.hamdocs.com/).
Contest 40-80 Map non contiene codice di N1MM+: usa solo i suoi messaggi UDP
pubblici e legge in sola lettura il suo database dei log.

## Confini degli altri paesi (`web/maps/pl.json`, `ro`, `hu`, `nl`, `ch`, `es`, `fr`, `ru`, `ua`)

Voivodati (PL), judete (RO), megye (HU), province (NL, ES), cantoni (CH), dipartimenti (FR)
e contorni dei paesi confinanti sono ricavati da **Natural Earth** 1:10m
(Admin 1 – States, Provinces e Admin 0 – Countries) — https://www.naturalearthdata.com/

> All versions of Natural Earth raster + vector map data found on this website are in the public domain.

Le geometrie sono state semplificate e convertite con `tools/build_maps.py`; i codici sono quelli
usati dai regolamenti dei contest (SP DX, YO DX HF, HA DX, PACC, Helvetia, S.M. El Rey de España,
Coupe du REF, Russian DX, Ukrainian DX, ARRL DX, CQ 160, JIDX, LZ DX, Portugal Day, RAC). Per Russian DX e Ukrainian DX le suddivisioni seguono le liste
degli sponsor dei contest. I confini sono indicativi e servono solo a visualizzare i moltiplicatori.


## Eurostat GISCO – NUTS (Nuts2json)

Le mappe del WAG (distretti DARC ricostruiti dai Kreise) e dell'OK/OM DX (kraje) usano i confini NUTS 2021 di
Eurostat/GISCO, nella versione GeoJSON del progetto Nuts2json (https://github.com/eurostat/Nuts2json).
© EuroGeographics per i confini amministrativi. Fonte: Eurostat – GISCO.

## Contee USA (QSO Party)

Contorni: Natural Earth 10m admin_2 counties (pubblico dominio). Elenchi delle abbreviazioni di contea e regole di
conteggio dei moltiplicatori: dai regolamenti degli sponsor dei singoli QSO Party, come raccolti nei file del progetto
QSOPartyLogger (https://github.com/thombowles/QSOPartyLogger); estratti in `tools/qp_parties.json`.

## Caratteri dell'interfaccia (`web/fonts/`)

Inclusi nel programma, tutti con licenza **SIL Open Font License 1.1**; il testo completo della
licenza è nei file `web/fonts/OFL-*.txt`.

- **Audiowide** (`Audiowide-Regular.ttf`, file originale non modificato) — Copyright (c) 2012,
  Brian J. Bonislawsky DBA Astigmatic (AOETI), Reserved Font Name "Audiowide"
- **Share Tech Mono** (`ShareTechMono-Regular.ttf`, file originale non modificato) — Copyright (c) 2012,
  Carrois Type Design, Ralph du Carrois, Reserved Font Name 'Share'
- **Inter** (`Inter.woff2`) — Copyright 2020 The Inter Project Authors (https://github.com/rsms/inter).
  Modificato: istanza con dimensione ottica fissa e pesi 400-800, sottoinsieme dei glifi latini,
  greci e cirillici, formato WOFF2 (Inter non ha nomi riservati).

Fonte dei file: repository Google Fonts, https://github.com/google/fonts (cartelle `ofl/audiowide`,
`ofl/sharetechmono`, `ofl/inter`).

## Zone targa croate per il 9A DX Contest (`web/maps/hr.json`, dalla v1.1.1)

Le 34 zone sono state ricostruite unendo i confini dei comuni croati secondo l'elenco ufficiale delle aree di
registrazione dei veicoli (Pravilnik o registraciji i označavanju vozila, *Narodne novine* 130/2017, Prilog 1).
Gunja e Vrbanja, non presenti nell'elenco, sono assegnati a ŽU; i comuni mancanti nei dati sono assegnati alla zona
vicina della stessa contea; Zrinski Topolovac (BJ), con confini vecchi nei dati OSM, è corretto a mano. I confini sono indicativi.

Dati dei confini: **© OpenStreetMap contributors**, disponibili con licenza
**Open Database License (ODbL) 1.0** — https://www.openstreetmap.org/copyright —
scaricati tramite **geoBoundaries** (Runfola et al., https://www.geoboundaries.org, dataset HRV ADM0/ADM1/ADM2 e
paesi confinanti). Il file `web/maps/hr.json` è un database derivato ed è distribuito con la stessa licenza ODbL 1.0;
lo strumento che lo genera è `tools/build_hr.py`.

## Mappe della v1.2 (`web/maps/nax.json`, `sec.json`, `cqz.json`, `ituz.json`, `dxcc.json`, `qp_wvqp.json`)

- Confini di stati, province, contee e paesi: **Natural Earth** (admin 0, 1, 2; scala 1:10m e 1:50m),
  pubblico dominio — https://www.naturalearthdata.com. Strumenti: `tools/build_v12.py`, `tools/build_dxcc.py`,
  `tools/build_qp_extra.py`.
- Sezioni ARRL/RAC (`sec.json`): contee assegnate alle sezioni secondo le pagine ARRL «Section Boundaries»
  (https://www.arrl.org/section-boundaries); MDC = Maryland + DC, TER = Yukon + Territori del Nord-Ovest + Nunavut.
- Zone CQ e ITU (`cqz.json`, `ituz.json`): dai file GeoJSON di **HB9HIL** (https://github.com/HB9HIL/hamradio-zones-geojson,
  licenza **MIT**, Copyright (c) 2024 HB9HIL, testo completo qui sotto), semplificati e proiettati; contorni dei continenti da Natural Earth.
- Entità DXCC e tabella dei prefissi (`dxcc.json`, `web/cty.json`): dati dei **country files CTY di AD1C**
  (https://www.country-files.com, uso libero per i programmi radioamatoriali), versione inclusa in pyhamtools
  (https://github.com/dh1tw/pyhamtools, file `test/fixtures/cty.plist`). Il file non è l'ultima versione: i nominativi
  speciali più recenti possono non essere riconosciuti (in quel caso vale l'entità mandata da N1MM+).
  Dalla v1.2.3 il pulsante *Aggiorna file CTY* (Impostazioni → File di Supporto) scarica il file più recente da country-files.com
  o usa quello di N1MM+, e lo salva come `HamContestMap_cty.dat` accanto al programma: il file non viene ridistribuito.
- Indici solari del riquadro Propagazione (v1.2.3): SFI, Kp e indice A letti dai prodotti pubblici del
  **NOAA Space Weather Prediction Center** (https://services.swpc.noaa.gov, dati del governo degli Stati Uniti, di
  pubblico dominio), solo se il riquadro è acceso e l'opzione è attiva; i valori non vengono salvati né ridistribuiti.
- Contee del West Virginia QSO Party: sigle ufficiali dello sponsor (https://www.qsl.net/wvqp/).
- Le mappe mondiali visualizzano zone e codici dei regolamenti dei contest e non esprimono posizioni sui confini.

### Licenza MIT delle zone CQ/ITU (HB9HIL)

```
MIT License

Copyright (c) 2024 HB9HIL

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Generatore di QR code (`web/qrcode.js`, dalla v1.2)

**QR Code Generator for JavaScript** 1.4.4 di Kazuhiko Arase (https://github.com/kazuhikoarase/qrcode-generator),
file originale non modificato, licenza **MIT**. «QR Code» è un marchio registrato di DENSO WAVE INCORPORATED.

```
Copyright (c) 2009 Kazuhiko Arase

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## GeoNames (web/maps/itsez.json)

Positions of the towns of the ARI sections come from GeoNames (https://www.geonames.org), via the
geonamescache package, licensed under the Creative Commons Attribution 4.0 License
(https://creativecommons.org/licenses/by/4.0/). Dots were moved a few pixels where they overlapped.

## RDA district list (web/profiles.json, profile "rda")

The list of RDA district codes and names comes from the official RDA list published at
https://rdaward.org (rda_eng.txt). Deleted districts are left out.
The built-in RDA call history (web/default_callhistory_rda.txt) comes from the RDA off-line database
"Callsign to RDA number" (https://rdaward.org/rda.rar); the rare districts come from the "Most wanted RDA"
page of https://rdaward.ru (RDA Award Program, R1CF, R3DFE).

## OpenStreetMap (web/maps/rda.json)

District borders of the RDA map are derived from OpenStreetMap data, © OpenStreetMap contributors,
available under the Open Database License (ODbL) 1.0 (https://opendatacommons.org/licenses/odbl/),
see https://www.openstreetmap.org/copyright. Extract used: https://github.com/timurkanaz/Russia_geojson_OSM
(admin_level 6). The borders were simplified and matched to the RDA codes automatically (tools/build_rda.py).

## Canadian QSO Party maps (web/maps/qp_acqp, qp_onqp, qp_qcqp, qp_bcqp, qp_cpqp.json) — v1.2.5

- Atlantic Canada, Ontario and Quebec maps: Statistics Canada 2021 census divisions and economic regions
  (the economic regions of Quebec are its 17 administrative regions). Contains information licensed under
  the Open Government Licence – Canada (https://open.canada.ca/en/open-government-licence-canada).
  Simplified geometry from the canadamaps package by Mauricio Vargas Sepulveda
  (https://github.com/pachadotdev/canadamaps), licensed under the Apache License 2.0
  (https://www.apache.org/licenses/LICENSE-2.0). The shapes were simplified again and re-projected.
- British Columbia and Canadian Prairies maps: Federal Electoral Districts, 2023 Representation Order,
  Elections Canada. Contains information licensed under the Open Government Licence – Canada.
  File obtained from Open North, https://github.com/opennorth/represent-canada-data.
- The contest codes come from the official rules and multiplier lists of each QSO Party
  (acqp.ca, orcadxcc.org, cpqp.ve6hams.ca, va3cco.com/oqp, quebecqsoparty.org).

## Hawaii QSO Party, NRAU-Baltic, UN DX and URC DX RTTY maps (web/maps/qp_hiqp, nrau, undx, urc.json) — v1.2.5

- Hawaii QSO Party: US Census Bureau ZIP Code Tabulation Areas 2010 (public domain), via
  https://github.com/OpenDataDE/State-zip-code-GeoJSON, grouped into the 14 districts of the
  Hawaii QSO Party Mult Map (hawaiiqsoparty.org). Areas without a ZIP code are given to the nearest district.
- NRAU-Baltic: Natural Earth 10m (public domain); Estonian counties and Tallinn from the Estonian Land Board
  (Maa-amet) EHAK data, via https://github.com/buildig/EHAK (source: Estonian Land Board); Lithuanian counties and
  city municipalities © OpenStreetMap contributors, ODbL 1.0, via https://github.com/seporaitis/lt-geojson.
  Latvian districts rebuilt from the Natural Earth municipalities. Codes from the NRAU-Baltic rules (nraubaltic.eu).
- UN DX: districts of Kazakhstan from the geokz package by A. Rodionov (https://github.com/arodionoff/geokz),
  licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), based on HDX COD-AB Kazakhstan 2024.
  Simplified; a few new districts merged with the district they came from. Codes from the KDA list (undxc.kz).
- URC DX RTTY: territory codes and positions from the URC Territories List (unicomradioclub.com). Borders are
  approximate: each Natural Earth 10m country is split among its territories with Voronoi cells around their points.
