"""Deterministic correlation for alarms on the synthetic transport topology."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from math import isfinite

from generator import Alarm, AlarmType, Severity
from topology import DEFAULT_TOPOLOGY, Topology

DEFAULT_WINDOW_SECONDS = 30.0

_SEVERITY = {"warning": 0, "minor": 1, "major": 2, "critical": 3}
_HARD_FAULTS = {
    "LOS", "LOF", "FEC_UNCORRECTABLE", "AMP_PUMP_FAIL", "CLIENT_PORT_DOWN", "CIRCUIT_DOWN",
}
_HARD_SYMPTOMS = {
    "LOS", "LOF", "LOW_RX_POWER", "OSNR_DEGRADED", "FEC_UNCORRECTABLE",
    "AIS", "CLIENT_PORT_DOWN", "CIRCUIT_DOWN", "LINK_FLAP",
}
_SOFT_SYMPTOMS = {"LOW_RX_POWER", "OSNR_DEGRADED", "FEC_UNCORRECTABLE", "LINK_FLAP"}
_ROOT_KNOWLEDGE: dict[AlarmType, float] = {
    "LOS": 0.95, "AMP_PUMP_FAIL": 1.0, "LOF": 0.85,
    "LOW_RX_POWER": 0.75, "OSNR_DEGRADED": 0.8, "FEC_UNCORRECTABLE": 0.7,
    "AIS": 0.25, "CLIENT_PORT_DOWN": 0.65, "CIRCUIT_DOWN": 0.55, "LINK_FLAP": 0.3,
}
_ACTIONS: dict[AlarmType, str] = {
    "LOS": "Run C-OTDR upstream of {element}, check protection switching, and dispatch the field team if a break is confirmed.",
    "AMP_PUMP_FAIL": "Check pump status and power at {element}, verify redundancy, and escalate to the field team.",
    "LOF": "Check framing, card status, and optical levels at {element}.",
    "LOW_RX_POWER": "Measure receive power at {element} and inspect upstream connectors and span loss.",
    "OSNR_DEGRADED": "Measure OSNR and amplifier gain around {element} and check span loss.",
    "FEC_UNCORRECTABLE": "Review pre-FEC BER and optical margins at {element}.",
    "AIS": "Trace the incoming signal upstream from {element} and check line alarms.",
    "CLIENT_PORT_DOWN": "Check port state and the client transceiver at {element}.",
    "CIRCUIT_DOWN": "Verify provisioning and the client attachment at {element}.",
    "LINK_FLAP": "Review link state transitions and physical connections at {element}.",
}


@dataclass(frozen=True)
class Incident:
    incident_id: str
    root_cause_alarm: Alarm
    root_cause_element: str
    confidence: float
    symptom_alarms: tuple[Alarm, ...]
    affected_services: tuple[str, ...]
    start_time: datetime
    duration: float
    severity: Severity
    suggested_action: str
    explanation: str


@dataclass(frozen=True)
class CorrelationResult:
    incidents: tuple[Incident, ...]
    raw_count: int
    incident_count: int
    noise_reduction_percent: float


def _chronological(alarm: Alarm) -> tuple[datetime, str, str, str, str, str]:
    return (
        alarm.timestamp, alarm.element, alarm.alarm_type, alarm.alarm_id,
        alarm.severity, alarm.message,
    )


def _deduplicate(
    alarms: list[Alarm], window_seconds: float
) -> list[Alarm]:
    retained: list[Alarm] = []
    recent: dict[tuple[str, AlarmType, str], datetime] = {}
    for alarm in alarms:
        text = "" if alarm.alarm_type == "LINK_FLAP" else alarm.message
        signature = (alarm.element, alarm.alarm_type, text)
        previous = recent.get(signature)
        if previous is None or (alarm.timestamp - previous).total_seconds() > window_seconds:
            retained.append(alarm)
            recent[signature] = alarm.timestamp
    return retained


def _root_priority(alarm: Alarm, topology: Topology) -> tuple[int, bool, datetime, str, str, str, str, str]:
    return (
        topology.elements[alarm.element].position_index,
        alarm.alarm_type not in _HARD_FAULTS,
        *_chronological(alarm),
    )


def _compatible(root: Alarm, candidate: Alarm, topology: Topology) -> bool:
    if root.alarm_type in {"LOS", "AMP_PUMP_FAIL"}:
        if candidate.alarm_type == "LOF" and topology.elements[candidate.element].type == "client_port":
            return False
        return candidate.alarm_type in _HARD_SYMPTOMS
    if root.alarm_type in {"LOW_RX_POWER", "OSNR_DEGRADED"}:
        return candidate.alarm_type in _SOFT_SYMPTOMS
    return root.alarm_type == "LOF" and candidate.alarm_type in {
        "AIS", "CLIENT_PORT_DOWN", "CIRCUIT_DOWN",
    }


def correlate_alarms(
    alarms: Iterable[Alarm],
    window_seconds: float = DEFAULT_WINDOW_SECONDS,
    *,
    topology: Topology = DEFAULT_TOPOLOGY,
) -> CorrelationResult:
    """Group retained alarms. Durations are seconds and confidence is 0–1."""
    if not isfinite(window_seconds) or window_seconds <= 0:
        raise ValueError("window_seconds must be finite and greater than zero")

    ordered = sorted(alarms, key=_chronological)
    retained = _deduplicate(ordered, window_seconds)
    pending = dict.fromkeys(sorted(retained, key=lambda alarm: _root_priority(alarm, topology)))
    incidents = []

    while pending:
        root = next(iter(pending))
        del pending[root]
        downstream = {element.id for element in topology.downstream_of(root.element)}
        scope = downstream | {root.element}
        nearby = tuple(
            alarm for alarm in pending
            if alarm.element in scope
            and abs((alarm.timestamp - root.timestamp).total_seconds()) <= window_seconds
        )
        symptoms = tuple(sorted(
            (alarm for alarm in nearby if _compatible(root, alarm, topology)),
            key=_chronological,
        ))
        for alarm in symptoms:
            del pending[alarm]

        start = min(alarm.timestamp for alarm in (root, *symptoms))
        end = max(alarm.timestamp for alarm in (root, *symptoms))
        explained = len(symptoms) / len(nearby) if nearby else 0.0
        ordered_ratio = (
            sum(alarm.timestamp >= root.timestamp for alarm in symptoms) / len(symptoms)
            if symptoms else 0.0
        )
        knowledge = _ROOT_KNOWLEDGE[root.alarm_type]
        confidence = round(0.4 * explained + 0.25 * ordered_ratio + 0.35 * knowledge, 3)
        severity = max((root, *symptoms), key=lambda alarm: _SEVERITY[alarm.severity]).severity
        incidents.append(Incident(
            incident_id=f"INC-{len(incidents) + 1:04d}",
            root_cause_alarm=root,
            root_cause_element=root.element,
            confidence=confidence,
            symptom_alarms=symptoms,
            affected_services=tuple(service.id for service in topology.services_affected_by(root.element)),
            start_time=start,
            duration=(end - start).total_seconds(),
            severity=severity,
            suggested_action=_ACTIONS[root.alarm_type].format(element=root.element),
            explanation=(
                f"{root.alarm_type} at {root.element} explains {len(symptoms)} of "
                f"{len(nearby)} remaining alarms at that element or downstream "
                f"within {window_seconds:g} seconds. Confidence uses alarm coverage "
                f"({explained:.0%}), the share of symptoms at or after the root "
                f"({ordered_ratio:.0%}), and fault-type knowledge ({knowledge:.0%})."
            ),
        ))

    return CorrelationResult(
        incidents=tuple(incidents),
        raw_count=len(ordered),
        incident_count=len(incidents),
        noise_reduction_percent=(
            100 * (1 - len(incidents) / len(ordered)) if ordered else 0.0
        ),
    )
