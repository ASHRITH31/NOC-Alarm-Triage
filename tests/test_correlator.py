import pytest

from correlator import correlate_alarms
from generator import CARD_PORT, CUT_SPAN, generate_alarms


@pytest.mark.parametrize(
    ("scenario", "expected_roots"),
    (
        ("fiber_cut", ((CUT_SPAN, "LOS"),)),
        ("amp_failure", (("Amp2", "AMP_PUMP_FAIL"),)),
        ("fiber_degradation", ((CUT_SPAN, "OSNR_DEGRADED"),)),
        ("isolated_card_fault", ((CARD_PORT, "LOF"),)),
        ("mixed_storm", ((CUT_SPAN, "LOS"), (CARD_PORT, "LOF"))),
    ),
)
@pytest.mark.parametrize("seed", (0, 7, 49))
def test_scenario_roots_and_incident_counts(scenario, expected_roots, seed):
    alarms = generate_alarms(scenario, seed)
    result = correlate_alarms(alarms)

    assert result.raw_count == len(alarms)
    assert result.incident_count == len(expected_roots)
    assert tuple(
        (incident.root_cause_element, incident.root_cause_alarm.alarm_type)
        for incident in result.incidents
    ) == expected_roots
    assert all(0 <= incident.confidence <= 1 for incident in result.incidents)


def test_fiber_cut_reduces_noise_by_more_than_90_percent():
    result = correlate_alarms(generate_alarms("fiber_cut", 7))

    assert result.noise_reduction_percent > 90


def test_mixed_storm_keeps_the_card_fault_separate_and_suppresses_flaps():
    result = correlate_alarms(generate_alarms("mixed_storm", 7))
    line_incident, card_incident = result.incidents

    assert len(line_incident.affected_services) == 4
    assert card_incident.affected_services == ("SVC1",)
    assert card_incident.symptom_alarms == ()
    assert card_incident.root_cause_alarm not in line_incident.symptom_alarms
    assert sum(
        alarm.alarm_type == "LINK_FLAP" for alarm in line_incident.symptom_alarms
    ) == 1


def test_shorter_window_splits_a_storm_and_input_order_is_irrelevant():
    alarms = generate_alarms("fiber_cut", 7)

    assert correlate_alarms(alarms, 1).incident_count > 1
    assert correlate_alarms(alarms) == correlate_alarms(reversed(alarms))
