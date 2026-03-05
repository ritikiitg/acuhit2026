"""
Reusable Plotly Chart Components — Premium animated charts for the dashboard.
"""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go
import plotly.express as px
import numpy as np

# Premium color palette
CHART_COLORS = [
    "#4f8cff", "#00d4ff", "#7c5cff", "#ff5c93",
    "#00e68a", "#ff9f43", "#a855f7", "#06b6d4",
]

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, -apple-system, sans-serif", color="#e8eaf6", size=12),
    legend=dict(
        bgcolor="rgba(13,17,51,0.7)",
        bordercolor="rgba(79,140,255,0.12)",
        borderwidth=1,
        font=dict(color="#9fa8da", size=11),
    ),
    xaxis=dict(
        gridcolor="rgba(79,140,255,0.06)",
        zerolinecolor="rgba(79,140,255,0.08)",
    ),
    yaxis=dict(
        gridcolor="rgba(79,140,255,0.06)",
        zerolinecolor="rgba(79,140,255,0.08)",
    ),
)


def create_radar_chart(
    categories: list[str],
    values: list[float],
    title: str = "Organ Reserve Scores",
    fill_color: str = "rgba(0,212,255,0.2)",
    line_color: str = "#00d4ff",
) -> go.Figure:
    """Create a radar/spider chart for organ scores with glow effect."""
    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor=fill_color,
        line=dict(color=line_color, width=2.5),
        name="Scores",
        hovertemplate="%{theta}: %{r:.1f}<extra></extra>",
    ))

    # Add a faint outer ring for reference
    fig.add_trace(go.Scatterpolar(
        r=[100] * (len(categories) + 1),
        theta=categories + [categories[0]],
        fill="none",
        line=dict(color="rgba(79,140,255,0.08)", width=1, dash="dot"),
        name="Max",
        showlegend=False,
        hoverinfo="skip",
    ))

    layout_kwargs = {
        **CHART_LAYOUT,
        "margin": dict(l=40, r=30, t=50, b=40),
        "showlegend": False,
        "height": 400,
    }
    if title:
        layout_kwargs["title"] = dict(text=title, font=dict(size=16, color="#e8eaf6"))

    layout_kwargs["polar"] = dict(
        bgcolor="rgba(0,0,0,0)",
        radialaxis=dict(
            visible=True,
            range=[0, 100],
            gridcolor="rgba(79,140,255,0.08)",
            color="#5c6bc0",
            tickfont=dict(size=10, family="JetBrains Mono, monospace"),
        ),
        angularaxis=dict(
            gridcolor="rgba(79,140,255,0.08)",
            color="#9fa8da",
            tickfont=dict(size=12),
        ),
    )

    fig.update_layout(**layout_kwargs)
    return fig


def create_gauge_chart(
    value: float,
    title: str = "Score",
    min_val: float = 0,
    max_val: float = 100,
) -> go.Figure:
    """Create a gradient gauge chart with premium styling."""
    # Determine color based on value
    if value >= 70:
        bar_color = "#00e68a"
    elif value >= 40:
        bar_color = "#ff9f43"
    else:
        bar_color = "#ff4757"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title=dict(text=title, font=dict(size=13, color="#9fa8da")),
        number=dict(
            font=dict(size=42, color="#e8eaf6", family="JetBrains Mono, monospace"),
            suffix="",
        ),
        gauge=dict(
            axis=dict(
                range=[min_val, max_val],
                tickcolor="#5c6bc0",
                dtick=20,
                tickfont=dict(size=10, family="JetBrains Mono, monospace"),
            ),
            bar=dict(color=bar_color, thickness=0.7),
            bgcolor="rgba(13,17,51,0.5)",
            borderwidth=0,
            steps=[
                dict(range=[0, 30], color="rgba(255,71,87,0.12)"),
                dict(range=[30, 70], color="rgba(255,159,67,0.12)"),
                dict(range=[70, 100], color="rgba(0,230,138,0.12)"),
            ],
            threshold=dict(
                line=dict(color="rgba(255,255,255,0.3)", width=2),
                thickness=0.8,
                value=value,
            ),
        ),
    ))
    layout_kwargs = {
        **CHART_LAYOUT,
        "height": 260,
        "margin": dict(l=30, r=30, t=60, b=20),
    }
    fig.update_layout(**layout_kwargs)
    return fig


def create_timeline_chart(
    timestamps: list,
    values: list[float],
    labels: list[str] | None = None,
    title: str = "Timeline",
    y_label: str = "Value",
    color: str = "#4f8cff",
) -> go.Figure:
    """Create an animated line chart for time series with gradient fill."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=timestamps,
        y=values,
        mode="lines+markers",
        name=y_label,
        line=dict(color=color, width=2.5, shape="spline"),
        marker=dict(size=5, color=color, line=dict(width=1, color="rgba(255,255,255,0.3)")),
        fill="tozeroy",
        fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.08)",
        hovertemplate="%{x}<br><b>%{y:.2f}</b><extra></extra>",
    ))

    layout_kwargs = {
        **CHART_LAYOUT,
        "margin": dict(l=40, r=30, t=50, b=40),
        "xaxis_title": "",
        "yaxis_title": y_label.replace("_", " ").title(),
        "height": 350,
        "hovermode": "x unified",
    }
    if title:
        layout_kwargs["title"] = dict(text=title, font=dict(size=15, color="#e8eaf6"))
    fig.update_layout(**layout_kwargs)
    return fig


def create_bar_chart(
    categories: list[str],
    values: list[float],
    title: str = "",
    colors: list[str] | None = None,
    horizontal: bool = False,
) -> go.Figure:
    """Create a premium bar chart with rounded corners."""
    bar_colors = colors or CHART_COLORS[:len(categories)]

    if horizontal:
        fig = go.Figure(go.Bar(
            y=categories, x=values,
            orientation="h",
            marker=dict(
                color=bar_colors,
                line=dict(width=0),
                cornerradius=8,
            ),
            hovertemplate="%{y}: <b>%{x:.2f}</b><extra></extra>",
        ))
    else:
        fig = go.Figure(go.Bar(
            x=categories, y=values,
            marker=dict(
                color=bar_colors,
                line=dict(width=0),
                cornerradius=8,
            ),
            hovertemplate="%{x}: <b>%{y:.2f}</b><extra></extra>",
        ))

    layout_kwargs = {
        **CHART_LAYOUT,
        "margin": dict(l=40, r=30, t=50, b=40),
        "height": 380,
        "showlegend": False,
    }
    if title:
        layout_kwargs["title"] = dict(text=title, font=dict(size=15, color="#e8eaf6"))
    fig.update_layout(**layout_kwargs)
    return fig


def create_heatmap(
    z: list[list[float]],
    x_labels: list[str],
    y_labels: list[str],
    title: str = "",
    colorscale: str = "Viridis",
) -> go.Figure:
    """Create a heatmap chart with premium styling."""
    fig = go.Figure(go.Heatmap(
        z=z,
        x=x_labels,
        y=y_labels,
        colorscale=colorscale,
        hovertemplate="Patient: %{y}<br>System: %{x}<br>Score: <b>%{z:.1f}</b><extra></extra>",
        colorbar=dict(
            tickfont=dict(color="#9fa8da", family="JetBrains Mono, monospace", size=10),
            title=dict(text="Score", font=dict(color="#9fa8da", size=11)),
        ),
    ))
    layout_kwargs = {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": dict(family="Inter, -apple-system, sans-serif", color="#e8eaf6", size=12),
        "margin": dict(l=40, r=30, t=50, b=40),
        "height": max(300, len(y_labels) * 25 + 100),
        "xaxis": dict(
            gridcolor="rgba(79,140,255,0.06)",
            zerolinecolor="rgba(79,140,255,0.08)",
            tickfont=dict(size=12),
        ),
        "yaxis": dict(
            gridcolor="rgba(79,140,255,0.06)",
            zerolinecolor="rgba(79,140,255,0.08)",
            tickfont=dict(size=9, family="JetBrains Mono, monospace"),
        ),
    }
    if title:
        layout_kwargs["title"] = dict(text=title, font=dict(size=15, color="#e8eaf6"))
    fig.update_layout(**layout_kwargs)
    return fig


def create_donut_chart(
    labels: list[str],
    values: list[float],
    title: str = "",
    colors: list[str] | None = None,
) -> go.Figure:
    """Create a donut/pie chart with premium styling."""
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.6,
        marker=dict(
            colors=colors or CHART_COLORS[:len(labels)],
            line=dict(color="#060a1e", width=3),
        ),
        textfont=dict(color="#e8eaf6", size=12, family="Inter"),
        hovertemplate="%{label}: <b>%{value}</b> (%{percent})<extra></extra>",
        textinfo="label+value",
    ))
    layout_kwargs = {
        **CHART_LAYOUT,
        "margin": dict(l=40, r=30, t=50, b=40),
        "height": 360,
        "showlegend": False,
    }
    if title:
        layout_kwargs["title"] = dict(text=title, font=dict(size=15, color="#e8eaf6"))
    fig.update_layout(**layout_kwargs)
    return fig
