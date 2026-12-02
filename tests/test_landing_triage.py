from pathlib import Path

from streamlit.testing.v1 import AppTest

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

def test_mixed_storm_preset_runs_immediately_and_allows_custom_triage() -> None:
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py", default_timeout=30).run()
    app.radio[0].set_value("World cable landings").run()
    app.button[0].click().run()

    def selectbox(label):
        return next(widget for widget in app.selectbox if widget.label == label)

    assert not app.exception
    assert selectbox("Origin landing point").value == "chennai-india"
    assert selectbox("Destination landing point").value == "tuas-singapore"
    assert selectbox("Scenario").value == "mixed_storm"
    assert [widget.value for widget in app.number_input] == [49, 30]
    assert "188 raw alarms → 2 incidents" in [item.value for item in app.header]
    assert "Client1 · LOF" in [item.value for item in app.subheader]

    selectbox("Destination landing point").select("bude-united-kingdom").run()
    assert not app.header
    selectbox("Scenario").select("fiber_cut")
    app.button[1].click().run()
    assert not app.exception
    assert "167 raw alarms → 1 incident" in [item.value for item in app.header]

    app.button[0].click().run()
    assert not app.exception
    assert selectbox("Destination landing point").value == "tuas-singapore"
    assert "188 raw alarms → 2 incidents" in [item.value for item in app.header]
