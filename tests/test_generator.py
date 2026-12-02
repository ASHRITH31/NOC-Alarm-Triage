from collections import Counter

import pytest

from generator import CARD_PORT, CUT_SPAN, SCENARIOS, generate_alarms
from topology import ELEMENTS, downstream_of


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_scenarios_are_reproducible_and_use_known_elements(scenario: str) -> None:
    alarms = generate_alarms(scenario, seed=42)

    assert alarms == generate_alarms(scenario, seed=42)
    assert [alarm.timestamp for alarm in alarms] == sorted(
        alarm.timestamp for alarm in alarms
    )
    assert all(alarm.element in ELEMENTS for alarm in alarms)
    assert len({alarm.alarm_id for alarm in alarms}) == len(alarms)


@pytest.mark.parametrize("seed", range(8))
def test_fiber_cut_creates_a_cross_vendor_cascade(seed: int) -> None:
    alarms = generate_alarms("fiber_cut", seed)
    root, *symptoms = alarms
    duration = (alarms[-1].timestamp - root.timestamp).total_seconds()

    assert 150 <= len(alarms) <= 300
    assert 1 <= duration <= 30
    assert (root.element, root.alarm_type) == (CUT_SPAN, "LOS")
    assert {alarm.element for alarm in symptoms} <= {
        element.id for element in downstream_of(CUT_SPAN)
    }
    assert {ELEMENTS[alarm.element].vendor for alarm in symptoms} == {
        "Vendor A", "Vendor B", "Vendor C",
    }
    counts = Counter((alarm.element, alarm.alarm_type) for alarm in symptoms)
    assert max(counts.values()) > 1


@pytest.mark.parametrize(
    ("scenario", "element", "alarm_type"),
    (
        ("amp_failure", "Amp2", "AMP_PUMP_FAIL"),
        ("fiber_degradation", CUT_SPAN, "OSNR_DEGRADED"),
        ("isolated_card_fault", CARD_PORT, "LOF"),
    ),
)
def test_other_scenarios_begin_with_the_expected_fault(
    scenario: str, element: str, alarm_type: str
) -> None:
    root = generate_alarms(scenario)[0]

    assert (root.element, root.alarm_type) == (element, alarm_type)


def test_mixed_storm_retains_cut_and_adds_card_fault_and_flaps() -> None:
    fiber_cut = generate_alarms("fiber_cut", seed=7)
    mixed = generate_alarms("mixed_storm", seed=7)

    flaps = [alarm for alarm in mixed if alarm.alarm_type == "LINK_FLAP"]
    card_faults = [
        alarm for alarm in mixed
        if (alarm.element, alarm.alarm_type) == (CARD_PORT, "LOF")
    ]
    assert len(flaps) == 20
    assert {alarm.element for alarm in flaps} == {"Amp3"}
    assert len(card_faults) == 1
    assert (mixed[0].element, mixed[0].alarm_type) == (CUT_SPAN, "LOS")
    assert len(mixed) == len(fiber_cut) + 21


def test_seed_changes_the_storm_and_unknown_scenario_is_rejected() -> None:
    assert generate_alarms("fiber_cut", seed=1) != generate_alarms("fiber_cut", seed=2)
    with pytest.raises(ValueError, match="Unknown alarm scenario"):
        generate_alarms("unknown")
