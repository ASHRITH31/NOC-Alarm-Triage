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
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Implemented all five scenarios and all ten alarm types.
  Verified reproducibility, the fiber-cut count and timing, and the mixed
  storm's distinct card fault and 20 flap reports. All 27 tests passed
  on Python 3.11.18. The generator commit was pushed to origin/main.
- Stage commit hash: `c903f25be3dd2994768d7b8784fb69cf7c1e9e9d`.

## Stage 3 - Alarm correlator (2026-12-02)

- Request: Build deterministic, topology-aware incident correlation with
  deduplication, flap suppression, confidence, actions, and noise metrics.
- Model: Pending project owner confirmation.
- Reasoning effort: Pending project owner confirmation.
- Rationale: Pending project owner confirmation.
- Outcome: Verified all five expected root and incident patterns across 50
  seeds per scenario and confirmed that reversing inputs gives identical
  results. At seed 49, the fiber cut went from 167 alarms to one incident
  (99.40% reduction) and the mixed storm went from 188 to two (98.94%).
  All 27 existing tests passed on Python 3.11.18.
- Stage commit hash: `32d24e77f130ec73e6d976da9edb2f7ab86c0688`.
