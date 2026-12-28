"""Plotly charts shared by the saved images and the dashboard."""
import math

import networkx as nx
import plotly.graph_objects as go
import plotly.io as pio

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
PALE_BLUE, GREY = "#84b9f3", "#c2c2c2"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
TYPE_COLORS = {"Banks": BLUE, "Tech companies": ORANGE, "Everyone else": AQUA}


def style(fig, title, height=520):
    fig.update_layout(
        title={"text": title, "x": 0.01, "font": {"size": 18, "color": INK}},
        font={"family": "Segoe UI, Arial, sans-serif", "size": 13, "color": MUTED},
        plot_bgcolor="white", paper_bgcolor="white", height=height,
        margin={"l": 10, "r": 30, "t": 80, "b": 40}, bargap=0.3,
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0},
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(showgrid=False, automargin=True, tickfont={"color": INK})
    return fig


def skill_bars(table, title, value="pct"):
    table = table.iloc[::-1]
    fig = go.Figure(go.Bar(
        x=table[value], y=table["skill"], orientation="h", marker={"color": BLUE, "cornerradius": 4},
        text=table[value].map("{:.0f}%".format), textposition="outside", textfont={"color": INK},
        customdata=table[["postings"]],
        hovertemplate="%{y}: %{x:.1f}% of postings (%{customdata[0]})<extra></extra>"))
    fig.update_xaxes(title="Share of postings (%)")
    return style(fig, title, height=max(300, 130 + 24 * len(table)))


def role_heatmap(top_skills, groups, skills):
    grid = (top_skills[top_skills["role_group"].isin(groups)]
            .pivot(index="skill", columns="role_group", values="pct")
            .reindex(index=skills[::-1], columns=groups).fillna(0))
    fig = go.Figure(go.Heatmap(
        z=grid.values, x=grid.columns, y=grid.index, xgap=2, ygap=2,
        colorscale=[[0, "#f3f8fe"], [0.5, "#6aabf1"], [1, "#0f4a96"]],
        texttemplate="%{z:.0f}", colorbar={"title": "% of<br>postings"},
        hovertemplate="%{y} in %{x}: %{z:.1f}%<extra></extra>"))
    return style(fig, "What each role type asks for", height=620)


def company_bars(company_types, skills):
    table = company_types.set_index("skill").loc[skills[::-1]]
    fig = go.Figure()
    # Bars stack upward, so draw in reverse to read banks first.
    for name, column in [("Everyone else", "other_pct"), ("Tech companies", "tech_pct"), ("Banks", "banks_pct")]:
        fig.add_bar(x=table[column], y=table.index, name=name, orientation="h",
                    marker={"color": TYPE_COLORS[name], "cornerradius": 4},
                    hovertemplate="%{y}: %{x:.1f}%<extra>" + name + "</extra>")
    fig.update_xaxes(title="Share of postings (%)")
    style(fig, "Banks, tech companies and everyone else", height=700)
    return fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.1, legend_traceorder="reversed")


def location_bars(locations):
    table = locations[~locations["city"].isin(["Not stated"])].head(10).iloc[::-1]
    fig = go.Figure()
    for name, column, color in [("Hybrid", "hybrid", BLUE), ("On-site", "on_site", ORANGE),
                                ("Remote", "remote", AQUA), ("Not stated", "not_stated", GREY)]:
        fig.add_bar(x=table[column], y=table["city"], name=name, orientation="h",
                    marker={"color": color, "line": {"color": "white", "width": 2}},
                    hovertemplate="%{y}: %{x}<extra>" + name + "</extra>")
    fig.update_xaxes(title="Postings")
    style(fig, "Where the postings are, and how the work is done")
    return fig.update_layout(barmode="stack", legend_traceorder="normal")


def must_nice_bars(must_vs_nice, count=20):
    table = must_vs_nice[must_vs_nice["category"] != "soft skills"].head(count)
    table = table.sort_values("must_have")
    fig = go.Figure()
    for name, column, color in [("Must have", "must_have", BLUE), ("Nice to have", "nice_to_have", ORANGE)]:
        fig.add_bar(x=table[column], y=table["skill"], name=name, orientation="h",
                    marker={"color": color, "line": {"color": "white", "width": 2}},
                    hovertemplate="%{y}: %{x} postings<extra>" + name + "</extra>")
    fig.update_xaxes(title="Postings that label the skill")
    style(fig, "Must-have or nice-to-have?", height=620)
    return fig.update_layout(barmode="stack", legend_traceorder="normal")


def network(pairs, title="Skills that appear together", max_edges=45, min_lift=1.5):
    """Bigger dots have more links. Thicker lines mean more shared postings.

    Pairs that only meet because both are common (low lift) are left out.
    """
    graph = nx.Graph()
    for row in pairs[pairs["lift"] >= min_lift].head(max_edges).itertuples():
        graph.add_edge(row.skill_a, row.skill_b, weight=row.together)
    fig = go.Figure()
    if graph:
        spread = 4 / math.sqrt(len(graph))
        place = nx.spring_layout(graph, seed=7, k=spread, weight=None, iterations=200)
        heaviest = max(w for *_, w in graph.edges(data="weight"))
        for a, b, weight in graph.edges(data="weight"):
            fig.add_scatter(x=[place[a][0], place[b][0]], y=[place[a][1], place[b][1]], mode="lines",
                            line={"width": 0.5 + 5 * weight / heaviest, "color": PALE_BLUE},
                            opacity=0.6, hoverinfo="skip")
        degree = dict(graph.degree())
        fig.add_scatter(
            x=[place[n][0] for n in graph], y=[place[n][1] for n in graph], mode="markers+text",
            text=list(graph), textfont={"color": INK, "size": 13},
            textposition=["top center" if place[n][1] >= 0 else "bottom center" for n in graph],
            marker={"size": [10 + 1.6 * degree[n] for n in graph], "color": BLUE,
                    "line": {"color": "white", "width": 2}},
            customdata=[degree[n] for n in graph],
            hovertemplate="%{text}: linked to %{customdata} skills here<extra></extra>")
    style(fig, title, height=680)
    # cliponaxis keeps long labels at the edge from being cut off.
    fig.update_traces(cliponaxis=False)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig.update_layout(showlegend=False, margin={"l": 80, "r": 100, "t": 80, "b": 40})


def main_groups(top_skills, minimum=9):
    sizes = top_skills.groupby("role_group")["total_postings"].first().drop("All roles")
    return list(sizes[sizes >= minimum].sort_values(ascending=False).index)


def save_charts(results, out_dir):
    out_dir.mkdir(exist_ok=True)
    top = results["top_skills"]
    overall = top[top["role_group"] == "All roles"]
    technical = overall[overall["category"] != "soft skills"]["skill"]
    figures = {
        "top_skills": skill_bars(overall.head(25), "Top 25 skills in co-op postings"),
        "role_groups": role_heatmap(top, main_groups(top), list(technical.head(18))),
        "skill_network": network(results["skill_pairs"]),
        "company_types": company_bars(results["company_types"], list(technical.head(15))),
        "locations": location_bars(results["locations"]),
        "must_vs_nice": must_nice_bars(results["must_vs_nice"]),
    }
    pio.write_images(list(figures.values()), [out_dir / f"{name}.png" for name in figures], width=1000, scale=1.5)
