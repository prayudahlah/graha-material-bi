from __future__ import annotations

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import data as D
from lib import insights as I
from lib import theme as T
from lib.charts import PLOTLY_CONFIG, base_fig
from lib.tokens import COLORS as C, MAP_RAMP, THRESHOLDS

st.set_page_config(
    page_title="Graha Material - Business Overview",
    layout="wide",
    initial_sidebar_state="expanded",
)
T.inject()

MONTH_ID = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
            7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}

PRESET_DISPLAY = {
    "2026 YTD (Jan-Okt)": "Jan-Okt 2026",
    "2025 penuh (Jan-Des)": "2025",
    "2024 penuh (Jan-Des)": "2024",
    "Seluruh data": "Jan 2019-Okt 2026",
}

PROVINCE_VIEW = {
    "Semua region": dict(lataxis_range=[-11.5, 6.5], lonaxis_range=[94.0, 141.5]),
    "Jawa": dict(lataxis_range=[-9.2, -5.4], lonaxis_range=[105.0, 115.0]),
    "Sumatera": dict(lataxis_range=[-6.5, 6.0], lonaxis_range=[95.0, 106.8]),
    "Kalimantan": dict(lataxis_range=[-4.5, 3.0], lonaxis_range=[108.5, 119.0]),
    "Sulawesi": dict(lataxis_range=[-6.5, 2.0], lonaxis_range=[118.5, 125.5]),
}


def nice_ticks(vmax: float, target: int = 4) -> list[float]:
    if vmax <= 0:
        return [0.0, 1.0]
    raw = vmax / target
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if raw <= m * mag)
    return [round(step * i, 10) for i in range(int(math.floor(vmax / step)) + 1)]


def period_name(label: str, start: pd.Timestamp, end: pd.Timestamp) -> str:
    if label in PRESET_DISPLAY:
        return PRESET_DISPLAY[label]
    if start.year == end.year:
        return f"{MONTH_ID[start.month]}-{MONTH_ID[end.month]} {start.year}"
    return f"{MONTH_ID[start.month]} {start.year}-{MONTH_ID[end.month]} {end.year}"


def status_of(value: float, bad: float, warn: float) -> tuple[str, str]:
    if value >= bad:
        return "bad", "Kritis"
    if value >= warn:
        return "warn", "Waspada"
    return "good", "Aman"


def rp_axis(vmax: float) -> tuple[float, str, int]:
    if vmax >= 1e9:
        return 1e9, "miliar", 2
    return 1e6, "juta", 0


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(T.logo(), unsafe_allow_html=True)
    st.markdown('<p class="side-label">Halaman</p>', unsafe_allow_html=True)
    page = st.radio(
        "Halaman",
        ["Business Overview", "Analytics & Insights"],
        label_visibility="collapsed",
        key="page",
    )
    st.markdown('<p class="side-label">Filter</p>', unsafe_allow_html=True)

    period_label = "2026 YTD (Jan-Okt)"
    custom_range = None
    if page == "Business Overview":
        period_label = st.selectbox(
            "Periode",
            [
                "2026 YTD (Jan-Okt)",
                "2025 penuh (Jan-Des)",
                "2024 penuh (Jan-Des)",
                "Seluruh data",
                "Kustom (rentang bulan)",
            ],
            index=0,
            key="period_preset",
        )
        if period_label == "Kustom (rentang bulan)":
            months = D.period_months()
            custom_range = st.select_slider(
                "Rentang bulan",
                options=months,
                value=(months[-10], months[-1]),
                key="period_range",
            )

    region = st.selectbox("Region pelanggan", D.REGIONS, index=0)
    jenis = st.selectbox("Jenis pelanggan", D.JENIS, index=0)
    segmen = st.selectbox("Segmen", D.SEGMEN, index=0)

# ---------------------------------------------------------------- data
trans = D.transaksi()
start, end = D.period_bounds(period_label, custom_range)
compare = period_label != "Seluruh data"
focus_year = int(end.year)

tx = D.filter_dims(trans, region, jenis, segmen)
kpi = D.page_kpi(tx, start, end, compare)

cs = D.filter_dims(D.churn_scores(), region, jenis, segmen)
active, churn, churn_rate, total_customers = D.snapshot(cs)

prev_year = start.year - 1
period_display = period_name(period_label, start, end)
prev_start = start - pd.DateOffset(years=1)
prev_end = end - pd.DateOffset(years=1)

par = D.customer_pareto(tx, start, end)
k20 = max(1, int(round(len(par) * 0.2))) if len(par) else 0
cum20 = float(par["kumulatif"].iloc[k20 - 1]) if len(par) else 0.0

prov = D.revenue_by_province(tx, start, end)
order_bands = D.order_value_bands(tx, start, end, compare)
curr_orders = D.orders_by_jenis_period(tx, start, end)
prev_orders = D.orders_by_jenis_period(tx, prev_start, prev_end) if compare else pd.Series(dtype=int)

# ---------------------------------------------------------------- header
if page == "Business Overview":
    title = "Business Overview"
    subtitle = f"Kondisi bisnis {period_display}. Snapshot pelanggan 31 Oktober 2026."
else:
    title = "Analytics & Insights"
    subtitle = "Penyebab churn dan perkiraan penjualan"
st.markdown(
    f"""
    <h1 class="page-title">{title}</h1>
    <p class="page-sub">{subtitle}</p>
    """,
    unsafe_allow_html=True,
)
st.markdown('<div class="head-rule"></div>', unsafe_allow_html=True)

if page == "Business Overview":
    # ------------------------------------------------------------ KPI
    c1, c2, c3, c4, c5 = st.columns(5, gap="small")

    if compare:
        if start.year == end.year:
            if start.month == 1 and end.month == 12:
                compare_short = str(prev_year)
            else:
                compare_short = f"{MONTH_ID[start.month]}-{MONTH_ID[end.month]} {prev_year}"
        else:
            compare_short = f"{MONTH_ID[start.month]} {prev_year}-{MONTH_ID[end.month]} {prev_year}"
    else:
        compare_short = ""

    with c1:
        st.markdown(
            T.kpi_card(
                "Omzet",
                D.fmt_rp(kpi.revenue),
                T.delta_line(kpi.revenue_delta, compare_short, "up") if compare else "",
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            T.kpi_card(
                "Pesanan",
                D.fmt_num(kpi.orders),
                T.delta_line(kpi.orders_delta, compare_short, "up") if compare else "",
            ),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            T.kpi_card(
                "AOV",
                D.fmt_rp(kpi.aov),
                T.delta_line(kpi.aov_delta, compare_short, "up") if compare else "",
            ),
            unsafe_allow_html=True,
        )
    with c4:
        if total_customers == 0:
            churn_tone = "neutral"
            churn_sub = "0 pelanggan pada filter ini"
        else:
            churn_tone = status_of(
                churn_rate, THRESHOLDS["churn_bad"], THRESHOLDS["churn_warn"]
            )[0]
            churn_sub = f"{churn} dari {total_customers} pelanggan"
        st.markdown(
            T.kpi_card(
                "Churn rate",
                D.fmt_pct(churn_rate, 1),
                sub=churn_sub,
                tone=churn_tone,
            ),
            unsafe_allow_html=True,
        )
    with c5:
        late_html = (
            T.delta_line(kpi.late_delta_pp, compare_short, "down", unit="pp")
            if compare
            else ""
        )
        st.markdown(
            T.kpi_card(
                "Terlambat >3 hari",
                D.fmt_pct(kpi.late_rate or 0, 1),
                late_html,
            ),
            unsafe_allow_html=True,
        )

    # ------------------------------------------------------------ penjualan
    st.markdown('<p class="section-label">Penjualan</p>', unsafe_allow_html=True)
    r1a, r1b = st.columns([1.6, 1], gap="small")

    with r1a:
        with st.container(border=True, key="panel_revenue"):
            st.markdown(T.chart_head("Omzet bulanan"), unsafe_allow_html=True)

            m = D.monthly_revenue(tx)
            m = m[(m["periode_dt"] >= start) & (m["periode_dt"] <= end)]
            if m.empty:
                st.info("Tidak ada transaksi pada kombinasi filter ini.")
            else:
                single_year = start.year == end.year
                hover = (
                    "%{x}<br>Rp%{y:,.0f} juta<extra></extra>"
                    if single_year
                    else "%{x|%b %Y}<br>Rp%{y:,.0f} juta<extra></extra>"
                )
                fig = go.Figure(
                    go.Scatter(
                        x=[MONTH_ID[int(v)] for v in m["periode_dt"].dt.month]
                        if single_year
                        else list(m["periode_dt"]),
                        y=list(m["juta"]),
                        mode="lines+markers",
                        line=dict(color=C["primary"], width=2.5),
                        marker=dict(size=4),
                        hovertemplate=hover,
                    )
                )
                if single_year:
                    months = list(range(start.month, end.month + 1))
                    fig.update_xaxes(
                        type="category",
                        categoryorder="array",
                        categoryarray=[MONTH_ID[v] for v in months],
                    )
                else:
                    fig.update_xaxes(type="date", tickformat="%b %Y")
                fig.update_yaxes(ticksuffix=" juta", tickprefix="Rp", tickformat=",.0f")
                st.plotly_chart(base_fig(fig, 260), width="stretch", config=PLOTLY_CONFIG)

    with r1b:
        with st.container(border=True, key="panel_year"):
            if period_label == "Seluruh data":
                year_title = "Omzet per tahun, 2026 YTD"
            elif start.year == end.year and start.month == 1 and end.month == 12:
                year_title = "Omzet per tahun"
            elif start.year == end.year:
                year_title = f"Omzet per tahun ({MONTH_ID[start.month]}-{MONTH_ID[end.month]})"
            else:
                year_title = "Omzet per tahun"
            st.markdown(T.chart_head(year_title), unsafe_allow_html=True)
            yearly = D.revenue_by_year_for_range(tx, start, end)
            yearly = yearly[yearly.index <= focus_year]
            if len(yearly) == 0:
                st.info("Tidak ada transaksi pada kombinasi filter ini.")
            else:
                years = [str(int(y)) for y in yearly.index]
                colors = [
                    C["primary"] if int(y) == focus_year else C["compare"]
                    for y in yearly.index
                ]
                fig = go.Figure(
                    go.Bar(
                        x=years,
                        y=list(yearly.values),
                        marker_color=colors,
                        width=0.62,
                        text=[f"{v:.2f}".replace(".", ",") for v in yearly.values],
                        textposition="outside",
                        textfont=dict(size=10, color=C["ink"]),
                        hovertemplate="%{x}<br>Rp%{y:.2f} miliar<extra></extra>",
                    )
                )
                fig.update_yaxes(
                    showticklabels=False,
                    showgrid=False,
                    title=dict(text="Rp miliar", font=dict(size=9, color=C["muted"])),
                    title_standoff=2,
                    range=[0, max(float(yearly.max()) * 1.22, 1.0)],
                )
                fig.update_xaxes(
                    type="category",
                    tickmode="array",
                    tickvals=years,
                    ticktext=years,
                    tickfont=dict(size=10),
                )
                st.plotly_chart(base_fig(fig, 260), width="stretch", config=PLOTLY_CONFIG)

    # ------------------------------------------------------------ wilayah
    with st.container(border=True, key="panel_wilayah"):
        st.markdown(
            T.chart_head("Omzet per provinsi"),
            unsafe_allow_html=True,
        )
        if prov.empty:
            st.info("Tidak ada transaksi pada kombinasi filter ini.")
        else:
            unit, unit_label, unit_dec = rp_axis(float(prov["omzet"].max()))
            maxv = float(prov["omzet"].max()) / unit
            geo = D.geo_provinsi()
            features = [f["properties"]["shapeName"] for f in geo["features"]]
            hover = [
                [r.provinsi, D.fmt_rp_short(float(r.omzet)), int(r.pesanan), int(r.pelanggan)]
                for r in prov.itertuples()
            ]
            map_col, bar_col = st.columns([1.45, 1], gap="small")
            with map_col:
                fig = go.Figure()
                fig.add_trace(
                    go.Choropleth(
                        geojson=geo,
                        locations=features,
                        z=[0] * len(features),
                        featureidkey="properties.shapeName",
                        colorscale=[[0, "#EDF1F6"], [1, "#EDF1F6"]],
                        zmin=0,
                        zmax=1,
                        showscale=False,
                        marker_line_color="#FFFFFF",
                        marker_line_width=0.5,
                        hoverinfo="skip",
                    )
                )
                fig.add_trace(
                    go.Choropleth(
                        geojson=geo,
                        locations=list(prov["peta"]),
                        z=[float(v) / unit for v in prov["omzet"]],
                        featureidkey="properties.shapeName",
                        colorscale=[[i / (len(MAP_RAMP) - 1), c] for i, c in enumerate(MAP_RAMP)],
                        zmin=0,
                        zmax=maxv,
                        marker_line_color="#FFFFFF",
                        marker_line_width=0.7,
                        customdata=hover,
                        hovertemplate=(
                            "<b>%{customdata[0]}</b><br>%{customdata[1]}"
                            "<br>%{customdata[2]} pesanan<br>%{customdata[3]} pelanggan<extra></extra>"
                        ),
                        colorbar=dict(
                            thickness=9,
                            len=0.62,
                            outlinewidth=0,
                            tickfont=dict(size=9),
                            title=dict(text=f"Rp {unit_label}", font=dict(size=9), side="top"),
                            tickvals=[0, maxv / 2, maxv],
                            ticktext=[D.fmt_num(v, unit_dec) for v in (0, maxv / 2, maxv)],
                        ),
                    )
                )
                fig.update_geos(
                    visible=False,
                    bgcolor="rgba(0,0,0,0)",
                    projection_type="mercator",
                    **PROVINCE_VIEW[region],
                )
                fig.update_layout(
                    height=300,
                    margin=dict(l=0, r=0, t=6, b=0),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter, sans-serif", size=11, color=C["muted"]),
                )
                st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)

            with bar_col:
                top8 = prov.head(8).sort_values("omzet")
                xmax = max(float(top8["omzet"].max()) / unit * 1.85, 0.1)
                ticks = nice_ticks(xmax)
                fig = go.Figure(
                    go.Bar(
                        x=[float(v) / unit for v in top8["omzet"]],
                        y=list(top8["provinsi"]),
                        orientation="h",
                        marker_color=C["primary"],
                        text=[D.fmt_rp_short(float(v)) for v in top8["omzet"]],
                        textposition="outside",
                        textfont=dict(size=10, color=C["ink"]),
                        hovertemplate="%{y}<br>Rp%{x:.2f} " + unit_label + "<extra></extra>",
                    )
                )
                fig.update_xaxes(
                    range=[0, xmax],
                    title=dict(text=f"Rp {unit_label}", font=dict(size=9, color=C["muted"])),
                    tickvals=ticks,
                    ticktext=[D.fmt_num(v, unit_dec) for v in ticks],
                    tickfont=dict(size=9),
                )
                fig.update_yaxes(tickfont=dict(size=10.5, color=C["ink"]))
                st.plotly_chart(base_fig(fig, 300), width="stretch", config=PLOTLY_CONFIG)

    # ------------------------------------------------------------ struktur pesanan
    st.markdown('<p class="section-label">Struktur Pesanan</p>', unsafe_allow_html=True)
    r_ob, r_jd = st.columns([1.35, 1], gap="small")

    with r_ob:
        with st.container(border=True, key="panel_orderband"):
            st.markdown(T.chart_head("Distribusi nilai pesanan"), unsafe_allow_html=True)
            if order_bands.empty or int(order_bands["current"].sum()) == 0:
                st.info("Tidak ada transaksi pada kombinasi filter ini.")
            else:
                bands = list(order_bands["band"])[::-1]
                curr = list(order_bands["current"])[::-1]
                prev = list(order_bands["previous"])[::-1]
                fig = go.Figure()
                if compare:
                    fig.add_trace(
                        go.Bar(
                            x=prev,
                            y=bands,
                            orientation="h",
                            name=str(prev_year),
                            marker_color=C["compare"],
                            text=prev,
                            textposition="outside",
                            textfont=dict(size=9, color=C["muted"]),
                            hovertemplate="%{y}<br>%{x} pesanan<extra></extra>",
                        )
                    )
                fig.add_trace(
                    go.Bar(
                        x=curr,
                        y=bands,
                        orientation="h",
                        name=str(focus_year),
                        marker_color=C["primary"],
                        text=curr,
                        textposition="outside",
                        textfont=dict(size=9, color=C["ink"]),
                        hovertemplate="%{y}<br>%{x} pesanan<extra></extra>",
                    )
                )
                fig.update_xaxes(
                    title=dict(text="Jumlah pesanan", font=dict(size=9, color=C["muted"])),
                    range=[0, max(max(curr), max(prev)) * 1.35 if max(max(curr), max(prev)) else 5],
                )
                fig.update_yaxes(tickfont=dict(size=10))
                fig = base_fig(fig, 275)
                if compare:
                    fig.update_layout(
                        showlegend=True,
                        margin=dict(t=40),
                        legend=dict(
                            orientation="h",
                            y=1.12,
                            x=0,
                            font=dict(size=9),
                            bgcolor="rgba(0,0,0,0)",
                        ),
                    )
                st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)

    with r_jd:
        with st.container(border=True, key="panel_jenisorder"):
            if compare and len(prev_orders) and len(curr_orders):
                delta = curr_orders.subtract(prev_orders, fill_value=0).sort_values(ascending=False)
                st.markdown(
                    T.chart_head("Perubahan pesanan per jenis"),
                    unsafe_allow_html=True,
                )
                colors = [C["bad"] if v < 0 else C["primary"] for v in delta.values]
                labels = []
                for jenis_name, value in delta.items():
                    base = int(prev_orders.get(jenis_name, 0))
                    pct = (value / base * 100) if base else 0.0
                    labels.append(f"{int(value):+d} ({pct:+.1f}%)".replace(".", ","))
                fig = go.Figure(
                    go.Bar(
                        x=list(delta.values),
                        y=list(delta.index),
                        orientation="h",
                        marker_color=colors,
                        text=labels,
                        textposition="outside",
                        textfont=dict(size=9.5, color=C["ink"]),
                        hovertemplate="%{y}<br>%{x:+d} pesanan<extra></extra>",
                    )
                )
                fig.add_vline(x=0, line_color=C["axis"], line_width=1)
                lo = min(float(delta.min()), 0)
                hi = max(float(delta.max()), 0)
                xlo = lo * 1.9 if lo < 0 else 0
                xhi = hi * 1.6 if hi > 0 else 0
                if xlo == 0 and xhi == 0:
                    xlo, xhi = -1, 1
                fig.update_xaxes(
                    range=[xlo, xhi],
                    title=dict(text="Perubahan pesanan", font=dict(size=9, color=C["muted"])),
                    tickfont=dict(size=9),
                )
                fig.update_yaxes(tickfont=dict(size=10))
                st.plotly_chart(base_fig(fig, 275), width="stretch", config=PLOTLY_CONFIG)
            else:
                st.markdown(
                    T.chart_head("Pesanan per jenis pelanggan"),
                    unsafe_allow_html=True,
                )
                if len(curr_orders) == 0:
                    st.info("Tidak ada transaksi pada kombinasi filter ini.")
                else:
                    g = curr_orders.sort_values()
                    fig = go.Figure(
                        go.Bar(
                            x=list(g.values),
                            y=list(g.index),
                            orientation="h",
                            marker_color=C["primary"],
                            text=list(g.values),
                            textposition="outside",
                            textfont=dict(size=9.5, color=C["ink"]),
                            hovertemplate="%{y}<br>%{x} pesanan<extra></extra>",
                        )
                    )
                    fig.update_xaxes(
                        title=dict(text="Jumlah pesanan", font=dict(size=9, color=C["muted"])),
                        range=[0, max(float(g.max()) * 1.35, 5)],
                    )
                    fig.update_yaxes(tickfont=dict(size=10))
                    st.plotly_chart(base_fig(fig, 275), width="stretch", config=PLOTLY_CONFIG)

    # ------------------------------------------------------------ pelanggan
    st.markdown('<p class="section-label">Pelanggan</p>', unsafe_allow_html=True)
    r2a, r2b = st.columns([1, 1.6], gap="small")

    with r2a:
        with st.container(border=True, key="panel_churn"):
            cm = D.churn_monthly()
            last_rate = float(cm["rate_pct"].iloc[-1])
            st.markdown(
                T.chart_head("Churn kumulatif"),
                unsafe_allow_html=True,
            )
            fig = go.Figure(
                go.Scatter(
                    x=list(cm["bulan"]),
                    y=list(cm["rate_pct"]),
                    mode="lines",
                    line=dict(color=C["primary"], width=2.4),
                    hovertemplate="%{x|%b %Y}<br>Churn kumulatif %{y:.1f}%<extra></extra>",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=[cm["bulan"].iloc[-1]],
                    y=[last_rate],
                    mode="markers",
                    marker=dict(color=C["bad"] if last_rate >= THRESHOLDS["churn_bad"] else C["primary"], size=7),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )
            fig.add_hline(
                y=THRESHOLDS["churn_bad"],
                line_dash="dot",
                line_color=C["bad"],
                line_width=1,
            )
            fig.add_annotation(
                x=cm["bulan"].iloc[-1],
                y=THRESHOLDS["churn_bad"],
                text="15%",
                showarrow=False,
                yshift=10,
                xanchor="right",
                font=dict(size=9, color=C["bad_text"]),
            )
            fig.update_yaxes(ticksuffix="%", tickformat=",.0f", range=[0, max(last_rate * 1.18, 18)])
            st.plotly_chart(base_fig(fig, 260), width="stretch", config=PLOTLY_CONFIG)

    with r2b:
        with st.container(border=True, key="panel_type"):
            cs_type = D.filter_dims(D.churn_scores(), region, "Semua jenis", segmen, with_jenis=False)
            g = D.churn_by_jenis(cs_type)
            if len(g) == 0:
                st.markdown(
                    T.chart_head("Churn per jenis pelanggan"),
                    unsafe_allow_html=True,
                )
                st.info("Tidak ada pelanggan pada kombinasi filter ini.")
            else:
                st.markdown(
                    T.chart_head("Churn per jenis pelanggan"),
                    unsafe_allow_html=True,
                )
                g = g.sort_values("rate", ascending=True)
                colors = [
                    C["bad"] if r >= THRESHOLDS["churn_bad"] else C["warn"] if r >= THRESHOLDS["churn_warn"] else C["primary"]
                    for r in g["rate"]
                ]
                labels = [
                    f"{D.fmt_pct(r, 1)}, {c} dari {n}"
                    for r, c, n in zip(g["rate"], g["churn"], g["n"])
                ]
                fig = go.Figure(
                    go.Bar(
                        x=list(g["rate"]),
                        y=list(g["jenis_pelanggan"]),
                        orientation="h",
                        marker_color=colors,
                        text=labels,
                        textposition="outside",
                        textfont=dict(size=10, color=C["ink"]),
                        hovertemplate="%{y}<br>Churn %{x:.1f}%<extra></extra>",
                    )
                )
                xmax = max(float(g["rate"].max()) * 1.95, 20)
                fig.update_xaxes(range=[-2, xmax], ticksuffix="%", tickformat=",.0f")
                fig.update_yaxes(tickfont=dict(size=11, color=C["ink"]))
                st.plotly_chart(base_fig(fig, 260), width="stretch", config=PLOTLY_CONFIG)

    st.write("")

    # ------------------------------------------------------------ konsentrasi
    r_par, r_acc = st.columns([1.5, 1], gap="small")

    with r_par:
        with st.container(border=True, key="panel_pareto"):
            st.markdown(
                T.chart_head("Konsentrasi omzet pelanggan"),
                unsafe_allow_html=True,
            )
            if par.empty:
                st.info("Tidak ada transaksi pada kombinasi filter ini.")
            else:
                marker_color = (
                    C["bad"] if cum20 >= THRESHOLDS["concentration_bad"]
                    else C["warn"] if cum20 >= THRESHOLDS["concentration_warn"]
                    else C["primary"]
                )
                fig = go.Figure(
                    go.Scatter(
                        x=list(par["persentil"]),
                        y=list(par["kumulatif"]),
                        mode="lines",
                        line=dict(color=C["primary"], width=2.4),
                        fill="tozeroy",
                        fillcolor="rgba(43,92,143,0.10)",
                        hovertemplate="%{x:.0f}% pelanggan<br>%{y:.1f}% omzet<extra></extra>",
                    )
                )
                fig.add_vline(x=20, line_dash="dot", line_color=C["axis"], line_width=1)
                fig.add_hline(y=cum20, line_dash="dot", line_color=C["axis"], line_width=1)
                fig.add_trace(
                    go.Scatter(
                        x=[20],
                        y=[cum20],
                        mode="markers",
                        marker=dict(color=marker_color, size=8),
                        hoverinfo="skip",
                        showlegend=False,
                    )
                )
                fig.add_annotation(
                    x=20,
                    y=cum20,
                    text=f"20% pelanggan = {D.fmt_pct(cum20, 0)} omzet",
                    showarrow=True,
                    arrowhead=0,
                    ax=76,
                    ay=-30,
                    font=dict(size=10, color=C["ink"]),
                    bgcolor=C["surface"],
                    bordercolor=C["border"],
                    borderwidth=1,
                )
                fig.update_xaxes(
                    range=[0, 100],
                    ticksuffix="%",
                    title=dict(text="Persentase pelanggan", font=dict(size=9, color=C["muted"])),
                )
                fig.update_yaxes(
                    range=[0, 100],
                    ticksuffix="%",
                    title=dict(text="Kumulatif omzet", font=dict(size=9, color=C["muted"])),
                )
                st.plotly_chart(base_fig(fig, 260), width="stretch", config=PLOTLY_CONFIG)

    with r_acc:
        with st.container(border=True, key="panel_accounts"):
            if par.empty:
                st.markdown(
                    T.chart_head("Pelanggan teratas"),
                    unsafe_allow_html=True,
                )
                st.info("Tidak ada transaksi pada kombinasi filter ini.")
            else:
                names = D.churn_scores()[["id_pelanggan", "nama_pelanggan", "segmen"]]
                top5 = par.head(5).merge(names, on="id_pelanggan", how="left")
                top5["nama"] = top5["nama_pelanggan"].fillna(top5["id_pelanggan"])
                total_share = float(top5["share"].sum())
                total_omzet = float(top5["omzet"].sum())
                st.markdown(
                    T.chart_head("Pelanggan teratas"),
                    unsafe_allow_html=True,
                )
                max_share = float(top5["share"].max()) if len(top5) else 1.0
                rows = []
                for _, r in top5.iterrows():
                    share = float(r["share"])
                    width = share / max_share * 100 if max_share else 0
                    flag = '<span class="share-flag">&gt;10%</span>' if share >= THRESHOLDS["customer_share_warn"] else ""
                    rows.append(
                        f"<tr><td>{r['nama']}</td><td>{r['segmen']}</td>"
                        f"<td>{D.fmt_rp(float(r['omzet']))}</td>"
                        f"<td><div class='share-wrap'><div class='share-track'>"
                        f"<span class='share-fill' style='width:{width:.0f}%'></span></div>"
                        f"{D.fmt_pct(share, 1)}{flag}</div></td></tr>"
                    )
                rows.append(
                    "<tr style='font-weight:700'>"
                    f"<td>{len(top5)} teratas</td><td></td>"
                    f"<td>{D.fmt_rp(total_omzet)}</td>"
                    f"<td>{D.fmt_pct(total_share, 1)}</td></tr>"
                )
                st.markdown(
                    """
                    <table class="metric-table">
                      <thead><tr><th>Pelanggan</th><th>Segmen</th><th>Omzet</th><th>Porsi</th></tr></thead>
                      <tbody>
                    """
                    + "".join(rows)
                    + "</tbody></table>",
                    unsafe_allow_html=True,
                )

else:
    I.render(region, jenis, segmen)
