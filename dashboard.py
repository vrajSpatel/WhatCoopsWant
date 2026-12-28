from pathlib import Path

import pandas as pd
import streamlit as st

from coops.analyze import find_gaps, load_my_skills
from coops.charts import network, skill_bars
from coops.extract import load_skills

ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="What Co-ops Want", layout="wide")


@st.cache_data
def load(name):
    return pd.read_csv(ROOT / "results" / f"dashboard_{name}.csv")


def pair_table(pairs, skills, total):
    """Add up pairs over the current filters and work out how surprising each one is."""
    table = pairs.groupby(["skill_a", "skill_b"], as_index=False)["together"].sum()
    counts = skills.groupby("skill")["postings"].sum()
    expected = table["skill_a"].map(counts) * table["skill_b"].map(counts) / total
    table["lift"] = (table["together"] / expected).round(2)
    return table[table["together"] >= 3].sort_values(["together", "lift"], ascending=False)


postings, skills, pairs = load("postings"), load("skills"), load("pairs")

st.title("What Co-ops Want")
st.write("Skills that Canadian co-op and internship postings ask for, from a collection I saved while applying.")

columns = st.columns(3)
for column, (label, field) in zip(columns, [("Role group", "role_group"), ("Company type", "company_type"),
                                            ("City", "city")]):
    chosen = column.multiselect(label, sorted(postings[field].unique()), placeholder="All")
    if chosen:
        postings, skills, pairs = (t[t[field].isin(chosen)] for t in (postings, skills, pairs))

total = int(postings["postings"].sum())
if total == 0:
    st.info("No postings match these filters.")
    st.stop()
st.caption(f"{total} postings match." + (" That is a small group, so read the percentages with care."
                                         if total < 15 else ""))

top_tab, network_tab, gap_tab = st.tabs(["Top skills", "Skills that go together", "My gaps"])

with top_tab:
    show_soft = st.checkbox("Include soft skills", value=True)
    shown = skills if show_soft else skills[skills["category"] != "soft skills"]
    top = shown.groupby(["skill", "category"], as_index=False)["postings"].sum()
    top["pct"] = 100 * top["postings"] / total
    top = top.sort_values(["postings", "skill"], ascending=[False, True])
    st.plotly_chart(skill_bars(top.head(25), "Most requested skills"), theme=None)
    with st.expander("See all skills as a table"):
        st.dataframe(top.round(1), hide_index=True)

with network_tab:
    table = pair_table(pairs, skills, total)
    if table.empty:
        st.info("Not enough postings here to find pairs.")
    else:
        st.plotly_chart(network(table), theme=None)
        st.write("Lift says how much more often two skills meet than they would by chance. 1 means no link.")
        st.dataframe(table.head(25), hide_index=True)

with gap_tab:
    known = load_skills(ROOT / "skills.yaml")
    saved = load_my_skills(ROOT / "skills_mine.yaml", known)
    mine = st.multiselect("Skills I have", sorted(known), default=saved)
    gaps = find_gaps(skills, postings, mine)
    groups = postings.groupby("role_group")["postings"].sum().sort_values(ascending=False)
    group = st.selectbox("Rank the gaps for", groups.index)
    ranked = gaps[gaps["role_group"] == group].head(15)
    if ranked.empty:
        st.success("No gaps left in this role group.")
    else:
        st.plotly_chart(skill_bars(ranked, f"Most requested skills I don't have: {group}"), theme=None)
