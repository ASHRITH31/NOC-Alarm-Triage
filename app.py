"""Streamlit dashboard for synthetic optical alarm triage."""

from collections import Counter
from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from correlator import DEFAULT_WINDOW_SECONDS, Incident, correlate_alarms
from generator import SCENARIOS, Alarm, generate_alarms
from incident_map import build_incident_map
from landings import load_catalog, render_landing_catalog
from topology import DEFAULT_TOPOLOGY, Topology, build_topology

_SCENARIO_LABELS = {
    "fiber_cut": "Fiber cut",
    "amp_failure": "Amplifier failure",
    "fiber_degradation": "Fiber degradation",
    "isolated_card_fault": "Isolated card fault",
    "mixed_storm": "Mixed storm",
}
_SEVERITY_COLORS = {
    "critical": "red",
    "major": "orange",
    "minor": "blue",
    "warning": "gray",
}
_TOPOLOGY_COLORS = {
    "Root cause": ("#fecaca", "#7f1d1d"),
    "Affected": ("#fde68a", "#78350f"),
    "Healthy": ("#bbf7d0", "#14532d"),
}


def render_topology(incidents: tuple[Incident, ...], topology: Topology) -> None:
    roots = {incident.root_cause_element for incident in incidents}
    affected = {
        element.id
        for root in roots
        for element in topology.downstream_of(root)
        if element.type != "client_port"
    }
    affected.update(
        topology.services[service_id].client_port_id
        for incident in incidents
        for service_id in incident.affected_services
    )

    boxes = []
    for element in (*topology.line_path, *topology.client_ports):
        status = "Healthy"
        if element.id in roots:
            status = "Root cause"
        elif element.id in affected:
            status = "Affected"

        background, foreground = _TOPOLOGY_COLORS[status]
        vendor = element.vendor or "Passive fiber"
        boxes.append(
            f'<div class="noc-node" role="listitem" style="background:{background};color:{foreground}">'
            f'<strong>{escape(element.id)}</strong><small>{escape(vendor)}</small>'
            f'<small>{status}</small></div>'
        )

    st.html(
        """
        <style>
        .noc-topology { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(6.5rem, 100%), 1fr));
                        gap: .4rem; padding: .25rem 0 .65rem; }
        .noc-node { min-width: 0; padding: .55rem .45rem; border-radius: .55rem;
                    line-height: 1.25; overflow-wrap: anywhere; }
        .noc-node strong { font-size: .82rem; }
        .noc-node small { display: block; font-size: .72rem; margin-top: .25rem; }
        </style>
        <div class="noc-topology" role="list" aria-label="Transport topology">
        """
        + "".join(boxes)
        + "</div>"
    )


def render_timeline(incident: Incident) -> None:
    alarms = (incident.root_cause_alarm, *incident.symptom_alarms)
    points = [
        {
            "Seconds": (alarm.timestamp - incident.start_time).total_seconds(),
            "Element": alarm.element,
            "Role": "Root cause" if index == 0 else "Symptom",
            "Alarm type": alarm.alarm_type,
            "Alarm ID": alarm.alarm_id,
        }
        for index, alarm in enumerate(alarms)
    ]
    figure = px.scatter(
        points,
        x="Seconds",
        y="Element",
        color="Role",
        symbol="Role",
        color_discrete_map={"Root cause": "#ef4444", "Symptom": "#d97706"},
        hover_data=["Alarm type", "Alarm ID"],
        labels={"Seconds": "Seconds from incident start"},
    )
    figure.update_traces(marker_size=10)
    figure.update_layout(
        height=max(240, 135 + 28 * len({alarm.element for alarm in alarms})),
        margin=dict(l=10, r=15, t=20, b=20),
        legend=dict(orientation="h", title=None),
    )
    st.plotly_chart(figure, width="stretch", key=f"timeline-{incident.incident_id}")


def render_incident(incident: Incident) -> None:
    with st.container(border=True):
        st.badge(incident.severity.title(), color=_SEVERITY_COLORS[incident.severity])
        st.subheader(f"{incident.root_cause_element} · {incident.root_cause_alarm.alarm_type}")
        st.caption(
            f"{incident.incident_id} · {incident.start_time:%H:%M:%S %Z}"
            f" · {incident.duration:.1f} s"
        )
        st.write(f"**Affected services** · {', '.join(incident.affected_services) or 'None'}")
        st.markdown(f"**Next action**\n\n{incident.suggested_action}")
        st.progress(incident.confidence, text=f"Confidence {incident.confidence:.1%}")

        with st.expander(f"Symptoms and timeline · {incident.incident_id}"):
            symptoms = Counter(alarm.alarm_type for alarm in incident.symptom_alarms)
            summary = ", ".join(
                f"{alarm_type} ×{count}" for alarm_type, count in symptoms.most_common()
            )
            st.write(f"**Symptoms ({len(incident.symptom_alarms)})** · {summary or 'None'}")
            st.markdown(f"**Correlation explanation**\n\n{incident.explanation}")
            render_timeline(incident)


def raw_alarm_table(alarms: list[Alarm]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Alarm ID": alarm.alarm_id,
            "Timestamp": alarm.timestamp,
            "Element": alarm.element,
            "Alarm type": alarm.alarm_type,
            "Severity": alarm.severity,
            "Message": alarm.message,
        }
        for alarm in alarms
    )


def run_mixed_storm_demo() -> None:
    catalog = load_catalog()
    origin, destination = "chennai-india", "tuas-singapore"
    scenario, seed, window = "mixed_storm", 49, int(DEFAULT_WINDOW_SECONDS)
    st.session_state.update({
        "landing-origin": origin,
        "landing-destination": destination,
        "triage-scenario-world": scenario,
        "triage-seed-world": seed,
        "triage-window-world": window,
        "triage-settings-world": (
            (catalog[origin]["name"], catalog[destination]["name"]),
            scenario,
            seed,
            window,
        ),
    })



def render_triage(topology: Topology, *, demo: bool) -> None:
    view = "demo" if demo else "world"
    endpoints = topology.line_path[0].id, topology.line_path[-1].id

    seed_key = f"triage-seed-{view}"
    window_key = f"triage-window-{view}"
    st.session_state.setdefault(seed_key, 49)
    st.session_state.setdefault(window_key, int(DEFAULT_WINDOW_SECONDS))

    form_location = st.sidebar if demo else st
    with form_location.form(f"scenario-controls-{view}"):
        scenario_col, seed_col, window_col = (st, st, st) if demo else st.columns((2, 1, 1))
        scenario = scenario_col.selectbox(
            "Scenario", SCENARIOS, format_func=_SCENARIO_LABELS.__getitem__,
            key=f"triage-scenario-{view}",
        )
        seed = seed_col.number_input(
            "Seed", min_value=0, max_value=2**31 - 1, value=None, step=1, key=seed_key,
        )
        window = window_col.number_input(
            "Correlation window (seconds)", min_value=1, max_value=300,
            value=None, step=1, key=window_key,
        )
        generate = st.form_submit_button(
            "Generate" if demo else "Run synthetic triage", type="primary", width="stretch",
        )

    settings_key = f"triage-settings-{view}"
    previous = st.session_state.get(settings_key)
    if generate and (seed is None or window is None):
        st.error("Enter a seed and a correlation window.")
    elif generate or (demo and previous is None):
        st.session_state[settings_key] = (endpoints, scenario, seed, window)
        previous = st.session_state[settings_key]
    if previous is None or previous[0] != endpoints:
        st.caption("Choose a scenario and run triage to see incidents for this pair.")
        return

    _, scenario, seed, window = previous
    alarms = generate_alarms(scenario, seed, topology=topology)
    result = correlate_alarms(alarms, window, topology=topology)

    incident_label = "incident" if result.incident_count == 1 else "incidents"
    st.header(f"{result.raw_count} raw alarms → {result.incident_count} {incident_label}")
    st.caption(f"{_SCENARIO_LABELS[scenario]} · Seed {seed} · {window} s correlation window")
    raw, incidents, reduction = st.columns(3)
    raw.metric("Raw alarms", result.raw_count, border=True)
    incidents.metric("Incidents", result.incident_count, border=True)
    reduction.metric("Noise reduction", f"{result.noise_reduction_percent:.1f}%", border=True)

    st.subheader("Incidents")
    for incident in result.incidents:
        render_incident(incident)

    st.subheader("Transport topology")
    render_topology(result.incidents, topology)
    if demo:
        st.subheader("Incident map")
        by_id = {incident.incident_id: incident for incident in result.incidents}
        selection = st.selectbox(
            "Incident to show on map",
            by_id,
            format_func=lambda incident_id: (
                f"{incident_id} · {by_id[incident_id].root_cause_element}"
                f" · {by_id[incident_id].root_cause_alarm.alarm_type}"
            ),
            key=f"map-incident-{scenario}-{seed}-{window}",
        )
        selected_incident = by_id[selection]
        st.caption(
            "Illustrative route and equipment positions. Client faults are shown at "
            "their terminal city. Basemap made with Natural Earth."
        )
        st.plotly_chart(
            build_incident_map(selected_incident), width="stretch", theme=None,
            key="selected-incident-map",
        )
        st.caption(
            f"Affected services · {', '.join(selected_incident.affected_services) or 'None'}"
        )

    if st.toggle("Show raw alarms"):
        st.dataframe(raw_alarm_table(alarms), hide_index=True, width="stretch")


def main() -> None:
    st.set_page_config(page_title="NOC Alarm Triage", layout="wide")
    st.html("""
        <style>
        [data-testid="stMainBlockContainer"] {
            padding-top: 3.5rem;
            padding-inline: clamp(1rem, 3vw, 3rem);
            max-width: 100rem;
        }
        [data-testid="stSidebar"] { border-right: 1px solid #2a3d57; }
        [data-testid="stMetric"] {
            background: #15243a;
            border: 1px solid #344b67;
            border-radius: .8rem;
        }
        [data-testid="stMetricValue"] { color: #74dcfa; }
        [data-testid="stBaseButton-primary"],
        [data-testid="stBaseButton-primaryFormSubmit"] { color: #0b1424; }
        [data-testid="stPlotlyChart"] { overflow: hidden; border-radius: .8rem; }
        .noc-brand { color: #8bdcf0; font-size: .9rem; font-weight: 700; letter-spacing: .03em; }
        @media (max-width: 640px) {
            [data-testid="stMainBlockContainer"] { padding-top: 3.25rem; }
            [data-testid="stMainBlockContainer"] h1 { font-size: 2rem; }
        }
        </style>
    """)
    st.sidebar.html('<div class="noc-brand">NOC Alarm Triage</div>')
    view = st.sidebar.radio("View", ("Demo triage", "World cable landings"))
    if view == "Demo triage":
        st.title("Chennai–Singapore triage")
        st.caption("Synthetic optical transport alarms")
        render_triage(DEFAULT_TOPOLOGY, demo=True)
        return

    endpoints = render_landing_catalog(run_mixed_storm_demo)
    if endpoints is not None:
        st.subheader("Synthetic triage")
        st.caption(f"Illustrative path · {endpoints[0]} → {endpoints[1]}")
        render_triage(build_topology(*endpoints), demo=False)


if __name__ == "__main__":
    main()
