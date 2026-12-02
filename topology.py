"""Synthetic Chennai-to-Singapore optical transport topology."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Element:
    id: str
    type: str
    position_index: int
    vendor: str | None


@dataclass(frozen=True)
class Channel:
    id: str
    route: tuple[str, ...]


@dataclass(frozen=True)
class Service:
    id: str
    channel_id: str
    client_port_id: str


# A span sits between its endpoint elements. Passive fiber has no equipment vendor.
LINE_PATH = (
    Element("Chennai CLS", "terminal", 0, "Vendor A"),
    Element("Chennai CLS–Amp1", "fiber_span", 1, None),
    Element("Amp1", "amplifier", 2, "Vendor B"),
    Element("Amp1–Amp2", "fiber_span", 3, None),
    Element("Amp2", "amplifier", 4, "Vendor B"),
    Element("Amp2–Amp3", "fiber_span", 5, None),
    Element("Amp3", "amplifier", 6, "Vendor B"),
    Element("Amp3–Singapore CLS", "fiber_span", 7, None),
    Element("Singapore CLS", "terminal", 8, "Vendor A"),
)

LINE_ROUTE = tuple(element.id for element in LINE_PATH)
CHANNELS = {
    channel_id: Channel(channel_id, LINE_ROUTE)
    for channel_id in ("CH1", "CH2", "CH3")
}
SERVICES = {
    service.id: service
    for service in (
        Service("SVC1", "CH1", "Client1"),
        Service("SVC2", "CH1", "Client2"),
        Service("SVC3", "CH2", "Client3"),
        Service("SVC4", "CH3", "Client4"),
    )
}
CLIENT_PORTS = tuple(
    Element(service.client_port_id, "client_port", len(LINE_PATH), "Vendor C")
    for service in SERVICES.values()
)
ELEMENTS = {element.id: element for element in (*LINE_PATH, *CLIENT_PORTS)}


def upstream_of(element_id: str) -> tuple[Element, ...]:
    """Return upstream elements in Chennai-to-Singapore order."""
    position = ELEMENTS[element_id].position_index
    return LINE_PATH[:position]


def downstream_of(element_id: str) -> tuple[Element, ...]:
    """Return downstream line elements and Singapore client ports."""
    position = ELEMENTS[element_id].position_index
    if position == len(LINE_PATH):
        return ()
    return (*LINE_PATH[position + 1 :], *CLIENT_PORTS)


def services_affected_by(element_id: str) -> tuple[Service, ...]:
    """Return services delivered through the element or its client port."""
    element = ELEMENTS[element_id]
    return tuple(
        service
        for service in SERVICES.values()
        if element.id == service.client_port_id
        or element.id in CHANNELS[service.channel_id].route
    )
