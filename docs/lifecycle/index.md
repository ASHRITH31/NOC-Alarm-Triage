# Lifecycle

This index maps the eight Build with Codex lifecycle stages to evidence from
NOC Alarm Triage. The [Codex evidence log](../evidence/log.md) records build
stages, outcomes, commit hashes, and model and effort settings where confirmed.

## Understand

Defined the cross-vendor alarm storm problem, the operators who experience it,
and success criteria for correlating a fiber cut while keeping an independent
card fault separate. [Problem and success criteria](01-understand.md)

## Plan

Used approval checkpoints to sequence topology, alarm generation, correlation,
verification, dashboard work, and release documentation. The implementation
stages record the requested scope and delivered outcome.
[Implementation evidence](../evidence/log.md#stage-1---topology-2026-12-02)

## Set up

Established the Python stack, repository working rules, and a GitHub Actions
workflow that runs pytest on pushes.
[AGENTS.md](../../AGENTS.md) · [Foundations commit](https://github.com/ASHRITH31/NOC-Alarm-Triage/commit/bb4db94) · [CI workflow](../../.github/workflows/ci.yml)

## Build

Built a vendor-neutral topology, seeded synthetic alarm scenarios, and a
rule-based correlator. The Streamlit dashboard presents incident confidence,
affected services, and next actions. The world map adds a historical landing
catalog and lets users simulate triage between two selected endpoints.
[Correlator diff](https://github.com/ASHRITH31/NOC-Alarm-Triage/commit/32d24e7) · [Dashboard diff](https://github.com/ASHRITH31/NOC-Alarm-Triage/commit/be05db8) · [World map and simulation diff](https://github.com/ASHRITH31/NOC-Alarm-Triage/commit/9957967)

## Test

Covered expected roots and incident counts, independent card-fault isolation,
flap suppression, and more than 90% noise reduction for the synthetic fiber
cut. A Streamlit regression test covers the one-click mixed-storm preset
and custom endpoint selection. The recorded full suite passed 48 tests.
[Correlator tests](../../tests/test_correlator.py) · [Preset tests](../../tests/test_landing_triage.py) · [GitHub Actions](https://github.com/ASHRITH31/NOC-Alarm-Triage/actions)

## Debug

Verified that an intentionally injected regression caused the card-fault
isolation test to fail, then reran against the normal implementation. Later,
fixed topology boxes overflowing to the right and verified that all four client
boxes fit on both hosted triage views at desktop width and 390 pixels.
[Regression evidence](../evidence/log.md#stage-4---correlator-tests-2026-12-02) · [Topology fix](https://github.com/ASHRITH31/NOC-Alarm-Triage/commit/d01efeb)

## Review

Checked both dashboard views at desktop and mobile widths, inspected the
one-click flow, and made the historical dataset attribution easy to find.
[Browser review](../evidence/log.md#dashboard-ui-refinement-2026-12-02) · [Data source and license](../../README.md#data-source-and-license)

## Ship

Deployed on Streamlit Community Cloud and verified that the hosted Chennai
to Tuas mixed storm showed 188 raw alarms and two incidents, with the Client1
LOF fault separate.
[Live demo](https://noc-alarm-triage.streamlit.app/) · [Deployment evidence](../evidence/log.md#public-streamlit-deployment-2026-12-02) · [Local run instructions](../../README.md#run-locally)
