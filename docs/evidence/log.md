# Stage evidence log

## Entry template

- Stage and date
- Request
- Model
- Reasoning effort
- Rationale
- Outcome
- Stage commit hash

## Stage 0 - Foundations (2026-12-02)

- Request: Establish repository conventions, dependencies, lifecycle
  documentation, pytest, and push-triggered CI.
- Model: GPT 6.2 Sol light (as reported by the project owner).
- Reasoning effort: Light (from the project owner's supplied label, GPT 6.2 Sol light).
- Rationale: Stage 0 is scaffolding and documentation (config files, templates,
  a CI workflow), so a lower effort setting is enough. Higher effort is
  reserved for the correlation engine and debugging in later stages.
- Outcome: Added project instructions, dependencies, lifecycle documentation,
  push-triggered CI, and a dependency import smoke test.
  All three smoke checks passed on Python 3.11.18.
- Stage commit hash: `bb4db944688ae12c1211625eff5daeabe3081fde`.

## Stage 1 - Topology (2026-12-02)

- Request: Model the synthetic Chennai-to-Singapore line, spans, DWDM
  channels, and client services. Add topology and service-impact lookups.
- Model: GPT 6.2 Sol light (confirmed by the project owner).
- Reasoning effort: Light (approved by the project owner).
- Rationale: Light was recommended because the route and service mappings
  were specified and focused tests could verify the lookup behavior.
- Outcome: Implemented the topology and verified downstream order, shared
  span impact, and client-port isolation. All nine tests passed on Python
  3.11.18. The topology commit was pushed to origin/main.
- Stage commit hash: `ccf6c592d39c0f2e9732b450ebf275e38d9edcb8`.

## Stage 2 - Synthetic alarm generator (2026-12-02)

- Request: Generate five seeded synthetic scenarios with a cross-vendor
  fiber-cut cascade, timestamp jitter, duplicates, and a mixed storm.
- Model: Pending project owner confirmation.
- Reasoning effort: Light (chosen retrospectively with owner authorization).
- Rationale: The five scenario definitions were specified, and seeded tests
  could check the generated counts, timing, and composition.
- Outcome: Implemented all five scenarios and all ten alarm types.
  Verified reproducibility, the fiber-cut count and timing, and the mixed
  storm's distinct card fault and 20 flap reports. All 27 tests passed
  on Python 3.11.18. The generator commit was pushed to origin/main.
- Stage commit hash: `c903f25be3dd2994768d7b8784fb69cf7c1e9e9d`.

## Stage 3 - Alarm correlator (2026-12-02)

- Request: Build deterministic, topology-aware incident correlation with
  deduplication, flap suppression, confidence, actions, and noise metrics.
- Model: Pending project owner confirmation.
- Reasoning effort: High (confirmed by the project owner).
- Rationale: Time windows, downstream topology, and fault compatibility
  interact in root selection and incident grouping.
- Outcome: Verified all five expected root and incident patterns across 50
  seeds per scenario and confirmed that reversing inputs gives identical
  results. At seed 49, the fiber cut went from 167 alarms to one incident
  (99.40% reduction) and the mixed storm went from 188 to two (98.94%).
  All 27 existing tests passed on Python 3.11.18.
- Stage commit hash: `32d24e77f130ec73e6d976da9edb2f7ab86c0688`.

## Stage 4 - Correlator tests (2026-12-02)

- Request: Verify scenario roots and incident counts, mixed-storm isolation,
  and more than 90% noise reduction for the fiber cut.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: All 18 new tests passed against the existing correlator. An
  intentionally injected in-memory regression merged the card fault into the
  line incident and triggered the isolation test failure. The normal code
  passed all 45 tests on Python 3.11.18. The test commit was pushed to origin/main.
- Stage commit hash: `f252f76de4bd90dda8c3fa856d1493e3bc68d804`.

## Stage 5 - Streamlit dashboard (2026-12-02)

- Request: Build the local dashboard with scenario controls, incident KPIs,
  vendor-labeled topology, explainable incident cards, timelines, and raw alarms.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Verified the local dashboard in the browser and with Streamlit
  AppTest. At seed 49 and a 30-second window, the fiber cut showed 167 alarms
  and one incident, and the mixed storm showed 188 alarms and two incidents.
  The browser displayed the separate Client1 fault and raw table. AppTest
  verified 188 raw rows. All 45 tests passed on Python 3.11.18.
- Stage commit hash: `be05db8ff8521ce51d754b589cf3dcaca62326df`.

## Stage 6 - README (2026-12-02)

- Request: Document the problem, architecture, local setup, correlation
  rules, assumptions, limitations, future work, and a 60-second demo.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Added the README with a clear synthetic-data statement and a
  demo based on the verified Stage 5 browser results. Confirmed the local
  Streamlit runtime and passed all 45 tests on Python 3.11.18.
- Stage commit hash: `70fd980e011c9b735c757acfcd9abded74ec0ecd`.

## Incident map extension (2026-12-02)

- Request: Add an interactive map to the local dashboard so operators can
  locate a selected synthetic incident and see its downstream impact.
- Model: GPT 6.2 Sol (confirmed by the project owner).
- Reasoning effort: High (confirmed by the project owner).
- Rationale: Same as Stage 3, where time windows, downstream topology, and
  fault compatibility interact in root selection and incident grouping.
- Outcome: Added the illustrative route, selectable incident highlights, and
  a bundled public-domain Natural Earth basemap. Browser and AppTest checks
  verified the Amp2 to Amp3 span and the separate Client1 fault at Singapore.
  The map uses a local basemap. All 45 tests passed on Python 3.11.18.
- Stage commit hash: `503a5d80b6dab4669aab83d2334f422a8129d07e`.

## World cable landings and two-location triage (2026-12-02)

- Request: Add an offline world landing catalog, compare two selected
  locations, and run synthetic triage using them as endpoints.
- Model: GPT 6.2 Sol (confirmed by the project owner).
- Reasoning effort: High (confirmed by the project owner).
- Rationale: Same as Stage 3, where time windows, downstream topology, and
  fault compatibility interact in root selection and incident grouping.
- Outcome: Bundled 1,413 locations across 180 countries and territories
  from a late-2022 archive. Browser verification showed shared cables
  for Chennai and Tuas, then 167 raw alarms and one synthetic incident.
  AppTest verified the mixed storm and cleared stale results on endpoint
  change. All 47 tests passed on Python 3.11.18.
- Stage commit hash: `9957967d37068284e8ca61de038eca2cf3e62a0a`.

## Dashboard UI refinement (2026-12-02)

- Request: Make the dashboard easier to scan, bring the world map higher,
  group the simulation controls, and refine the visual style.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Added a dark navy theme, a map-first world layout, grouped
  simulation controls, and incident summaries with expandable timelines.
  Inspected both views in the browser at desktop and 390-pixel widths.
  AppTest exercised both views and all 47 pytest tests passed.
- Stage commit hash: `d800d6a8493d77abfa87447233a773ab46d97a08`.

## One-click mixed-storm demo (2026-12-02)

- Request: Add a one-click Chennai to Tuas mixed-storm preset and update
  the one-minute demo walkthrough.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Browser verification showed 188 raw alarms, two incidents, and
  the separate Client1 fault after one click. A regression test confirmed
  that users can change the destination, run a custom scenario, and
  restore the preset. All 48 pytest tests passed.
- Stage commit hash: `a94fc8306ee25d191dd86b77d390eca4a77026a6`.

## Public Streamlit deployment (2026-12-02)

- Request: Publish the challenge demo on Streamlit Community Cloud and
  verify the world map and one-click preset on the hosted app.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Deployed main/app.py with Python 3.11 at
  https://noc-alarm-triage.streamlit.app/. Verified the 1,413-point catalog
  and the Chennai to Tuas preset in the hosted browser. It produced 188
  alarms and two incidents, with Client1 LOF separate.
- Stage commit hash (deployed app): `6705cad5e7ad7d27999c34b2a1da3aa34b548547`.
