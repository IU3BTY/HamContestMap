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
