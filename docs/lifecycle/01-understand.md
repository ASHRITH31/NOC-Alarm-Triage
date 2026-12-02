# Understand

## Problem

A fiber cut or amplifier failure can trigger hundreds of alarms along an optical
or subsea transport path. Loss of signal, AIS, bit errors, and client or circuit
outages can all describe the same underlying failure. Operators must reconstruct
the sequence across devices and vendors before they can locate the fault.

## Users and pain points

- NOC operators need to identify the suspected fault, impacted services, and
  first diagnostic action while an alarm storm is still arriving.
- Transport engineers need to trace that assessment back to the topology,
  alarm timestamps, and individual symptoms.
- Field teams need a suspected span or element to guide fault isolation.
- Duplicate and flapping alarms add volume, while unrelated faults arriving
  in the same time window can be mistaken for symptoms of the same failure.

## Success criteria

- Collapse the seeded fiber cut between Amp2 and Amp3 into one incident with
  the expected root cause and more than 90% noise reduction.
- Produce two incidents for the mixed storm and keep the isolated card fault
  separate from the fiber cut.
- Produce repeatable results for the same scenario, seed, and time window.
- Show confidence, affected services, symptoms, reasoning, and a suggested
  next action for each incident. Make the raw alarms available for inspection.

## Vendor-neutral correlation

Vendor NMS correlation can cover alarms within its own management domain.
NOC Alarm Triage uses one shared topology to relate alarms across domains,
including line equipment, amplifiers, and client ports. The tool uses rules
to identify a suspected cause and explain which downstream alarms it accounts
for. All topology, service, and alarm data used in the project is synthetic.
