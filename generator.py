"""Seeded synthetic alarms for the Chennai-to-Singapore transport path."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from random import Random
from typing import Literal

from topology import DEFAULT_TOPOLOGY, Topology

AlarmType = Literal[
    "LOS", "LOF", "LOW_RX_POWER", "OSNR_DEGRADED", "FEC_UNCORRECTABLE",
    "AIS", "CLIENT_PORT_DOWN", "CIRCUIT_DOWN", "AMP_PUMP_FAIL", "LINK_FLAP",
]
Severity = Literal["critical", "major", "minor", "warning"]


@dataclass(frozen=True)
class Alarm:
    alarm_id: str
    timestamp: datetime
    element: str
    alarm_type: AlarmType
    severity: Severity
    message: str


SCENARIOS = (
    "fiber_cut", "amp_failure", "fiber_degradation", "isolated_card_fault",
    "mixed_storm",
)
DEFAULT_START = datetime(2026, 1, 1, tzinfo=timezone.utc)
CUT_SPAN = "Amp2–Amp3"
CARD_PORT = "Client1"

_DESCRIPTIONS: dict[AlarmType, tuple[Severity, str]] = {
    "LOS": ("critical", "Loss of optical signal"),
    "LOF": ("major", "Loss of framing"),
    "LOW_RX_POWER": ("major", "Received optical power below threshold"),
    "OSNR_DEGRADED": ("major", "Optical signal-to-noise ratio below threshold"),
    "FEC_UNCORRECTABLE": ("major", "Forward error correction could not recover frames"),
    "AIS": ("major", "Downstream alarm indication signal"),
    "CLIENT_PORT_DOWN": ("major", "Client port operationally down"),
    "CIRCUIT_DOWN": ("critical", "Client circuit unavailable"),
    "AMP_PUMP_FAIL": ("critical", "Amplifier pump failure"),
    "LINK_FLAP": ("warning", "Repeated link state transition"),
}
_HARD_SYMPTOMS: dict[str, tuple[AlarmType, ...]] = {
    "amplifier": ("LOS", "LOW_RX_POWER"),
    "terminal": ("LOS", "LOF", "AIS"),
    "client_port": ("CLIENT_PORT_DOWN", "CIRCUIT_DOWN"),
}
_DEGRADED_SYMPTOMS: dict[str, tuple[AlarmType, ...]] = {
    "amplifier": ("LOW_RX_POWER", "OSNR_DEGRADED"),
    "terminal": ("OSNR_DEGRADED", "FEC_UNCORRECTABLE"),
}

# Each tuple is an offset in seconds, an element ID, and an alarm type.
_Event = tuple[float, str, AlarmType]


def _cascade(
    rng: Random,
    root: str,
    root_type: AlarmType,
    count: int,
    duration: float,
    symptoms: dict[str, tuple[AlarmType, ...]],
    topology: Topology,
) -> list[_Event]:
    targets = [
        (element.id, alarm_type, element.position_index)
        for element in topology.downstream_of(root)
        for alarm_type in symptoms.get(element.type, ())
    ]
    events: list[_Event] = [(0, root, root_type)]
    positions = sorted({position for _, _, position in targets})
    for index in range(count - 1):
        # Visit every target before sampling repeated reports of the same alarm.
        element, alarm_type, position = (
            targets[index] if index < len(targets) else rng.choice(targets)
        )
        tier = positions.index(position)
        fraction = (tier + rng.uniform(0.05, 0.95)) / len(positions)
        events.append((duration * fraction, element, alarm_type))
    return events


def generate_alarms(
    scenario: str,
    seed: int = 0,
    *,
    start: datetime = DEFAULT_START,
    topology: Topology = DEFAULT_TOPOLOGY,
) -> list[Alarm]:
    """Return chronological, reproducible alarm records for a named scenario."""
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown alarm scenario: {scenario!r}")

    rng = Random(seed)
    card_fault: _Event = (0, CARD_PORT, "LOF")
    if scenario == "isolated_card_fault":
        events = [card_fault]
    elif scenario == "amp_failure":
        events = _cascade(rng, "Amp2", "AMP_PUMP_FAIL", 65, 18, _HARD_SYMPTOMS, topology)
    elif scenario == "fiber_degradation":
        events = _cascade(
            rng, CUT_SPAN, "OSNR_DEGRADED", 40, 24, _DEGRADED_SYMPTOMS, topology
        )
    else:
        events = _cascade(
            rng, CUT_SPAN, "LOS", rng.randint(150, 300),
            rng.uniform(2, 30), _HARD_SYMPTOMS, topology,
        )
        if scenario == "mixed_storm":
            events.append((8, CARD_PORT, "LOF"))
            events.extend(
                (1 + repeat * 0.2 + rng.uniform(0, 0.05), "Amp3", "LINK_FLAP")
                for repeat in range(20)
            )

    alarms = []
    for index, (offset, element, alarm_type) in enumerate(sorted(events), start=1):
        severity, description = _DESCRIPTIONS[alarm_type]
        alarms.append(Alarm(
            alarm_id=f"ALM-{index:04d}",
            timestamp=start + timedelta(seconds=offset),
            element=element,
            alarm_type=alarm_type,
            severity=severity,
            message=f"{description} at {element}",
        ))
    return alarms
