"""Offline explorer for the archived global cable landing catalog."""

import json
from collections.abc import Callable
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from incident_map import land_trace

_DATA = Path(__file__).with_name("data")


@st.cache_data
def load_catalog() -> dict[str, dict]:
    """Load the dated snapshot by landing-point ID."""
    rows = json.loads((_DATA / "cable_landings.json").read_text(encoding="ascii"))
    return {row["id"]: row for row in sorted(rows, key=lambda row: row["name"])}


def shared_cables(origin: dict, destination: dict) -> tuple[str, ...]:
    """Find cable systems listed at both endpoints in the archived snapshot."""
    common = origin["cables"].keys() & destination["cables"].keys()
    return tuple(sorted(origin["cables"][cable] for cable in common))


def render_landing_catalog(run_demo: Callable[[], None]) -> tuple[str, str] | None:
    catalog = load_catalog()
    st.title("World cable landings")
    st.button("Run mixed-storm demo", on_click=run_demo)
    filters = st.columns(3)
    countries = sorted({row["country"] for row in catalog.values()})
    cables = {
        cable_id: name
        for row in catalog.values()
        for cable_id, name in row["cables"].items()
    }
    country = filters[0].selectbox("Country or territory", countries, index=None)
    cable = filters[1].selectbox(
        "Cable system", sorted(cables, key=cables.__getitem__),
        format_func=cables.__getitem__, index=None,
    )
    query = filters[2].text_input("Search landing points").strip().casefold()
    visible = [
        row for row in catalog.values()
        if (country is None or row["country"] == country)
        and (cable is None or cable in row["cables"])
        and query in row["name"].casefold()
    ]

    selected = [
        catalog[point]
        for key in ("landing-origin", "landing-destination")
        if (point := st.session_state.get(key)) in catalog
    ]

    figure = go.Figure(land_trace(_DATA / "world_land_outlines.json"))
    figure.add_scattergl(
        x=[row["longitude"] for row in visible],
        y=[row["latitude"] for row in visible],
        text=[row["name"] for row in visible],
        customdata=[row["id"] for row in visible],
        mode="markers", name="Landing point",
        marker=dict(size=6, color="#55d7f5", opacity=0.82),
        hovertemplate="%{text}<extra></extra>",
    )
    figure.add_scatter(
        x=[row["longitude"] for row in selected],
        y=[row["latitude"] for row in selected],
        text=[row["name"] for row in selected],
        mode="markers", name="Selected endpoint",
        marker=dict(size=13, color="#a5f3fc", line=dict(color="#0b1424", width=2)),
        hovertemplate="%{text}<extra></extra>",
    )
    figure.update_layout(
        height=330, margin=dict(l=10, r=10, t=4, b=8),
        plot_bgcolor="#0b1d35", paper_bgcolor="#0b1d35", font=dict(color="#dbeafe"),
        legend=dict(orientation="h", yanchor="top", y=1, x=0.02),
        xaxis=dict(range=[-180, 180], visible=False),
        yaxis=dict(range=[-61, 86], visible=False, scaleanchor="x", constrain="domain"),
    )
    event = st.plotly_chart(
        figure, width="stretch", theme=None, key="world-landings",
        on_select="rerun", selection_mode="points",
    )
    st.caption(f"{len(visible):,} matching landing points. Click a marker for its cable list.")
    st.caption(
        "Late-2022 snapshot · TeleGeography, archived by Open Undersea Cable Map · CC BY-NC-SA 3.0"
    )
    points = event.selection.points
    if points:
        point_id = points[-1].get("customdata")
        if point_id in catalog:
            row = catalog[point_id]
            st.markdown(f"**Landing point** · {row['name']}")
            names = ", ".join(sorted(row["cables"].values()))
            st.write(f"**Cable systems in snapshot** · {names or 'None listed'}")

    st.subheader("Choose simulation endpoints")
    pair = st.columns(2)
    origin = pair[0].selectbox(
        "Origin landing point", tuple(catalog), index=None, key="landing-origin",
        format_func=lambda point: catalog[point]["name"],
    )
    destination = pair[1].selectbox(
        "Destination landing point", tuple(point for point in catalog if point != origin),
        index=None, key="landing-destination", format_func=lambda point: catalog[point]["name"],
    )

    if not origin or not destination:
        return None
    a, b = catalog[origin], catalog[destination]
    common = shared_cables(a, b)
    if common:
        st.write("**Shared cable systems in snapshot** · " + ", ".join(common))
    else:
        st.info("No shared cable in this dataset.")
    st.caption(
        "The snapshot may include planned cables. Shared listings do not establish "
        "an operational service path. The simulation uses an illustrative line topology."
    )
    return a["name"], b["name"]
