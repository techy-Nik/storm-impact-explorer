"""Generate the Milestone-1 Tableau draft workbook (Storm_Impact_Draft.twbx).

Run from the project root:  python tableau/build_twbx.py
Open the result in Tableau Public Desktop, then File > Save to Tableau Public As...
"""
import uuid
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "storm_events_2016_2025.csv"
OUT = ROOT / "tableau" / "Storm_Impact_Draft.twbx"
TWB_NAME = "Storm_Impact_Draft.twb"

DS = "federated.0s7rm1mp4ctd2a9f1y8hz3e6k0wq"
CONN = "textscan.1qh4z8e3v7b0n5c2k9m6x1r4t7yd"
OBJ = "storm_events_2016_2025.csv_4F1D2C8B9A7E4E6B8C1D0F2A3B4C5D6E"
P = "[Parameters].[Parameter 1]"

# CSV schema: (name, datatype, role, type, caption)
COLUMNS = [
    ("event_id", "integer", "dimension", "ordinal", "Event ID"),
    ("begin_date", "date", "dimension", "ordinal", "Begin Date"),
    ("year", "integer", "dimension", "ordinal", "Year"),
    ("month", "integer", "dimension", "ordinal", "Month"),
    ("season", "string", "dimension", "nominal", "Season"),
    ("state", "string", "dimension", "nominal", "State"),
    ("state_abbr", "string", "dimension", "nominal", "State Abbr"),
    ("region", "string", "dimension", "nominal", "Region"),
    ("county_zone", "string", "dimension", "nominal", "County / Zone"),
    ("event_type", "string", "dimension", "nominal", "Event Type"),
    ("hazard_group", "string", "dimension", "nominal", "Hazard Group"),
    ("deaths", "integer", "measure", "quantitative", "Deaths"),
    ("injuries", "integer", "measure", "quantitative", "Injuries"),
    ("property_damage_usd", "real", "measure", "quantitative", "Property Damage (USD)"),
    ("crop_damage_usd", "real", "measure", "quantitative", "Crop Damage (USD)"),
    ("total_damage_usd", "real", "measure", "quantitative", "Total Damage (USD)"),
    ("duration_hours", "real", "measure", "quantitative", "Duration (hours)"),
    ("tor_ef_scale", "string", "dimension", "nominal", "Tornado EF Scale"),
    ("source", "string", "dimension", "nominal", "Report Source"),
    ("begin_lat", "real", "measure", "quantitative", "Begin Lat"),
    ("begin_lon", "real", "measure", "quantitative", "Begin Lon"),
]
COLDEF = {c[0]: c for c in COLUMNS}
SEMANTIC = {"state": "[State].[Name]", "begin_lat": "[Geographical].[Latitude]",
            "begin_lon": "[Geographical].[Longitude]"}

HAZARD_COLORS = {
    "Flood": "#2a78d6", "Heat & Drought": "#eb6834", "Tropical & Coastal": "#1baf7a",
    "Hail": "#eda100", "Tornado": "#e87ba4", "Thunderstorm & Wind": "#008300",
    "Winter & Cold": "#6250d6", "Wildfire": "#e34948", "Other": "#a9a8a2",
}
BLUE_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#2a78d6", "#1c5cab", "#104281", "#0d366b"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Calculated fields: (internal name, caption, datatype, role, formula)
CALCS = {
    "impact": ("Calculation_1000000000000001", "Impact", "real", "measure",
               f'CASE {P}\nWHEN "Damage (USD)" THEN [total_damage_usd]\n'
               f'WHEN "Deaths" THEN [deaths]\nWHEN "Injuries" THEN [injuries]\nELSE 1\nEND'),
    "share": ("Calculation_1000000000000002", "Share of Hazard's Year", "real", "measure",
              "SUM([Calculation_1000000000000001]) / "
              "MIN({ EXCLUDE [month] : SUM([Calculation_1000000000000001]) })"),
    "dmg_plot": ("Calculation_1000000000000003", "Damage $M (log axis)", "real", "measure",
                 "IF SUM([total_damage_usd]) < 10000 THEN 0.01 ELSE SUM([total_damage_usd]) / 1000000 END"),
    "deaths_plot": ("Calculation_1000000000000004", "Deaths (log axis)", "real", "measure",
                    "IF SUM([deaths]) < 1 THEN 0.5 ELSE SUM([deaths]) END"),
}


def a(v) -> str:
    """XML attribute value (quoted)."""
    return quoteattr(str(v))


def sid() -> str:
    return "{" + str(uuid.uuid4()).upper() + "}"


def f(name: str) -> str:
    return f"[{DS}].[{name}]"


# ---------------------------------------------------------------- datasource
def param_datasource() -> str:
    members = "".join(f"<member value={a(chr(34) + m + chr(34))} />"
                      for m in ["Damage (USD)", "Deaths", "Injuries", "Events"])
    return (
        "<datasource hasconnection='false' inline='true' name='Parameters' version='18.1'>"
        "<aliases enabled='yes' />"
        "<column caption='Impact Metric' datatype='string' name='[Parameter 1]' "
        "param-domain-type='list' role='measure' type='nominal' value='&quot;Damage (USD)&quot;'>"
        "<calculation class='tableau' formula='&quot;Damage (USD)&quot;' />"
        f"<members>{members}</members></column></datasource>")


def relation_xml() -> str:
    cols = "".join(f"<column datatype={a(dt)} name={a(n)} ordinal='{i}' />"
                   for i, (n, dt, *_r) in enumerate(COLUMNS))
    return (f"<relation connection={a(CONN)} name='storm_events_2016_2025.csv' "
            "table='[storm_events_2016_2025#csv]' type='table'>"
            "<columns character-set='UTF-8' header='yes' locale='en_US' separator=','>"
            f"{cols}</columns></relation>")


def column_xml(name: str, with_aliases: bool = True) -> str:
    n, dt, role, typ, cap = COLDEF[name]
    sem = f" semantic-role={a(SEMANTIC[n])}" if n in SEMANTIC else ""
    agg = " aggregation='Sum'" if dt in ("integer", "real") and role == "dimension" else ""
    inner = ""
    if n == "month" and with_aliases:
        inner = "<aliases>" + "".join(
            f"<alias key='{i + 1}' value='{m}' />" for i, m in enumerate(MONTHS)) + "</aliases>"
    attrs = f"{agg} caption={a(cap)} datatype={a(dt)} name='[{n}]' role={a(role)}{sem} type={a(typ)}"
    return f"<column{attrs}>{inner}</column>" if inner else f"<column{attrs} />"


def calc_xml(key: str) -> str:
    name, cap, dt, role, formula = CALCS[key]
    return (f"<column caption={a(cap)} datatype={a(dt)} name='[{name}]' role={a(role)} "
            f"type='quantitative'><calculation class='tableau' formula={a(formula)} /></column>")


def main_datasource() -> str:
    color_maps = "".join(
        f"<map to={a(c)}><bucket>&quot;{escape(h)}&quot;</bucket></map>"
        for h, c in HAZARD_COLORS.items())
    return (
        f"<datasource caption='Storm Events 2016-2025' inline='true' name={a(DS)} version='18.1'>"
        "<connection class='federated'><named-connections>"
        f"<named-connection caption='storm_events_2016_2025' name={a(CONN)}>"
        "<connection class='textscan' directory='Data' filename='storm_events_2016_2025.csv' "
        "password='' server='' /></named-connection></named-connections>"
        f"{relation_xml()}</connection>"
        "<aliases enabled='yes' />"
        f"<column caption='storm_events_2016_2025.csv' datatype='table' "
        f"name='[__tableau_internal_object_id__].[{OBJ}]' role='measure' type='quantitative' />"
        + "".join(calc_xml(k) for k in CALCS)
        + "".join(column_xml(c[0]) for c in COLUMNS)
        + "<column-instance column='[hazard_group]' derivation='None' "
          "name='[none:hazard_group:nk]' pivot='key' type='nominal' />"
        + "<layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />"
        "<style><style-rule element='mark'>"
        f"<encoding attr='color' field='[none:hazard_group:nk]' type='palette'>{color_maps}</encoding>"
        "</style-rule></style>"
        "<semantic-values><semantic-value key='[Country].[Name]' value='&quot;United States&quot;' />"
        "</semantic-values>"
        f"<object-graph><objects><object caption='storm_events_2016_2025.csv' id={a(OBJ)}>"
        f"<properties context=''>{relation_xml()}</properties></object></objects></object-graph>"
        "</datasource>")


# ---------------------------------------------------------------- worksheets
def ci(col: str, deriv: str, typ: str, prefix: str, suffix: str) -> tuple[str, str]:
    """column-instance xml and its shelf reference."""
    name = f"[{prefix}:{col}:{suffix}]"
    return (f"<column-instance column='[{col}]' derivation={a(deriv)} name={a(name)} "
            f"pivot='key' type={a(typ)} />", f"[{DS}].{name}")


def deps(columns: list[str], calcs: list[str], instances: list[str], param: bool) -> str:
    out = ""
    if param:
        out += ("<datasource-dependencies datasource='Parameters'>"
                "<column caption='Impact Metric' datatype='string' name='[Parameter 1]' "
                "param-domain-type='list' role='measure' type='nominal' "
                "value='&quot;Damage (USD)&quot;'>"
                "<calculation class='tableau' formula='&quot;Damage (USD)&quot;' /></column>"
                "</datasource-dependencies>")
    out += (f"<datasource-dependencies datasource={a(DS)}>"
            + "".join(calc_xml(k) for k in calcs)
            + "".join(column_xml(c) for c in columns)
            + "".join(instances) + "</datasource-dependencies>")
    return out


def title_xml(main: str, sub: str) -> str:
    return ("<layout-options><title><formatted-text>"
            f"<run bold='true' fontsize='12'>{escape(main)}</run>"
            "<run>Æ&#10;</run>"
            f"<run fontcolor='#52514e' fontsize='9'>{escape(sub)}</run>"
            "</formatted-text></title></layout-options>")


def seq_color(field_ref: str) -> str:
    cols = "".join(f"<color>{c}</color>" for c in BLUE_RAMP)
    return (f"<encoding attr='color' field={a(field_ref)} type='custom-interpolated'>"
            "<color-palette custom='true' name='' type='ordered-sequential'>"
            f"{cols}</color-palette></encoding>")


def hazard_sort() -> str:
    buckets = "".join(f"<bucket>&quot;{escape(h)}&quot;</bucket>" for h in HAZARD_COLORS)
    return (f"<sort class='manual' column={a(f('none:hazard_group:nk'))} direction='ASC'>"
            f"<dictionary>{buckets}</dictionary></sort>")


def worksheet(name, title, sub, deps_xml, panes_xml, rows, cols, style="", extra_view="", sort=""):
    return (f"<worksheet name={a(name)}>{title_xml(title, sub)}<table><view>"
            f"<datasources><datasource caption='Storm Events 2016-2025' name={a(DS)} />"
            "<datasource name='Parameters' /></datasources>"
            f"{extra_view}{deps_xml}{sort}<aggregation value='true' /></view>"
            f"<style>{style}</style><panes>{panes_xml}</panes>"
            f"<rows>{rows}</rows><cols>{cols}</cols></table>"
            f"<simple-id uuid='{sid()}' /></worksheet>")


IMPACT = CALCS["impact"][0]
SHEET_MAP, SHEET_TREND, SHEET_SCATTER, SHEET_SEASON = (
    "Where", "Trend", "Kill vs Destroy", "Seasons")


def sheet_map() -> str:
    st_ci, st_ref = ci("state", "None", "nominal", "none", "nk")
    imp_ci, imp_ref = ci(IMPACT, "Sum", "quantitative", "sum", "qk")
    d = deps(["state"], ["impact"], [st_ci, imp_ci], True)
    pane = ("<pane selection-relaxation-option='selection-relaxation-allow'>"
            "<view><breakdown value='auto' /></view><mark class='Multipolygon' />"
            f"<encodings><color column={a(imp_ref)} /><lod column={a(st_ref)} />"
            f"<geometry column={a(f('Geometry (generated)'))} /></encodings></pane>")
    style = f"<style-rule element='mark'>{seq_color(imp_ref)}</style-rule>"
    return worksheet(
        SHEET_MAP, "Gulf states absorb most damage; Arizona's heat causes the most deaths",
        "Fill = selected Impact Metric per state, 2016-2025. Click a state to filter the dashboard.",
        d, pane, f("Latitude (generated)"), f("Longitude (generated)"), style,
        "<mapsources><mapsource name='Tableau' /></mapsources>")


def sheet_trend() -> str:
    yr_ci, yr_ref = ci("year", "None", "ordinal", "none", "ok")
    hz_ci, hz_ref = ci("hazard_group", "None", "nominal", "none", "nk")
    imp_ci, imp_ref = ci(IMPACT, "Sum", "quantitative", "sum", "qk")
    d = deps(["year", "hazard_group"], ["impact"], [yr_ci, hz_ci, imp_ci], True)
    pane = ("<pane selection-relaxation-option='selection-relaxation-allow'>"
            "<view><breakdown value='auto' /></view><mark class='Bar' />"
            f"<encodings><color column={a(hz_ref)} /></encodings></pane>")
    return worksheet(
        SHEET_TREND, "Damage spikes in big hurricane and flood years - there is no steady baseline",
        "Stacked bars = selected Impact Metric per year, colored by hazard group. 2025 damage still being revised by NOAA.",
        d, pane, imp_ref, yr_ref,
        "<style-rule element='axis'>"
        f"<format attr='title' class='0' field={a(imp_ref)} scope='rows' value='Selected metric' />"
        "</style-rule>", sort=hazard_sort())


def sheet_scatter() -> str:
    et_ci, et_ref = ci("event_type", "None", "nominal", "none", "nk")
    hz_ci, hz_ref = ci("hazard_group", "None", "nominal", "none", "nk")
    cnt_ci, cnt_ref = ci("event_id", "Count", "quantitative", "cnt", "qk")
    x_ci, x_ref = ci(CALCS["dmg_plot"][0], "User", "quantitative", "usr", "qk")
    y_ci, y_ref = ci(CALCS["deaths_plot"][0], "User", "quantitative", "usr", "qk")
    d = deps(["event_type", "hazard_group", "event_id", "total_damage_usd", "deaths"],
             ["dmg_plot", "deaths_plot"], [et_ci, hz_ci, cnt_ci, x_ci, y_ci], False)
    pane = ("<pane selection-relaxation-option='selection-relaxation-allow'>"
            "<view><breakdown value='auto' /></view><mark class='Circle' />"
            f"<encodings><color column={a(hz_ref)} /><size column={a(cnt_ref)} />"
            f"<text column={a(et_ref)} /></encodings>"
            "<style><style-rule element='mark'><format attr='mark-labels-show' value='true' />"
            "<format attr='mark-labels-cull' value='true' /></style-rule></style></pane>")
    style = (
        "<style-rule element='axis'>"
        f"<encoding attr='space' class='0' field={a(x_ref)} field-type='quantitative' "
        "scale='log' scope='cols' type='space' />"
        f"<encoding attr='space' class='0' field={a(y_ref)} field-type='quantitative' "
        "scale='log' scope='rows' type='space' />"
        f"<format attr='title' class='0' field={a(x_ref)} scope='cols' "
        "value='Total damage, $ millions (log)' />"
        f"<format attr='title' class='0' field={a(y_ref)} scope='rows' "
        "value='Deaths (log)' />"
        "</style-rule>")
    return worksheet(
        SHEET_SCATTER, "Heat and rip currents kill without destroying; hurricanes and floods destroy property",
        "One circle per NOAA event type; size = number of events. Zero damage is drawn at $0.01M, zero deaths at 0.5.",
        d, pane, y_ref, x_ref, style)


def sheet_season() -> str:
    hz_ci, hz_ref = ci("hazard_group", "None", "nominal", "none", "nk")
    mo_ci, mo_ref = ci("month", "None", "ordinal", "none", "ok")
    sh_ci, sh_ref = ci(CALCS["share"][0], "User", "quantitative", "usr", "qk")
    d = deps(["hazard_group", "month"], ["impact", "share"], [hz_ci, mo_ci, sh_ci], True)
    pane = ("<pane selection-relaxation-option='selection-relaxation-allow'>"
            "<view><breakdown value='auto' /></view><mark class='Square' />"
            f"<encodings><color column={a(sh_ref)} /></encodings></pane>")
    style = (f"<style-rule element='mark'>{seq_color(sh_ref)}</style-rule>"
             f"<style-rule element='header'><format attr='width' field={a(hz_ref)} value='150' />"
             "</style-rule>")
    return worksheet(
        SHEET_SEASON, "Every hazard has a season: tornadoes peak in April, heat and floods in July, hurricanes in September",
        "Cell shade = share of each hazard's yearly Impact Metric falling in that month. Click a cell to filter.",
        d, pane, hz_ref, mo_ref, style, "", hazard_sort())


# ---------------------------------------------------------------- dashboard
DASH = "Storm Impact Explorer (Draft)"
TEAM = "Team: Ashvin Sharma, Nikunj Kantaria, Sahaj Singh"


def zone(zid, x, y, w, h, **kw) -> str:
    inner = kw.pop("inner", "")
    attrs = "".join(f" {k.replace('_', '-')}={a(v)}" for k, v in kw.items())
    body = f"h='{h}' id='{zid}'{attrs} w='{w}' x='{x}' y='{y}'"
    return f"<zone {body}>{inner}</zone>" if inner else f"<zone {body} />"


def dashboard() -> str:
    M = 800
    title_h, gx, gw = 11000, M, 79600
    side_x, side_w = gx + gw + 400, 100000 - (gx + gw + 400) - M
    row_h = (100000 - title_h - 2 * M) // 2
    y1, y2 = title_h + M, title_h + M + row_h
    cw = gw // 2
    title = zone(
        10, M, M, 100000 - 2 * M, title_h - M, type_v2="text",
        inner="<formatted-text>"
              "<run bold='true' fontsize='16'>Storm Impact Explorer</run>"
              f"<run fontcolor='#52514e' fontsize='11'>   |   {TEAM}</run><run>Æ&#10;</run>"
              "<run fontcolor='#52514e' fontsize='10'>Where, when and which hazards hurt U.S. states most "
              "- NOAA Storm Events 2016-2025 (37,987 significant events).</run>"
              "</formatted-text>")
    sheets = (
        zone(11, gx, y1, cw, row_h, name=SHEET_MAP)
        + zone(12, gx + cw, y1, gw - cw, row_h, name=SHEET_TREND)
        + zone(13, gx, y2, cw, row_h, name=SHEET_SCATTER)
        + zone(14, gx + cw, y2, gw - cw, row_h, name=SHEET_SEASON))
    side = (
        zone(20, side_x, y1, side_w, 7000, mode="compact", param=P, type_v2="paramctrl")
        + zone(21, side_x, y1 + 7500, side_w, 26000, name=SHEET_TREND,
               pane_specification_id="0", param=f"[{DS}].[none:hazard_group:nk]",
               type_v2="color")
        + zone(22, side_x, y1 + 34000, side_w, 30000, type_v2="text",
               inner="<formatted-text><run bold='true'>How to use</run>"
                     + "".join(f"<run>Æ&#10;</run><run fontsize='9'>{t}</run>" for t in (
                         "1. Pick an Impact Metric above.",
                         "2. Click a state to filter the other charts.",
                         "3. Click a Seasons cell to focus on one hazard-month.",
                         "4. Click the same mark again to clear."))
                     + "</formatted-text>"))
    zones = zone(1, 0, 0, 100000, 100000, type_v2="layout-basic",
                 inner=title + sheets + side)
    return (f"<dashboard enable-sort-zone-taborder='true' name={a(DASH)}><style />"
            "<size sizing-mode='automatic' />"
            f"<zones>{zones}</zones><simple-id uuid='{sid()}' /></dashboard>")


def actions() -> str:
    def act(n, cap, src, exclude):
        return (f"<action caption={a(cap)} name='[Action{n}_{uuid.uuid4().hex.upper()}]'>"
                "<activation auto-clear='true' type='on-select' />"
                f"<source dashboard={a(DASH)} type='sheet' worksheet={a(src)} />"
                "<command command='tsc:tsl-filter'>"
                f"<param name='exclude' value={a(exclude)} />"
                "<param name='special-fields' value='all' />"
                f"<param name='target' value={a(DASH)} /></command></action>")
    return ("<actions>"
            + act(1, "Map filters dashboard", SHEET_MAP, SHEET_MAP)
            + act(2, "Season cell filters dashboard", SHEET_SEASON, SHEET_SEASON)
            + "</actions>")


# ---------------------------------------------------------------- windows
def ws_window(name: str) -> str:
    return (f"<window class='worksheet' name={a(name)}><cards>"
            "<edge name='left'><strip size='160'><card type='pages' /><card type='filters' />"
            "<card type='marks' /></strip></edge>"
            "<edge name='top'><strip size='2147483647'><card type='columns' /></strip>"
            "<strip size='2147483647'><card type='rows' /></strip>"
            "<strip size='30'><card type='title' /></strip></edge>"
            f"<edge name='right'><strip size='160'><card mode='compact' param={a(P)} type='parameter' />"
            "</strip></edge></cards>"
            f"<simple-id uuid='{sid()}' /></window>")


def windows() -> str:
    vps = "".join(f"<viewpoint name={a(s)}><zoom type='entire-view' /></viewpoint>"
                  for s in (SHEET_MAP, SHEET_TREND, SHEET_SCATTER, SHEET_SEASON))
    return ("<windows source-height='44'>"
            + "".join(ws_window(s) for s in (SHEET_MAP, SHEET_TREND, SHEET_SCATTER, SHEET_SEASON))
            + f"<window class='dashboard' maximized='true' name={a(DASH)}>"
            f"<viewpoints>{vps}</viewpoints><active id='-1' />"
            f"<simple-id uuid='{sid()}' /></window></windows>")


def workbook() -> str:
    manifest = "".join(f"<{t} />" for t in (
        "AccessibleZoneTabOrder", "AnimationOnByDefault", "AutoCreateAndUpdateDSDPhoneLayouts",
        "MarkAnimation", "ObjectModelEncapsulateLegacy", "ObjectModelTableType",
        "SchemaViewerObjectModel", "SetMembershipControl", "SheetIdentifierTracking",
        "WindowsPersistSimpleIdentifiers", "WorksheetBackgroundTransparency"))
    return (
        "<?xml version='1.0' encoding='utf-8' ?>\n\n"
        "<!-- build 20262.26.0819.2015                               -->\n"
        "<workbook locale='en_US' original-version='18.1' source-build='2026.2.2 (20262.26.0819.2015)' "
        "source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>"
        f"<document-format-change-manifest>{manifest}</document-format-change-manifest>"
        "<preferences><preference name='ui.encoding.shelf.height' value='24' />"
        "<preference name='ui.shelf.height' value='26' /></preferences>"
        f"<datasources>{param_datasource()}{main_datasource()}</datasources>"
        f"{actions()}"
        "<worksheets>" + sheet_map() + sheet_trend() + sheet_scatter() + sheet_season()
        + "</worksheets>"
        f"<dashboards>{dashboard()}</dashboards>{windows()}</workbook>")


def main() -> None:
    doc = workbook()
    # validate well-formedness before packaging
    from xml.dom import minidom
    pretty = minidom.parseString(doc.encode("utf-8")).toprettyxml(indent="  ")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    (OUT.parent / TWB_NAME).write_text(pretty, encoding="utf-8")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(TWB_NAME, pretty)
        z.write(CSV, "Data/storm_events_2016_2025.csv")
    print("wrote", OUT, f"{OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
