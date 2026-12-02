import pytest

from topology import (
    CHANNELS,
    ELEMENTS,
    SERVICES,
    downstream_of,
    services_affected_by,
    upstream_of,
)


def test_amp2_to_amp3_span_has_ordered_neighbors() -> None:
    upstream = upstream_of("Amp2–Amp3")
    downstream = downstream_of("Amp2–Amp3")

    assert upstream[0].id == "Chennai CLS"
    assert upstream[-1].id == "Amp2"
    assert [element.id for element in downstream[:3]] == [
        "Amp3",
        "Amp3–Singapore CLS",
        "Singapore CLS",
    ]
    assert {element.vendor for element in downstream} == {
        "Vendor A",
        "Vendor B",
        "Vendor C",
        None,
    }


def test_shared_span_affects_all_four_services_across_three_channels() -> None:
    affected = services_affected_by("Amp2–Amp3")

    assert [service.id for service in affected] == list(SERVICES)
    assert {service.channel_id for service in affected} == set(CHANNELS)
    assert len(affected) == 4
    assert len(CHANNELS) == 3


def test_client_port_only_affects_its_own_service() -> None:
    assert upstream_of("Client1")[-1] == ELEMENTS["Singapore CLS"]
    assert downstream_of("Client1") == ()
    assert services_affected_by("Client1") == (SERVICES["SVC1"],)


@pytest.mark.parametrize("lookup", (upstream_of, downstream_of, services_affected_by))
def test_unknown_element_id_raises_key_error(lookup) -> None:
    with pytest.raises(KeyError, match="missing"):
        lookup("missing")
