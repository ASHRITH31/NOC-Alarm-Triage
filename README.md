# NOC Alarm Triage

[Open the hosted demo](https://noc-alarm-triage.streamlit.app/). Select
**World cable landings** and click **Run mixed-storm demo**.

A fiber cut or amplifier failure can trigger hundreds of loss-of-signal,
framing, optical quality, and client outage alarms. When the alarms arrive
from multiple vendor systems, an operator has to piece together the fault
and its service impact across those systems.

NOC Alarm Triage correlates those alarms on a shared optical topology. Its
Streamlit dashboard shows the suspected root cause, confidence, downstream
symptoms, affected services, and a suggested next action for each incident.

**All simulated topology, equipment locations, services, and alarms are synthetic.**
The demo models a fictional Chennai-to-Singapore transport path.

## Architecture

```text
topology.py (spans, equipment, channels, services)
    |                         |
    v                         v
generator.py ----------> correlator.py ----------> app.py
(seed + scenario)        (rules + time window)     (Streamlit)
    |                                               ^
    +---------------- raw alarm table --------------+
```

## Run locally

Use Python 3.11. In PowerShell, run these commands from the repository root.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\streamlit.exe run app.py
```

Open [localhost:8501](http://localhost:8501). On macOS or Linux, use
`python3.11 -m venv .venv`, then run `.venv/bin/python -m pip install -r requirements.txt`
and `.venv/bin/streamlit run app.py`. In an activated environment, the launch
command is `streamlit run app.py`.

Run tests with `python -m pytest` in the activated environment.
[GitHub Actions](https://github.com/ASHRITH31/NOC-Alarm-Triage/actions) runs pytest on push.

## How correlation works

1. Generate timestamped alarms for the selected scenario and seed.
2. Sort the alarms and keep the first report of a repeated signature within
   the correlation window. Repeated link flaps are suppressed per element.
3. Consider upstream elements first. At the same position, prefer hard
   faults, then earlier alarms. Group compatible alarms at that element or
   downstream within the configured window, which defaults to 30 seconds.
4. Estimate confidence using the share of nearby alarms explained, the timing
   of the symptoms relative to the root, and the diagnostic value assigned to
   the root alarm type. Look up affected services and the suggested action.
5. Calculate noise reduction as `100 × (1 − incident count / raw alarm count)`.

## Incident map

Use **Incident to show on map** to locate the suspected root and its
downstream impact. The route and equipment locations are illustrative.
The only geographic reference data is the bundled public-domain
[Natural Earth 1:110m land layer](https://www.naturalearthdata.com/about/terms-of-use/),
sourced from [Natural Earth Vector v5.1.2](https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson).
The map works without a live tile service.

## World cable landings

Select **World cable landings** in the sidebar. Search or filter by country
or cable, and click a marker to inspect its cable list. Select an origin and
a destination to see which cable systems the snapshot lists at both places.
Then choose a scenario and click **Run synthetic triage** to apply the same
correlation engine to an illustrative topology named for those endpoints.

The catalog contains 1,413 mapped points across 180 countries and territories
in a **late-2022 snapshot**. It includes planned systems from that snapshot.
A shared cable listing does not establish active connectivity or a service
route. Simulations work for distinct endpoints with or without a shared cable.

### Data source and license

The offline landing catalog is adapted from TeleGeography's historical
Submarine Cable Map as archived by
[Open Undersea Cable Map](https://github.com/stevesong/open_undersea_cable_map/tree/e7903491e73bcac0d0b013b945897d10928483c4).
The adaptation retains named locations with coordinates and cable
associations, rounds coordinates, and omits unresolved locations.
The file [cable_landings.json](data/cable_landings.json) is distributed under
[CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
The separate world basemap uses the public-domain Natural Earth layer noted above.

## Assumptions and limitations

- The topology is a directional linear transport path with three shared
  DWDM channels and four services. The rules assume downstream propagation.
- The rules use a static, synthetic topology and a small alarm vocabulary.
  Confidence is a rule score. Incident duration uses the retained alarms.
- The demo runs locally without a database, live network APIs, or machine learning.

## Future work

- Ingest SNMP traps, syslog, and NETCONF notifications.
- Normalize per-vendor alarm identifiers and severities.
- Evaluate learned correlation against labelled incidents.
- Integrate ticketing and operator feedback.

## 60-second demo

| Time | Action |
| --- | --- |
| 0–15 s | Open **World cable landings** and click **Run mixed-storm demo**. The preset loads **Chennai → Tuas** at seed **49** and a **30 s** window. |
| 15–30 s | Show the shared cable listings, then scroll to **188 raw alarms → 2 incidents**. |
| 30–45 s | Compare the **Amp2–Amp3 · LOS** and **Client1 · LOF** incident cards. Point out the different affected services and next actions. |
| 45–60 s | Expand a symptom timeline and turn on **Show raw alarms** to compare the original alarm stream with the incident view. |

See the [Understand stage](docs/lifecycle/01-understand.md) and
[project evidence log](docs/evidence/log.md) for build and verification details.
