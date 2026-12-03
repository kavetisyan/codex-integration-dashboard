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
    figure.update_layout(template="plotly_white")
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
st.title("Ծրագրային մշակման վերլուծություն")
st.caption("Թիմի աշխատանքն ու որակը՝ Azure DevOps և Git տվյալներով")
st.html("""
<style>
.stMainBlockContainer { max-width: 78rem; padding-top: 2.8rem; }
[data-testid="stTabs"] [role="tab"] { min-height: 44px; white-space: nowrap; }
[data-testid="stMetric"] { background: var(--st-secondary-background-color, #fff); }
@media (max-width: 640px) {
  .stMainBlockContainer { padding-inline: 1rem; padding-top: 2.2rem; }
  .stMainBlockContainer h1 { font-size: 1.9rem; }
  .stMainBlockContainer h2 { font-size: 1.45rem; }
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: 100%; }
  [data-testid="stPlotlyChart"] .modebar { top: 28px !important; }
}
</style>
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
