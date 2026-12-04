"""Read-only presentation of precomputed team-level dashboard results."""

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="Ծրագրային մշակման վերլուծություն", layout="wide")


@st.cache_data
def load_results():
    path = Path(__file__).with_name("results.json")
    return json.loads(path.read_text(encoding="utf-8"))


def show_table(section, key):
    table = section["tables"][key]
    st.dataframe(pd.DataFrame(table["data"], columns=table["columns"]), hide_index=True, width="stretch")


def show_chart(section, key, *, export=False):
    figure = go.Figure(section["charts"][key])
    # Adapt the chart canvas to the viewer's Streamlit theme without changing
    # any of the saved figures, values, hover details or annotations.
    dark = st.context.theme.type == "dark"
    canvas = "#172436" if dark else "#FFFFFF"
    ink = "#EAF1F8" if dark else "#243C53"
    muted = "#B4C4D4" if dark else "#546A7D"
    grid = "#304359" if dark else "#E8EFF3"
    palette = {
        "#59708F": "#91A9D0" if dark else "#7189B3",  # before
        "#087C72": "#42D3B4" if dark else "#0B9B87",  # after
        "#A96A20": "#E8AC59" if dark else "#D08D36",  # cutoff week
        "#DCE5F0": "#DCEAF4",
        "#A4B5CE": "#91B9D0",
        "#485F90": "#426F9D",
    }
    for trace in figure.data:
        if trace.type != "bar":
            continue
        color = trace.marker.color
        if isinstance(color, str):
            trace.marker.color = palette.get(color.upper(), color)
        elif color is not None:
            trace.marker.color = [palette.get(str(c).upper(), c) for c in color]
        trace.marker.line.width = 0
        trace.cliponaxis = False

    figure.update_layout(
        template="plotly_white",
        paper_bgcolor=canvas,
        plot_bgcolor=canvas,
        font=dict(family="Segoe UI, Noto Sans Armenian, Arial, sans-serif", color=ink, size=14),
        title_font=dict(size=18, color=ink),
        hoverlabel=dict(bgcolor="#263D52", font=dict(color="#FFFFFF", size=13), bordercolor="#263D52"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=12, color=muted)),
        bargap=0.38,
    )
    # Rounded individual bars make comparisons easier to scan; keep stacked
    # segments square so their boundaries remain accurate and continuous.
    if figure.layout.barmode not in ("stack", "relative") and key != "weekly-completions":
        figure.update_layout(barcornerradius=5)
    figure.update_xaxes(gridcolor=grid, zerolinecolor=grid, tickfont=dict(color=muted), automargin=True)
    figure.update_yaxes(gridcolor=grid, zerolinecolor=grid, tickfont=dict(color=muted), automargin=True)
    figure.update_annotations(font_color=ink, arrowcolor=muted)
    if key == "survey-distribution":
        # Short axis labels leave room for the bars on a phone.
        # Full wording remains in both the tooltip and the table.
        questions = section["tables"]["survey"]["data"]
        full_labels = [row[0] for row in questions]
        figure.update_yaxes(tickmode="array", tickvals=full_labels, ticktext=[
            f"Հարց {i}" for i in range(1, len(full_labels) + 1)
        ])
    config = {"displaylogo": False, "displayModeBar": export, "scrollZoom": False}
    if export:
        config.update(
            modeBarButtonsToRemove=["zoom", "pan", "select", "lasso2", "zoomIn", "zoomOut", "autoScale", "resetScale"],
            toImageButtonOptions={"format": "png", "filename": "test_fail_by_type_before_after",
                                  "height": 640, "width": 1120, "scale": 3},
        )
    st.plotly_chart(figure, key=key, width="stretch", theme=None, config=config)


results = load_results()
st.html("""
<style>
.stMainBlockContainer { max-width: 78rem; padding-top: 2.4rem; padding-bottom: 4rem; }
.dashboard-intro {
  border: 1px solid rgba(56, 147, 136, .22);
  border-radius: 20px;
  padding: 1.7rem 2rem;
  margin-bottom: 1.1rem;
  background: linear-gradient(115deg, rgba(8, 124, 114, .11), rgba(89, 112, 143, .035));
}
.dashboard-intro .eyebrow {
  color: #129383; font-size: .73rem; font-weight: 700;
  letter-spacing: .1em; text-transform: uppercase; margin-bottom: .45rem;
}
.dashboard-intro h1 { font-size: clamp(1.75rem, 3vw, 2.55rem); line-height: 1.25; margin: 0 0 .45rem; padding: 0; }
.dashboard-intro p { opacity: .76; margin: 0; font-size: 1rem; }
[data-testid="stTabs"] [role="tablist"] { gap: .35rem; border-bottom: 1px solid rgba(130, 148, 165, .22); }
[data-testid="stTabs"] [role="tab"] {
  min-height: 48px; white-space: nowrap; padding: .6rem 1rem;
  border-radius: 10px 10px 0 0; font-weight: 600;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] { background: rgba(8, 124, 114, .09); }
[data-testid="stMetric"], [data-testid="stVerticalBlockBorderWrapper"] > div {
  border-radius: 16px; border-color: rgba(130, 148, 165, .22);
  box-shadow: 0 6px 22px rgba(25, 47, 69, .045);
}
[data-testid="stMetric"] { padding: 1.1rem 1.25rem; }
[data-testid="stMetricValue"] { font-weight: 700; letter-spacing: -.035em; }
[data-testid="stExpander"] { border-radius: 14px; border-color: rgba(130, 148, 165, .22); }
[data-testid="stExpander"] summary { font-weight: 600; }
[data-testid="stCaptionContainer"] { line-height: 1.5; }
[data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { letter-spacing: -.025em; }
@media (max-width: 640px) {
  .stMainBlockContainer { padding-inline: 1rem; padding-top: 2.2rem; }
  .dashboard-intro { padding: 1.25rem; border-radius: 16px; }
  .dashboard-intro h1 { font-size: 1.65rem; }
  [data-testid="stTabs"] [role="tab"] { padding-inline: .7rem; }
  .stMainBlockContainer h2 { font-size: 1.45rem; }
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 100%; }
  [data-testid="stPlotlyChart"] .modebar { top: 28px !important; }
}
</style>
<div class="dashboard-intro">
  <div class="eyebrow">Azure DevOps · Azure Repos</div>
  <h1>Ծրագրային մշակման վերլուծություն</h1>
  <p>Թիմի աշխատանքն ու որակը՝ տվյալների միջոցով</p>
</div>
""")

overview, detail, models = st.tabs(
    ["Հիմնական արդյունքներ", "Մանրամասն վերլուծություն", "Կանխատեսման մոդելներ"]
)

with overview:
    section = results["overview"]
    notes = section["captions"]
    st.header("Թիմի աշխատանքը՝ մինչև Codex-ը և դրանից հետո")
    st.caption(notes[0])
    for column, metric in zip(st.columns(3), section["cards"], strict=True):
        column.metric(**metric, border=True, delta_color="off", delta_arrow="off")
    st.caption(notes[1])
    with st.container(border=True):
        show_chart(section, "test-fail", export=True)
        st.caption(notes[2])
        st.caption(notes[3])
    with st.expander("Մինչև և հետո ցուցանիշների ամբողջական աղյուսակ"):
        show_table(section, "findings")
    st.subheader("Ինչպես է փոխվել աշխատանքի կազմը")
    left, right = st.columns(2)
    for column, key, note in ((left, "difficulty-mix", notes[4]), (right, "experience-mix", notes[5])):
        with column, st.container(border=True):
            show_chart(section, key)
            st.caption(note)
    with st.expander("Տվյալներ և հետազոտության շրջանակ"):
        st.write("Տվյալների աղբյուրներն են Azure DevOps-ի աշխատանքային գրառումներն ու Azure Repos-ի կոդի փոփոխությունները։")
        st.caption(notes[6])

with detail:
    section = results["detail"]
    notes = section["captions"]
    work_type = st.selectbox("Աշխատանքի տեսակ", list(section["by_type"]))
    selected = section["by_type"][work_type]
    st.subheader("Համեմատություն ըստ աշխատանքի տեսակի")
    st.caption(notes[0])
    left, right = st.columns(2)
    for column, key in ((left, "review-wait"), (right, "cycle-time")):
        with column, st.container(border=True):
            show_chart(selected, key)
    st.caption(notes[1])
    with st.expander("Թեստավորման միջին տևողություն և ծածկույթ"):
        show_chart(selected, "testing-time")
        st.caption(selected["testing_coverage"])
    st.subheader("Աշխատանքի ծավալը 30 օրացուցային օրվա հաշվով")
    show_table(selected, "volume")
    st.caption(notes[3])
    with st.expander("Տվյալների որակ և լրացուցիչ ցուցանիշներ"):
        show_table(selected, "quality")
        show_table(selected, "additional")
        st.caption(notes[4])
    st.caption(notes[5])
    with st.container(border=True):
        st.subheader("Շաբաթական ավարտներ")
        show_chart(section, "weekly-completions")
        st.caption(notes[6])
    with st.expander("Սահմանագծի ստուգում՝ ±7 օրացուցային օր"):
        st.caption(notes[7])
        show_table(section, "sensitivity")
    with st.expander("Անանուն հարցում"):
        st.caption(notes[8])
        show_chart(section, "survey-distribution")
        show_table(section, "survey")

with models:
    section = results["models"]
    notes = section["captions"]
    st.subheader("Գրանցված փաստացի աշխատաժամերի գնահատում")
    st.caption(notes[0])
    st.caption(notes[1])
    show_table(section, "primary")
    with st.expander("Հատկանիշների կարևորությունը Random Forest մոդելում"):
        show_chart(section, "feature-importance")
    with st.expander("Լրացուցիչ համեմատություն՝ գնահատված ժամերով"):
        st.caption(notes[2])
        show_table(section, "estimated")
