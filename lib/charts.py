from __future__ import annotations

import plotly.graph_objects as go

from .tokens import COLORS as C

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}


def base_fig(fig: go.Figure, height: int = 250) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=10, t=22, b=6),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=11, color=C["muted"]),
        hoverlabel=dict(
            bgcolor=C["ink"],
            font_color=C["surface"],
            font_family="Inter",
            bordercolor=C["ink"],
        ),
        showlegend=False,
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=C["axis"],
        tickfont=dict(size=11),
    )
    fig.update_yaxes(
        gridcolor=C["grid"],
        zeroline=False,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(size=11),
    )
    return fig
