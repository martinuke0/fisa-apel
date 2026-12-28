# fisa-apel

Decide if a solar call is a visit, a WhatsApp reply, or a polite no.

## Pe scurt

După apel decizi una din trei: mergi la om, răspunzi pe WhatsApp, sau închizi politicos.

Completezi un JSON scurt: proprietar, factură lunară, umbră, are deja panouri, vrea baterie, când vrea montajul, tipul de acoperiș.

Primești banda (`mergi`, `whatsapp` sau `nu`), o frază pe care o poți spune clientului și pasul imediat.

Nu îți face proiectul și nu îți calculează prețul. Te oprește înainte de un drum inutil.

Nu mergi dacă nu e proprietarul sau dacă acoperișul e de eternit. Dacă are deja panouri, mergi doar când vrea baterie și trebuie verificat invertorul; altfel rămâne un mesaj.

Factura sub prag (și nu cere baterie), umbra mare și „doar mă uit” cu factură modestă rămân pe WhatsApp, cu textul de trimis.

Tu schimbi doar pragurile din `config/default.json`: factura minimă pentru drum, pragul de la care umbra mare merită poze și o decizie, și plafonul sub care curioșii nu primesc vizită.

Aceleași praguri pentru toată firma. Nu copiezi codul pentru fiecare oraș sau client.

## Cum îl arăți

```bash
PYTHONPATH=src python -m fisa_apel examples/sample.json
```

Tastezi `examples/sample.json`: proprietar, factură 450, umbră mică, țiglă.

Înapoi vine banda `mergi` și titlul «Merită vizita».

Îi spui să schimbe pragurile din `config/default.json`, nu codul.

## Problem

A one-person installer loses the morning on calls that cannot become a job: the caller is not the owner, the roof is eternit, the bill is too small to pay for the drive, or the house already has panels and only wants a chat.

The order of those rules should be the same in Iași, Craiova, or Cluj. What changes from firm to firm is the bill floor. That belongs in `config/default.json`, not in a forked copy of the script.

## What you get

One JSON object, in Romanian, with four fields:

| Field | Meaning |
| --- | --- |
| `band` | `mergi` (book the visit), `whatsapp` (reply, do not drive), or `nu` (polite no) |
| `title` | Short reason, for your own note |
| `line` | The sentence you can say to the caller |
| `next` | What you do immediately after you hang up |

Rules run in this order, and the first match wins:

1. Not the owner → `nu`.
2. Roof is `eternit` → `nu`. Do not walk on it.
3. Already has PV and wants a battery → `mergi`. Ask the inverter brand before you drive; a plain on-grid inverter means a replacement, not “we add a battery”.
4. Already has PV and does not want a battery → `whatsapp`.
5. Bill strictly under `min_monthly_bill`, and they do not want a battery → `whatsapp`.
6. Shade is `high` → `whatsapp`. The bill only changes the next step (see Configure).
7. `when` is `looking` and the bill is strictly under `looking_max_bill` → `whatsapp`.
8. Otherwise → `mergi`. Twenty minutes, the bill, a photo of the board, a photo of the south roof.

## Run

From a fresh clone, no install:

```bash
PYTHONPATH=src python -m fisa_apel examples/sample.json
PYTHONPATH=src python -m unittest discover -s tests
```

Omit the path, or pass `-`, to read JSON from stdin:

```bash
PYTHONPATH=src python -m fisa_apel < examples/sample.json
```

Python 3.11+. Stdlib only. No account, no server.

## Configure

Firm thresholds live in `config/default.json`. Amounts are lei per month, same currency as `monthly_bill`.

`--config path` is tried first. If that path is not a file, the tool falls through to `./config/default.json`, then to the `config/default.json` next to the repo. If none of those exist, it stops with `Lipsește config/default.json`.

| Key | Default | What changing it does |
| --- | --- | --- |
| `min_monthly_bill` | `180` | If `monthly_bill` is strictly below this and `wants_battery` is false, the band is `whatsapp` (“factură prea mică”) instead of a visit. Raise it and more small bills stay on the phone. Lower it and smaller bills are worth the drive. Skipped when they already have PV (earlier rules) or when they want a battery. |
| `shade_visit_bill` | `400` | Used only when `shade` is `high`. The band stays `whatsapp` either way. At or above this bill, `next` asks for three midday photos (south, east, west) and then a go or no-go. Below it, `next` says do not drive yet: ask for the photos and a bill. It never by itself books the visit. |
| `looking_max_bill` | `350` | If `when` is `looking` and `monthly_bill` is strictly below this, the band is `whatsapp` (curious, not buying). At or above this, a caller who is only looking can still fall through to `mergi`, if no earlier rule caught them. Raise it to keep more browsers off the calendar. |

## Example

Input (`examples/sample.json`):

```json
{
  "owner": true,
  "monthly_bill": 450,
  "shade": "low",
  "has_pv": false,
  "wants_battery": false,
  "when": "now",
  "roof": "tile"
}
```

Output (`examples/sample.out.json`):

```json
{
  "band": "mergi",
  "title": "Merită vizita",
  "line": "Proprietar, factură care justifică sistemul, umbră care nu omoară producția.",
  "next": "Programează 20 de minute. Ia factura, o poză la tablou și una la acoperișul sud."
}
```

Owner, tile roof, no existing PV, bill above the floor, low shade, wants it now: book the visit.

## Deploy

Run these from the clone. The working directory must contain `config/default.json` (the image already does; after `pip install` it does if you stay in the repo).

### venv

```bash
python -m venv .venv
source .venv/bin/activate
pip install .
fisa-apel examples/sample.json
```

### Docker

```bash
docker build -t fisa-apel .
docker run --rm -v "$PWD/examples/sample.json:/input.json:ro" fisa-apel /input.json
```

The image runs as a non-root user. Workdir is `/app`, so the baked-in `config/default.json` is the one that applies. Mount another file and pass `--config /config.json` only after you also mount that file; a missing `--config` path is skipped and the image default is used.

Deploying this for a paying client needs a commercial license; evaluation and private customization are free. See LICENSE.

## Exit codes

| Code | When |
| --- | --- |
| `0` | Success. stdout is the result JSON. |
| `2` | Bad JSON, missing file, or missing required fields. stdout is empty. Errors go to stderr as `{"error": "..."}`. No traceback. |

Required fields: `owner`, `monthly_bill`, `shade`, `has_pv`, `wants_battery`, `when`, `roof`. `false` and `0` count as present. A missing key or `null` does not.

## What this is not

Not a stamped electrical design, not a roof survey, and not the AFM guide. Not a price and not a yield guarantee. Screening before anyone drives — not a substitute for ANRE, the utility, or the AHJ.

## Suită

https://github.com/martinuke0/fisa-apel
https://github.com/martinuke0/fisa-oferta
https://github.com/martinuke0/fisa-baterie
https://github.com/martinuke0/fisa-dosar
https://github.com/martinuke0/fisa-compat
https://github.com/martinuke0/fisa-teren
https://github.com/martinuke0/fisa-an
https://github.com/martinuke0/fisa-mesaj
https://github.com/martinuke0/fisa-service
https://github.com/martinuke0/fisa-lucrari
