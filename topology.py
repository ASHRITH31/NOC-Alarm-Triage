"""Synthetic linear optical transport topologies."""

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


@dataclass(frozen=True)
class Topology:
    line_path: tuple[Element, ...]
    client_ports: tuple[Element, ...]
    channels: dict[str, Channel]
    services: dict[str, Service]
    elements: dict[str, Element]

    def upstream_of(self, element_id: str) -> tuple[Element, ...]:
        """Return upstream elements in path order."""
        return self.line_path[:self.elements[element_id].position_index]

    def downstream_of(self, element_id: str) -> tuple[Element, ...]:
        """Return downstream line elements and destination client ports."""
        position = self.elements[element_id].position_index
        if position == len(self.line_path):
            return ()
        return (*self.line_path[position + 1 :], *self.client_ports)

    def services_affected_by(self, element_id: str) -> tuple[Service, ...]:
        """Return services delivered through the element or its client port."""
        element = self.elements[element_id]
        return tuple(
            service
            for service in self.services.values()
            if element.id == service.client_port_id
            or element.id in self.channels[service.channel_id].route
        )


def build_topology(origin: str, destination: str) -> Topology:
    """Attach the synthetic line model to two distinct terminal names."""
    if origin == destination:
        raise ValueError("Choose distinct terminals")

    # A span sits between its endpoint elements. Passive fiber has no equipment vendor.
    line_path = (
        Element(origin, "terminal", 0, "Vendor A"),
        Element(f"{origin}–Amp1", "fiber_span", 1, None),
        Element("Amp1", "amplifier", 2, "Vendor B"),
        Element("Amp1–Amp2", "fiber_span", 3, None),
        Element("Amp2", "amplifier", 4, "Vendor B"),
        Element("Amp2–Amp3", "fiber_span", 5, None),
        Element("Amp3", "amplifier", 6, "Vendor B"),
        Element(f"Amp3–{destination}", "fiber_span", 7, None),
        Element(destination, "terminal", 8, "Vendor A"),
    )
    line_route = tuple(element.id for element in line_path)
    channels = {
        channel_id: Channel(channel_id, line_route)
        for channel_id in ("CH1", "CH2", "CH3")
    }
    services = {
        service.id: service
        for service in (
            Service("SVC1", "CH1", "Client1"),
            Service("SVC2", "CH1", "Client2"),
            Service("SVC3", "CH2", "Client3"),
            Service("SVC4", "CH3", "Client4"),
        )
    }
    client_ports = tuple(
        Element(service.client_port_id, "client_port", len(line_path), "Vendor C")
        for service in services.values()
    )
    elements = {element.id: element for element in (*line_path, *client_ports)}
    if len(elements) != len(line_path) + len(client_ports):
        raise ValueError("Terminal names conflict with synthetic element IDs")
    return Topology(line_path, client_ports, channels, services, elements)


DEFAULT_TOPOLOGY = build_topology("Chennai CLS", "Singapore CLS")
LINE_PATH = DEFAULT_TOPOLOGY.line_path
LINE_ROUTE = tuple(element.id for element in LINE_PATH)
CHANNELS = DEFAULT_TOPOLOGY.channels
SERVICES = DEFAULT_TOPOLOGY.services
CLIENT_PORTS = DEFAULT_TOPOLOGY.client_ports
ELEMENTS = DEFAULT_TOPOLOGY.elements
upstream_of = DEFAULT_TOPOLOGY.upstream_of
downstream_of = DEFAULT_TOPOLOGY.downstream_of
services_affected_by = DEFAULT_TOPOLOGY.services_affected_by
