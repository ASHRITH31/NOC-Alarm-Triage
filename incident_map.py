"""Offline map of the illustrative Chennai-to-Singapore route."""

import json
from pathlib import Path

import plotly.graph_objects as go

from correlator import Incident
from topology import ELEMENTS, LINE_PATH, downstream_of

# Longitude and latitude. Intermediate positions are invented for the demo.
_ROUTE = (
    (80.27, 13.08),
    (86.0, 9.0),
    (92.6, 6.5),
    (98.9, 4.8),
    (103.82, 1.35),
)
_LAND_OUTLINES = Path(__file__).with_name("data") / "land_outlines.json"
_COLORS = {"Suspected root": "#b91c1c", "Affected": "#a16207", "Other route": "#334155"}


def land_trace(path: Path) -> go.Scatter:
    """Draw bundled land polygons without a map tile service."""
    longitude, latitude = [], []
    for ring in json.loads(path.read_text(encoding="ascii")):
        x, y = zip(*ring)
        longitude.extend((*x, None))
        latitude.extend((*y, None))
    return go.Scatter(
        x=longitude, y=latitude, mode="lines", fill="toself",
        fillcolor="#e2e8f0", line=dict(color="#94a3b8", width=0.7),
        hoverinfo="skip", showlegend=False,
    )


def build_incident_map(incident: Incident) -> go.Figure:
    """Highlight the selected incident's root and downstream route."""
    root = ELEMENTS[incident.root_cause_element]
    affected = {element.id for element in downstream_of(root.id)}
    figure = go.Figure(land_trace(_LAND_OUTLINES))

    shown = set()
    for element in LINE_PATH:
        status = "Other route"
        if element.id == root.id:
            status = "Suspected root"
        elif element.id in affected:
            status = "Affected"
        color = _COLORS[status]
        index = element.position_index // 2
        if element.type == "fiber_span":
            x, y = zip(*_ROUTE[index:index + 2])
            figure.add_scatter(
                x=x, y=y, mode="lines", line=dict(color=color, width=5),
                hovertemplate=f"{element.id} · {status}<extra></extra>",
                name=status, legendgroup=status, showlegend=status not in shown,
            )
        else:
            longitude, latitude = _ROUTE[index]
            figure.add_scatter(
                x=[longitude], y=[latitude], mode="markers+text",
                text=[element.id], textposition="top right",
                textfont=dict(color="#0f172a", size=12),
                marker=dict(color=color, size=11, line=dict(color="white", width=1)),
                hovertemplate=f"{element.id} · {status}<extra></extra>",
                name=status, legendgroup=status, showlegend=status not in shown,
            )
        shown.add(status)

    if root.type == "client_port":
        longitude, latitude = _ROUTE[-1]
        figure.add_scatter(
            x=[longitude], y=[latitude], mode="markers+text", text=[root.id],
            textposition="bottom right", textfont=dict(color="#7f1d1d", size=13),
            marker=dict(color=_COLORS["Suspected root"], size=18, symbol="circle-open"),
            hovertemplate=f"{root.id} · Suspected root at Singapore<extra></extra>",
            name="Suspected root",
        )

    figure.update_layout(
        height=410, margin=dict(l=8, r=8, t=10, b=10),
        plot_bgcolor="#eff6ff", paper_bgcolor="#eff6ff", font=dict(color="#0f172a"),
        legend=dict(orientation="h"),
        xaxis=dict(range=[75, 111], visible=False),
        yaxis=dict(range=[-6, 22], visible=False, scaleanchor="x", scaleratio=1),
    )
    return figure
