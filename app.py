"""Storm Impact Explorer: a Dash app for state emergency-management directors.

Four linked charts built from whatever storm-event file is uploaded:
  1. U.S. state map          (where)            - Plotly choropleth
  2. Yearly trend by hazard  (when, over years) - Plotly stacked bars
  3. Kill vs. destroy        (relationship)     - Plotly log-log scatter
  4. Hazard clock            (when, in a year)  - custom React + D3 Dash component (storm_clock)

Run locally:  python app.py   ->  http://127.0.0.1:8050
"""
from __future__ import annotations

import math
import os
import pickle
import tempfile
import uuid
from collections import OrderedDict
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import (ALL, Dash, Input, Output, State, callback, ctx, dcc, html, no_update)
from dash.exceptions import PreventUpdate

import storm_data as sd
from storm_clock import HazardClock

ROOT = Path(__file__).resolve().parent
DEFAULT_FILE = ROOT / "data" / "storm_events_2016_2025.csv"
UPLOAD_DIR = Path(tempfile.gettempdir()) / "storm_uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# --------------------------------------------------------------------------- #
# Design tokens (light theme). Hazard colors come from storm_data.HAZARD_COLORS.
# --------------------------------------------------------------------------- #
INK, INK_2, GRID, EMPTY, SURFACE = "#191919", "#666666", "#ececea", "#efefed", "#ffffff"
RAMP = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]  # one-hue blue, light -> dark
COLORSCALE = [[i / (len(RAMP) - 1), c] for i, c in enumerate(RAMP)]
FONT = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

METRIC_WORD = {"total_damage_usd": "damage", "deaths": "deaths",
               "injuries": "injuries", "events": "significant events"}
SHORT_LABELS = {"Flood": "Flood", "Heat & Drought": "Heat", "Tropical & Coastal": "Tropical",
                "Hail": "Hail", "Tornado": "Tornado", "Thunderstorm & Wind": "T-storm",
                "Winter & Cold": "Winter", "Wildfire": "Wildfire", "Other": "Other"}
MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
ABBR_TO_STATE = {ab: name.title().replace(" Of ", " of ") for name, ab in sd.STATE_ABBR.items()}
EMPTY_SEL = {"state": None, "hazard": None, "month": None}

# --------------------------------------------------------------------------- #
# Dataset store: the bundled file plus uploads, kept on the server (not in the
# browser) so callbacks only pass a small key around.
# --------------------------------------------------------------------------- #
_CACHE: "OrderedDict[str, pd.DataFrame]" = OrderedDict()
DEFAULT_DF = sd.from_dataframe(pd.read_csv(DEFAULT_FILE, low_memory=False))[0]
DEFAULT_META = {"key": "default", "name": DEFAULT_FILE.name, "rows": len(DEFAULT_DF)}


def save_upload(df: pd.DataFrame) -> str:
    key = uuid.uuid4().hex
    with open(UPLOAD_DIR / f"{key}.pkl", "wb") as f:
        pickle.dump(df, f)
    _remember(key, df)
    return key


def _remember(key: str, df: pd.DataFrame) -> None:
    _CACHE[key] = df
    _CACHE.move_to_end(key)
    while len(_CACHE) > 3:  # the free host has 512 MB of memory
        _CACHE.popitem(last=False)


def get_df(meta: dict | None) -> pd.DataFrame:
    key = (meta or {}).get("key", "default")
    if key == "default":
        return DEFAULT_DF
    if key in _CACHE:
        return _CACHE[key]
    path = UPLOAD_DIR / f"{key}.pkl"
    if path.exists() and path.parent == UPLOAD_DIR and key.isalnum():
        with open(path, "rb") as f:
            df = pickle.load(f)
        _remember(key, df)
        return df
    return DEFAULT_DF


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def fmt_usd(v: float) -> str:
    v = float(v)
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(v) >= div:
            return f"${v / div:,.1f}".removesuffix(".0") + suf
    return f"${v:,.0f}"


def fmt(v: float, metric: str) -> str:
    return fmt_usd(v) if metric == "total_damage_usd" else f"{v:,.0f}"


def view(df: pd.DataFrame, years, sel: dict, skip: tuple = ()) -> pd.DataFrame:
    """Rows inside the year range and the current selection (minus the dimensions in skip)."""
    sel = sel or EMPTY_SEL
    d = df[(df["year"] >= years[0]) & (df["year"] <= years[1])]
    if sel.get("state") and "state" not in skip:
        d = d[d["state_abbr"] == sel["state"]]
    if sel.get("hazard") and "hazard" not in skip:
        d = d[d["hazard_group"] == sel["hazard"]]
    if sel.get("month") and "month" not in skip:
        d = d[d["month"] == sel["month"]]
    return d


def scope_text(sel: dict, years, skip: tuple = ()) -> str:
    parts = []
    if sel.get("state") and "state" not in skip:
        parts.append(ABBR_TO_STATE.get(sel["state"], sel["state"]))
    if sel.get("hazard") and "hazard" not in skip:
        parts.append(sel["hazard"])
    if sel.get("month") and "month" not in skip:
        parts.append(MONTHS_LONG[sel["month"] - 1])
    parts.append(f"{years[0]}–{years[1]}" if years[0] != years[1] else str(years[0]))
    return " · ".join(parts)


def base_layout(fig: go.Figure, height: int = 400, **kw) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE, font=dict(family=FONT, size=12, color=INK_2),
        hoverlabel=dict(bgcolor=SURFACE, bordercolor="#d9d9d6", font=dict(family=FONT, color=INK)),
        showlegend=False, **kw)
    return fig


def empty_fig(msg: str, height: int = 400) -> go.Figure:
    fig = base_layout(go.Figure(), height)
    fig.add_annotation(text=msg, showarrow=False, font=dict(size=14, color=INK_2))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def nice_ticks(vmax: float, n: int = 5) -> list[float]:
    """About n round tick values from 0 to vmax (1, 2, 2.5 or 5 times a power of ten)."""
    if not vmax or vmax <= 0:
        return [0]
    raw = vmax / n
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    return [i * step for i in range(int(vmax // step) + 2)]


def log_ticks(lo: float, hi: float, money: bool):
    lo_e, hi_e = math.floor(math.log10(max(lo, 1))), math.ceil(math.log10(max(hi, 1)))
    vals = list(range(lo_e, hi_e + 1))
    return vals, [fmt_usd(10 ** v) if money else f"{10 ** v:,.0f}" for v in vals]


# --------------------------------------------------------------------------- #
# Layout
# --------------------------------------------------------------------------- #
def card(title_id, subtitle, body, extra=None):
    return html.Section(className="card", children=[
        html.H2(id=title_id, className="takeaway"),
        html.P(subtitle, className="subtitle"),
        extra if extra is not None else html.Div(),
        body,
    ])


GRAPH_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d"]}

app = Dash(__name__, title="Storm Impact Explorer")
server = app.server

app.layout = html.Div(className="page", children=[
    dcc.Store(id="dataset", data=DEFAULT_META),
    dcc.Store(id="selection", data=EMPTY_SEL),
    dcc.Download(id="download"),

    html.Header(className="header", children=[
        html.Div([
            html.H1("Storm Impact Explorer"),
            html.P("Where, when and which severe-weather hazards hurt U.S. states — built for state "
                   "emergency-management directors deciding where to pre-position crews, which hazards "
                   "to budget for, and which months to staff up.", className="lede"),
        ]),
        html.P(["Ashvin Sharma · Nikunj Kantaria · Sahaj Singh", html.Br(),
                "NJIT Data Visualization · Data: NOAA Storm Events Database (public domain)"],
               className="byline"),
    ]),

    # ---- controls: one row above the charts ----
    html.Div(className="controls", children=[
        html.Div(className="control upload-control", children=[
            html.Label("Data file"),
            dcc.Upload(id="upload", multiple=True, accept=".csv,.gz", className="upload",
                       children=html.Div(["Drop a CSV here or ", html.U("choose a file")])),
            dcc.Loading(html.Div(id="upload-status", className="status", children=html.Span(
                f"Using the bundled file: {DEFAULT_META['name']} ({DEFAULT_META['rows']:,} events).",
                className="ok")), type="dot", color=RAMP[3]),
            html.Div(className="link-row", children=[
                html.Button("Use the bundled 2016–2025 data", id="use-default", className="linkish"),
                html.Button("Download it (to test the upload)", id="download-btn", className="linkish"),
            ]),
        ]),
        html.Div(className="control", children=[
            html.Label("Impact metric", htmlFor="metric"),
            dcc.RadioItems(id="metric", value="total_damage_usd", inline=True, className="segmented",
                           options=[{"label": "Damage", "value": "total_damage_usd"},
                                    {"label": "Deaths", "value": "deaths"},
                                    {"label": "Injuries", "value": "injuries"},
                                    {"label": "Events", "value": "events"}]),
        ]),
        html.Div(className="control years-control", children=[
            html.Label("Years", htmlFor="years"),
            dcc.RangeSlider(id="years", min=2016, max=2025, step=1, value=[2016, 2025],
                            marks={y: str(y) for y in range(2016, 2026)}, allowCross=False,
                            allow_direct_input=False, updatemode="mouseup"),
        ]),
    ]),

    # ---- hazard legend (shared by every chart) + active filters ----
    html.Div(className="legend-row", children=[
        html.Span("Hazard groups (click to filter):", className="legend-label"),
        *[html.Button([html.Span(className="swatch", style={"background": c}), hz],
                      id={"type": "hz-btn", "index": hz}, className="hz-btn")
          for hz, c in sd.HAZARD_COLORS.items()],
    ]),
    html.Div(className="filter-row", children=[
        html.Span("Filters:", className="legend-label"),
        html.Button(id="chip-state", className="chip", style={"display": "none"}),
        html.Button(id="chip-hazard", className="chip", style={"display": "none"}),
        html.Button(id="chip-month", className="chip", style={"display": "none"}),
        html.Span(id="no-filter", children="none — click a state, bar, dot or clock cell",
                  className="hint"),
        html.Button("Reset all", id="reset", className="linkish reset"),
    ]),

    # ---- headline numbers + one-sentence story ----
    html.Div(id="kpis", className="kpis"),
    html.P(id="story", className="story"),

    # ---- the four charts ----
    html.Main(className="grid", children=[
        card("map-title", "Shade = the selected metric per state (log scale). Click a state to filter "
                          "the other charts.",
             dcc.Graph(id="map", config=GRAPH_CONFIG)),
        card("trend-title", "Stacked bars = the metric per year, split by hazard group. Click a bar "
                            "segment to focus on that hazard.",
             dcc.Graph(id="trend", config=GRAPH_CONFIG)),
        card("scatter-title", "One dot per NOAA event type: damage (across) vs. deaths (up), both on "
                              "log scales; dot size = number of events. Click a dot to focus on its hazard.",
             dcc.Graph(id="scatter", config=GRAPH_CONFIG)),
        card("clock-title", "Custom D3 chart: months run clockwise, one ring per hazard group. Click a "
                            "cell, a ring name or a month to filter.",
             HazardClock(id="clock", hazards=sd.HAZARD_ORDER, shortLabels=SHORT_LABELS,
                         colors=sd.HAZARD_COLORS, size=480),
             extra=dcc.RadioItems(id="clock-scale", value="share", inline=True, className="segmented small",
                                  options=[{"label": "Seasonal shape (share of each hazard's year)",
                                            "value": "share"},
                                           {"label": "Absolute amount", "value": "absolute"}])),
    ]),

    # ---- table view (the numbers behind the charts) ----
    html.Section(className="card table-card", children=[
        html.H2(id="table-title", className="takeaway"),
        html.P("The individual events behind the current view, ranked by the selected metric.",
               className="subtitle"),
        html.Div(id="table"),
    ]),

    html.Footer(className="footer", children=[
        html.P(["Data: NOAA National Centers for Environmental Information, Storm Events Database "
                "(public domain), 2016–2025 details files. Significant events only: at least $25,000 of "
                "property + crop damage, or at least one death or injury (direct + indirect). Damage "
                "figures are NOAA estimates in nominal dollars. ",
                html.A("Code and data on GitHub", href="https://github.com/techy-Nik/storm-impact-explorer",
                       target="_blank")]),
    ]),
])


# --------------------------------------------------------------------------- #
# Callbacks: data loading
# --------------------------------------------------------------------------- #
@callback(Output("dataset", "data"), Output("upload-status", "children"),
          Input("upload", "contents"), Input("use-default", "n_clicks"),
          State("upload", "filename"), prevent_initial_call=True)
def load_data(contents, _default_clicks, filenames):
    """Upload: parse the file(s) into the tidy schema, keep them on the server, return a key."""
    if ctx.triggered_id == "use-default":
        return DEFAULT_META, html.Span(f"Using the bundled file ({DEFAULT_META['rows']:,} events).",
                                       className="ok")
    if not contents:
        raise PreventUpdate
    try:
        df, msg = sd.load_upload(contents, filenames)
    except sd.SchemaError as exc:
        return no_update, html.Span(["⚠ ", str(exc)], className="error")
    if df.empty:
        return no_update, html.Span("⚠ The file loaded, but no significant storm events were found.",
                                    className="error")
    key = save_upload(df)
    name = ", ".join(filenames)
    return ({"key": key, "name": name, "rows": len(df)},
            html.Span(f"✓ {name}: {msg}", className="ok"))


@callback(Output("download", "data"), Input("download-btn", "n_clicks"), prevent_initial_call=True)
def download_default(_):
    return dcc.send_file(str(DEFAULT_FILE))


@callback(Output("years", "min"), Output("years", "max"), Output("years", "value"),
          Output("years", "marks"), Input("dataset", "data"))
def year_range(meta):
    """Fit the year slider to the uploaded file."""
    df = get_df(meta)
    lo, hi = int(df["year"].min()), int(df["year"].max())
    return lo, hi, [lo, hi], {y: str(y) for y in range(lo, hi + 1)}


# --------------------------------------------------------------------------- #
# Callbacks: selection (cross-filtering between charts)
# --------------------------------------------------------------------------- #
@callback(Output("selection", "data"),
          Output("map", "clickData"), Output("trend", "clickData"), Output("scatter", "clickData"),
          Input("map", "clickData"), Input("trend", "clickData"), Input("scatter", "clickData"),
          Input("clock", "clickData"), Input({"type": "hz-btn", "index": ALL}, "n_clicks"),
          Input("chip-state", "n_clicks"), Input("chip-hazard", "n_clicks"),
          Input("chip-month", "n_clicks"), Input("reset", "n_clicks"), Input("dataset", "data"),
          State("selection", "data"), prevent_initial_call=True)
def update_selection(map_click, trend_click, scatter_click, clock_click, _hz, _c1, _c2, _c3,
                     _reset, _meta, sel):
    """Any click in any chart updates one shared selection {state, hazard, month}.

    Clicking the same thing again clears it. The Plotly clickData is reset to None so a
    second click on the same mark still fires.
    """
    sel = dict(sel or EMPTY_SEL)
    trig = ctx.triggered_id
    clear = (None, None, None)

    def toggle(key, value):
        sel[key] = None if sel.get(key) == value else value

    if trig in ("reset", "dataset"):
        return dict(EMPTY_SEL), *clear
    if trig == "chip-state":
        sel["state"] = None
    elif trig == "chip-hazard":
        sel["hazard"] = None
    elif trig == "chip-month":
        sel["month"] = None
    elif trig == "map" and map_click:
        toggle("state", map_click["points"][0]["location"])
    elif trig == "trend" and trend_click:
        toggle("hazard", trend_click["points"][0]["customdata"])
    elif trig == "scatter" and scatter_click:
        toggle("hazard", scatter_click["points"][0]["customdata"][0])
    elif trig == "clock" and clock_click:
        hz, m = clock_click.get("hazard"), clock_click.get("month")
        if hz and m:
            if sel.get("hazard") == hz and sel.get("month") == m:
                sel["hazard"] = sel["month"] = None
            else:
                sel["hazard"], sel["month"] = hz, m
        elif hz:
            toggle("hazard", hz)
        elif m:
            toggle("month", m)
    elif isinstance(trig, dict) and trig.get("type") == "hz-btn":
        if not any(_hz):
            raise PreventUpdate
        toggle("hazard", trig["index"])
    else:
        raise PreventUpdate
    return sel, *clear


@callback(Output("chip-state", "children"), Output("chip-state", "style"),
          Output("chip-hazard", "children"), Output("chip-hazard", "style"),
          Output("chip-month", "children"), Output("chip-month", "style"),
          Output("no-filter", "style"), Output({"type": "hz-btn", "index": ALL}, "className"),
          Input("selection", "data"))
def show_filters(sel):
    sel = sel or EMPTY_SEL
    show, hide = {}, {"display": "none"}
    st, hz, m = sel.get("state"), sel.get("hazard"), sel.get("month")
    return (f"State: {ABBR_TO_STATE.get(st, st)}  ✕" if st else "", show if st else hide,
            f"Hazard: {hz}  ✕" if hz else "", show if hz else hide,
            f"Month: {MONTHS_LONG[m - 1]}  ✕" if m else "", show if m else hide,
            hide if (st or hz or m) else show,
            ["hz-btn active" if h == hz else ("hz-btn dim" if hz else "hz-btn") for h in sd.HAZARD_ORDER])


# --------------------------------------------------------------------------- #
# Callbacks: headline numbers, story, table
# --------------------------------------------------------------------------- #
@callback(Output("kpis", "children"), Output("story", "children"),
          Output("table-title", "children"), Output("table", "children"),
          Input("dataset", "data"), Input("metric", "value"), Input("years", "value"),
          Input("selection", "data"))
def update_summary(meta, metric, years, sel):
    df = get_df(meta)
    d = view(df, years, sel)
    tiles = [("Significant events", f"{len(d):,}"), ("Damage", fmt_usd(d["total_damage_usd"].sum())),
             ("Deaths", f"{int(d['deaths'].sum()):,}"), ("Injuries", f"{int(d['injuries'].sum()):,}")]
    kpis = [html.Div(className="kpi", children=[html.Span(lbl, className="kpi-label"),
                                                html.Span(val, className="kpi-value")])
            for lbl, val in tiles]
    scope = scope_text(sel or EMPTY_SEL, years)
    if d.empty:
        return kpis, f"No significant events match {scope}.", "No events in this view", None

    worst_hz = d.assign(_v=sd.metric_series(d, metric)).groupby("hazard_group")["_v"].sum().idxmax()
    story = (f"{scope}: {len(d):,} significant events caused {fmt_usd(d['total_damage_usd'].sum())} "
             f"in damage, {int(d['deaths'].sum()):,} deaths and {int(d['injuries'].sum()):,} injuries. "
             f"{worst_hz} accounts for the most {METRIC_WORD[metric]}.")

    rank_col = "total_damage_usd" if metric == "events" else metric
    top = d.sort_values([rank_col, "total_damage_usd"], ascending=False).head(10)
    header = html.Tr([html.Th(h) for h in ["Date", "State", "County / zone", "Event type",
                                            "Damage", "Deaths", "Injuries"]])
    rows = [html.Tr([html.Td(r.begin_date), html.Td(r.state), html.Td(r.county_zone),
                     html.Td(r.event_type), html.Td(fmt_usd(r.total_damage_usd), className="num"),
                     html.Td(f"{r.deaths:,}", className="num"), html.Td(f"{r.injuries:,}", className="num")])
            for r in top.itertuples()]
    title = f"The 10 events with the most {METRIC_WORD[rank_col]} in {scope}"
    return kpis, story, title, html.Table([html.Thead(header), html.Tbody(rows)], className="events")


# --------------------------------------------------------------------------- #
# Chart 1: state map
# --------------------------------------------------------------------------- #
@callback(Output("map", "figure"), Output("map-title", "children"),
          Input("dataset", "data"), Input("metric", "value"), Input("years", "value"),
          Input("selection", "data"))
def update_map(meta, metric, years, sel):
    sel = sel or EMPTY_SEL
    d = view(get_df(meta), years, sel, skip=("state",))
    g = sd.by_state(d)
    g["value"] = g[metric]
    g = g[g["value"] > 0].sort_values("value", ascending=False).reset_index(drop=True)
    g["rank"] = np.arange(1, len(g) + 1)
    scope = scope_text(sel, years, skip=("state",))

    fig = go.Figure()
    all_states = list(ABBR_TO_STATE)
    fig.add_trace(go.Choropleth(  # base layer: every state, "none" gray
        locations=all_states, z=[0] * len(all_states), locationmode="USA-states",
        colorscale=[[0, EMPTY], [1, EMPTY]], showscale=False, marker_line_color=SURFACE,
        marker_line_width=0.8, hovertemplate="%{text}<br>No significant events<extra></extra>",
        text=[ABBR_TO_STATE[s] for s in all_states]))
    if g.empty:
        title = f"No {METRIC_WORD[metric]} recorded for {scope}"
    else:
        z = np.log10(g["value"].clip(lower=1))
        tickvals, ticktext = log_ticks(g["value"].min(), g["value"].max(), metric == "total_damage_usd")
        fig.add_trace(go.Choropleth(
            locations=g["state_abbr"], z=z, locationmode="USA-states", colorscale=COLORSCALE,
            zmin=min(tickvals), zmax=max(tickvals), marker_line_color=SURFACE, marker_line_width=0.8,
            customdata=np.stack([g["state"], [fmt(v, metric) for v in g["value"]], g["rank"]], axis=-1),
            hovertemplate=(f"<b>%{{customdata[0]}}</b><br>{sd.METRICS[metric]}: %{{customdata[1]}}"
                           f"<br>Rank %{{customdata[2]}} of {len(g)}<extra></extra>"),
            colorbar=dict(title=dict(text=sd.METRICS[metric], font=dict(size=11)), tickvals=tickvals,
                          ticktext=ticktext, thickness=10, len=0.7, outlinewidth=0,
                          tickfont=dict(size=10, color=INK_2))))
        top = g.iloc[0]
        share = top["value"] / g["value"].sum()
        title = (f"{top['state']} has the most {METRIC_WORD[metric]}: {fmt(top['value'], metric)} "
                 f"({share:.0%} of the total, {scope})")
        if sel.get("state"):
            row = g[g["state_abbr"] == sel["state"]]
            name = ABBR_TO_STATE.get(sel["state"], sel["state"])
            title = (f"{name} ranks #{int(row['rank'].iloc[0])} of {len(g)} for {METRIC_WORD[metric]}: "
                     f"{fmt(row['value'].iloc[0], metric)} ({scope})" if not row.empty else
                     f"{name} has no recorded {METRIC_WORD[metric]} ({scope})")
    if sel.get("state"):  # outline the selected state
        fig.add_trace(go.Choropleth(
            locations=[sel["state"]], z=[1], locationmode="USA-states", showscale=False,
            colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]], marker_line_color=INK,
            marker_line_width=2.5, hoverinfo="skip"))
    fig.update_geos(scope="usa", bgcolor=SURFACE, showlakes=False, showframe=False)
    base_layout(fig, 400, dragmode=False)
    return fig, title


# --------------------------------------------------------------------------- #
# Chart 2: yearly trend by hazard
# --------------------------------------------------------------------------- #
@callback(Output("trend", "figure"), Output("trend-title", "children"),
          Input("dataset", "data"), Input("metric", "value"), Input("years", "value"),
          Input("selection", "data"))
def update_trend(meta, metric, years, sel):
    sel = sel or EMPTY_SEL
    d = view(get_df(meta), years, sel, skip=("hazard",))
    if d.empty:
        return empty_fig("No events for this selection"), "No events for this selection"
    t = sd.by_year_hazard(d, metric)
    hz_sel = sel.get("hazard")
    all_years = list(range(years[0], years[1] + 1))

    fig = go.Figure()
    for hz in sd.HAZARD_ORDER:
        sub = t[t["hazard_group"] == hz].set_index("year")["value"].reindex(all_years, fill_value=0)
        fig.add_trace(go.Bar(
            x=all_years, y=sub.values, name=hz, marker_color=sd.HAZARD_COLORS[hz],
            marker_line_color=SURFACE, marker_line_width=1,
            opacity=1 if (not hz_sel or hz == hz_sel) else 0.22, customdata=[hz] * len(all_years),
            text=[fmt(v, metric) for v in sub.values], textposition="none",
            hovertemplate=f"<b>%{{x}} · {hz}</b><br>{sd.METRICS[metric]}: %{{text}}<extra></extra>"))

    focus = t[t["hazard_group"] == hz_sel] if hz_sel else t
    yearly = focus.groupby("year")["value"].sum().reindex(all_years, fill_value=0)
    scope = scope_text(sel, years, skip=("hazard",))
    who = f"{hz_sel} {METRIC_WORD[metric]}" if hz_sel else METRIC_WORD[metric].capitalize()
    if yearly.sum() == 0:
        title = f"No {METRIC_WORD[metric]} recorded for {hz_sel or 'this selection'} ({scope})"
    else:
        peak_year = int(yearly.idxmax())
        med = float(np.median(yearly.values))
        ratio = f", {yearly.max() / med:.1f}× the median year" if med > 0 and len(yearly) > 2 else ""
        lead = ""
        if not hz_sel:
            in_peak = t[t["year"] == peak_year].set_index("hazard_group")["value"]
            lead = f", led by {in_peak.idxmax()}"
        title = f"{who} peaked in {peak_year} at {fmt(yearly.max(), metric)}{ratio}{lead} ({scope})"

    base_layout(fig, 400, barmode="stack", bargap=0.25)
    fig.update_xaxes(tickmode="linear", dtick=1, showgrid=False, linecolor="#cfcfcb", ticks="")
    stacked_max = t.groupby("year")["value"].sum().max()
    tickvals = nice_ticks(stacked_max)
    fig.update_yaxes(title=sd.METRICS[metric], gridcolor=GRID, zeroline=False, tickvals=tickvals,
                     ticktext=[fmt(v, metric) if metric == "total_damage_usd" else f"{v:,.0f}"
                               for v in tickvals])
    return fig, title


# --------------------------------------------------------------------------- #
# Chart 3: kill vs. destroy scatter
# --------------------------------------------------------------------------- #
X_FLOOR, Y_FLOOR = 10_000, 0.5  # zeros are drawn on the axis floor of the log scales
PLOT_W, PLOT_H = 500, 320          # approximate plot-area size in px, used only for label placement


def place_labels(labeled: pd.DataFrame, everything: pd.DataFrame, xr, yr, size_ref) -> list[dict]:
    """Greedy direct labels for a few dots: try offsets around each dot, keep the first one that
    stays inside the plot and doesn't cover another label or dot."""
    def to_px(x, y):
        return ((math.log10(x) - xr[0]) / (xr[1] - xr[0]) * PLOT_W,
                (1 - (math.log10(y) - yr[0]) / (yr[1] - yr[0])) * PLOT_H)

    dots = [(*to_px(r.x, r.y), max(5, math.sqrt(r.events / size_ref)) / 2) for r in everything.itertuples()]
    boxes, out = [], []
    for r in labeled.sort_values("total_damage_usd", ascending=False).itertuples():
        px, py = to_px(r.x, r.y)
        rad = max(5, math.sqrt(r.events / size_ref)) / 2
        w, h = 6.4 * len(r.event_type) + 6, 15
        cands = [(0, -(rad + 14)), (0, rad + 14), (-(w / 2 + rad + 6), 0), (w / 2 + rad + 6, 0),
                 (-(w / 2 + rad), -(rad + 12)), (w / 2 + rad, -(rad + 12)),
                 (-(w / 2 + rad), rad + 12), (w / 2 + rad, rad + 12), (0, -(rad + 34)), (0, rad + 34)]

        def cost(dx, dy):
            cx, cy = px + dx, py + dy
            x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
            c = 0.0
            if x0 < 0 or x1 > PLOT_W or y0 < 0 or y1 > PLOT_H:
                c += 1000
            for bx0, bx1, by0, by1 in boxes:
                c += max(0, min(x1, bx1) - max(x0, bx0)) * max(0, min(y1, by1) - max(y0, by0))
            for dx_, dy_, dr in dots:
                if x0 - dr < dx_ < x1 + dr and y0 - dr < dy_ < y1 + dr:
                    c += 40
            return c

        dx, dy = min(cands, key=lambda d: cost(*d))
        boxes.append((px + dx - w / 2, px + dx + w / 2, py + dy - h / 2, py + dy + h / 2))
        out.append(dict(x=math.log10(r.x), y=math.log10(r.y), text=r.event_type, ax=dx, ay=dy,
                        showarrow=True, arrowhead=0, arrowwidth=1, arrowcolor="#9a9a96",
                        standoff=rad, font=dict(size=11, color=INK), xref="x", yref="y"))
    return out


@callback(Output("scatter", "figure"), Output("scatter-title", "children"),
          Input("dataset", "data"), Input("years", "value"), Input("selection", "data"))
def update_scatter(meta, years, sel):
    sel = sel or EMPTY_SEL
    d = view(get_df(meta), years, sel, skip=("hazard",))
    if d.empty:
        return empty_fig("No events for this selection"), "No events for this selection"
    e = sd.by_event_type(d)
    e["x"] = e["total_damage_usd"].clip(lower=X_FLOOR)
    e["y"] = e["deaths"].astype(float).clip(lower=Y_FLOOR)
    hz_sel = sel.get("hazard")

    # Direct labels only for the extremes: top 3 killers and top 3 destroyers
    label_types = set(e.nlargest(3, "deaths")["event_type"]) | set(e.nlargest(3, "total_damage_usd")["event_type"])
    if hz_sel:
        label_types = set(e[e["hazard_group"] == hz_sel].nlargest(4, "total_damage_usd")["event_type"])
    size_ref = 2.0 * e["events"].max() / (38 ** 2)

    fig = go.Figure()
    for hz in sd.HAZARD_ORDER:
        sub = e[e["hazard_group"] == hz]
        if sub.empty:
            continue
        on = not hz_sel or hz == hz_sel
        fig.add_trace(go.Scatter(
            x=sub["x"], y=sub["y"], mode="markers", name=hz,
            marker=dict(size=sub["events"], sizemode="area", sizeref=size_ref, sizemin=5,
                        color=sd.HAZARD_COLORS[hz], opacity=0.9 if on else 0.15,
                        line=dict(color=SURFACE, width=1.5)),
            customdata=np.stack([[hz] * len(sub), sub["event_type"],
                                 [fmt_usd(v) for v in sub["total_damage_usd"]], sub["deaths"],
                                 sub["injuries"], sub["events"]], axis=-1),
            hovertemplate=("<b>%{customdata[1]}</b> (%{customdata[0]})<br>Damage: %{customdata[2]}"
                           "<br>Deaths: %{customdata[3]:,}<br>Injuries: %{customdata[4]:,}"
                           "<br>Events: %{customdata[5]:,}<extra></extra>")))

    xv, xt = log_ticks(X_FLOOR * 10, e["x"].max(), money=True)
    yv, yt = log_ticks(1, e["y"].max(), money=False)
    fig.update_xaxes(type="log", title="Property + crop damage (log scale)", gridcolor=GRID,
                     tickvals=[X_FLOOR] + [10 ** v for v in xv], ticktext=["$0"] + xt, zeroline=False,
                     range=[math.log10(X_FLOOR) - 0.25, max(xv) + 0.15])
    fig.update_yaxes(type="log", title="Deaths (log scale)", gridcolor=GRID,
                     tickvals=[Y_FLOOR] + [10 ** v for v in yv], ticktext=["0"] + yt, zeroline=False,
                     range=[math.log10(Y_FLOOR) - 0.2, max(yv) + 0.2])
    base_layout(fig, 400)
    fig.update_layout(margin=dict(l=8, r=16, t=16, b=8))
    xr = (math.log10(X_FLOOR) - 0.25, max(xv) + 0.15)
    yr = (math.log10(Y_FLOOR) - 0.2, max(yv) + 0.2)
    for a in place_labels(e[e["event_type"].isin(label_types)], e, xr, yr, size_ref):
        fig.add_annotation(**a)

    pool = e[e["hazard_group"] == hz_sel] if hz_sel else e
    killer = pool.loc[pool["deaths"].idxmax()]
    destroyer = pool.loc[pool["total_damage_usd"].idxmax()]
    scope = scope_text(sel, years, skip=("hazard",))
    if killer["event_type"] == destroyer["event_type"]:
        title = (f"{killer['event_type']} both kills the most ({int(killer['deaths']):,} deaths) and "
                 f"destroys the most ({fmt_usd(destroyer['total_damage_usd'])}) ({scope})")
    else:
        title = (f"{killer['event_type']} kills the most ({int(killer['deaths']):,} deaths); "
                 f"{destroyer['event_type']} destroys the most ({fmt_usd(destroyer['total_damage_usd'])}) "
                 f"({scope})")
    return fig, title


# --------------------------------------------------------------------------- #
# Chart 4: hazard clock (custom React + D3 component)
# --------------------------------------------------------------------------- #
@callback(Output("clock", "data"), Output("clock", "scale"), Output("clock", "metricLabel"),
          Output("clock", "valueFormat"), Output("clock", "selectedHazard"),
          Output("clock", "selectedMonth"), Output("clock-title", "children"),
          Input("dataset", "data"), Input("metric", "value"), Input("years", "value"),
          Input("selection", "data"), Input("clock-scale", "value"))
def update_clock(meta, metric, years, sel, scale):
    sel = sel or EMPTY_SEL
    d = view(get_df(meta), years, sel, skip=("hazard", "month"))
    cells = sd.clock_cells(d, metric)
    grid = pd.DataFrame(cells)
    scope = scope_text(sel, years, skip=("hazard", "month"))
    totals = grid.groupby("hazard")["value"].sum()
    hz_sel = sel.get("hazard")

    if totals.sum() == 0:
        title = f"No {METRIC_WORD[metric]} recorded for {scope}"
    elif hz_sel:
        row = grid[grid["hazard"] == hz_sel]
        if row["value"].sum() == 0:
            title = f"No {hz_sel} {METRIC_WORD[metric]} recorded ({scope})"
        else:
            peak = row.loc[row["value"].idxmax()]
            share = peak["value"] / row["value"].sum()
            title = (f"{hz_sel} peaks in {MONTHS_LONG[int(peak['month']) - 1]}: {share:.0%} of its "
                     f"yearly {METRIC_WORD[metric]} ({scope})")
    else:
        top3 = totals[totals > 0].sort_values(ascending=False).head(3).index
        peaks = [f"{h} in {MONTHS_LONG[int(grid[grid['hazard'] == h].set_index('month')['value'].idxmax()) - 1]}"
                 for h in top3]
        title = "Each hazard has its season: " + ", ".join(peaks) + f" ({scope})"
    return (cells, scale, sd.METRICS[metric], "usd" if metric == "total_damage_usd" else "number",
            hz_sel, sel.get("month"), title)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8050))
    app.run(debug=os.environ.get("DASH_DEBUG") == "1", host="127.0.0.1" if port == 8050 else "0.0.0.0",
            port=port)
