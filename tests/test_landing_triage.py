from correlator import correlate_alarms
from generator import generate_alarms
from landings import load_catalog, shared_cables
from topology import build_topology


def test_archived_landing_pairs_find_shared_and_unmatched_cables() -> None:
    catalog = load_catalog()
    origin = catalog["chennai-india"]
    destination = catalog["tuas-singapore"]

    assert "SeaMeWe-4" in shared_cables(origin, destination)
    assert shared_cables(origin, {"cables": {}}) == ()


def test_two_location_topology_flows_through_generator_and_correlator() -> None:
    topology = build_topology("Chennai, India", "Tuas, Singapore")
    alarms = generate_alarms("mixed_storm", 49, topology=topology)
    result = correlate_alarms(alarms, topology=topology)

    assert any(alarm.element == "Tuas, Singapore" for alarm in alarms)
    assert not any(alarm.element == "Singapore CLS" for alarm in alarms)
    assert topology.upstream_of("Client1")[-1].id == "Tuas, Singapore"
    assert result.incident_count == 2
    assert result.incidents[1].affected_services == ("SVC1",)
