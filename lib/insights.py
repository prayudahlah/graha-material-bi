from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import data as D
from . import theme as T
from .charts import PLOTLY_CONFIG, base_fig
from .tokens import COLORS as C, THRESHOLDS

MONTH_ID = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
            7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}

BAND_ORDER = ["Tinggi", "Sedang", "Rendah", "Win-back"]
BAND_COLORS = {
    "Tinggi": C["bad"],
    "Sedang": C["warn"],
    "Rendah": C["primary"],
    "Win-back": C["compare"],
}

DRIVER_LABELS = {
    "recency_hari": "Hari sejak order terakhir",
    "late_rate_12": "Keterlambatan 12 bulan",
    "parah_rate_12": "Terlambat >3 hari",
    "retur_rate_12": "Retur 12 bulan",
    "order_6": "Pesanan 6 bulan",
    "omzet_6": "Omzet 6 bulan",
}
DRIVER_ORDER = list(DRIVER_LABELS)

MODEL_LABELS = {
    "ensamble": "Ensambel",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "logistik": "Logistik",
    "sarima": "SARIMA",
    "naive_seasonal": "Seasonal naive",
    "regresi_musiman": "Regresi musiman",
    "xgboost_lag": "XGBoost lag",
    "ets": "ETS",
    "ets_48": "ETS 48",
}
def _month_label(ts: pd.Timestamp) -> str:
    return f"{MONTH_ID[ts.month]} {ts.year}"


def render(region: str, jenis: str, segmen: str) -> None:
    churn_tab, forecast_tab = st.tabs(["Churn", "Forecast"])

    with churn_tab:
        _render_churn(region, jenis, segmen)
    with forecast_tab:
        _render_forecast()


def _render_churn(region: str, jenis: str, segmen: str) -> None:
    cs = D.filter_dims(D.churn_scores(), region, jenis, segmen)
    active, churn_n, churn_rate, total = D.snapshot(cs)
    high = cs[cs["band_kuantil"] == "Tinggi"] if len(cs) else cs
    high_rev = float(high["omzet_12"].sum()) if len(high) else 0.0

    if total == 0:
        churn_tone = "neutral"
        churn_sub = "0 pelanggan pada filter ini"
    else:
        if churn_rate >= THRESHOLDS["churn_bad"]:
            churn_tone = "bad"
        elif churn_rate >= THRESHOLDS["churn_warn"]:
            churn_tone = "warn"
        else:
            churn_tone = "good"
        churn_sub = f"{churn_n} dari {total} pelanggan"

    c1, c2, c3, c4 = st.columns(4, gap="small")
    with c1:
        st.markdown(
            T.kpi_card(
                "Churn rate",
                D.fmt_pct(churn_rate, 1),
                sub=churn_sub,
                tone=churn_tone,
            ),
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(T.kpi_card("Pelanggan aktif", D.fmt_num(active)), unsafe_allow_html=True)
    with c3:
        st.markdown(T.kpi_card("Risiko tinggi", D.fmt_num(len(high))), unsafe_allow_html=True)
    with c4:
        st.markdown(
            T.kpi_card(
                "Omzet berisiko",
                D.fmt_rp(high_rev),
                sub=f"dari {len(high)} pelanggan risiko tinggi",
            ),
            unsafe_allow_html=True,
        )

    st.write("")

    r1, r2 = st.columns([1.6, 1], gap="small")

    with r1:
        with st.container(border=True, key="p2_scatter"):
            st.markdown(
                T.chart_head("Peta risiko pelanggan"),
                unsafe_allow_html=True,
            )
            act = cs[cs["status"] == "Aktif"] if len(cs) else cs
            if len(act) == 0:
                st.info("Tidak ada pelanggan aktif pada kombinasi filter ini.")
            else:
                fig = go.Figure()
                for band in ["Tinggi", "Sedang", "Rendah"]:
                    d = act[act["band_kuantil"] == band]
                    if len(d) == 0:
                        continue
                    fig.add_trace(
                        go.Scatter(
                            x=d["recency_hari"],
                            y=d["omzet_12"] / 1e6,
                            mode="markers",
                            name=band,
                            marker=dict(color=BAND_COLORS[band], size=8, line=dict(width=0)),
                            hovertemplate="%{customdata}<br>%{x} hari<br>Rp%{y:,.0f} juta<extra></extra>",
                            customdata=d["nama_pelanggan"],
                        )
                    )
                fig.update_xaxes(title=dict(text="Hari sejak order terakhir", font=dict(size=10)))
                fig.update_yaxes(
                    title=dict(text="Omzet 12 bulan (Rp juta)", font=dict(size=10)),
                    tickprefix="Rp",
                    ticksuffix=" juta",
                    tickformat=",.0f",
                )
                fig = base_fig(fig, 285)
                fig.update_layout(
                    showlegend=True,
                    margin=dict(t=48),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        x=0,
                        xanchor="left",
                        font=dict(size=9),
                        bgcolor="rgba(0,0,0,0)",
                    ),
                )
                st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)

    with r2:
        with st.container(border=True, key="p2_bands"):
            st.markdown(
                T.chart_head("Distribusi pita risiko"),
                unsafe_allow_html=True,
            )
            if len(cs) == 0:
                st.info("Tidak ada pelanggan pada kombinasi filter ini.")
            else:
                counts = cs["band_kuantil"].value_counts().reindex(BAND_ORDER).fillna(0).astype(int)
                fig = go.Figure(
                    go.Bar(
                        x=BAND_ORDER,
                        y=counts.values,
                        marker_color=[BAND_COLORS[b] for b in BAND_ORDER],
                        text=counts.values,
                        textposition="outside",
                        textfont=dict(size=11, color=C["ink"]),
                        hovertemplate="%{x}: %{y} pelanggan<extra></extra>",
                    )
                )
                fig.update_yaxes(showticklabels=False, showgrid=False, range=[0, max(int(counts.max()) * 1.25, 1)])
                fig.update_xaxes(tickfont=dict(size=10))
                st.plotly_chart(base_fig(fig, 260), width="stretch", config=PLOTLY_CONFIG)

    st.write("")

    r3, r4 = st.columns([1.15, 1], gap="small")

    with r3:
        with st.container(border=True, key="p2_drivers"):
            drv = D.churn_drivers()
            drv = drv[drv["metrik"].isin(DRIVER_ORDER)].copy()
            drv["label"] = drv["metrik"].map(DRIVER_LABELS)
            drv["pct"] = drv["selisih_relatif"] * 100
            drv = drv.sort_values("pct")
            st.markdown(
                T.chart_head("Pemicu churn"),
                unsafe_allow_html=True,
            )
            if len(drv) == 0:
                st.info("Data pemicu belum tersedia.")
            else:
                colors = [C["bad"] if v > 0 else C["primary"] for v in drv["pct"]]
                fig = go.Figure(
                    go.Bar(
                        x=list(drv["pct"]),
                        y=list(drv["label"]),
                        orientation="h",
                        marker_color=colors,
                        text=[f"{v:+.0f}%" for v in drv["pct"]],
                        textposition="outside",
                        textfont=dict(size=10, color=C["ink"]),
                        hovertemplate="%{y}<br>%{x:+.1f}%<extra></extra>",
                    )
                )
                fig.add_vline(x=0, line_color=C["axis"], line_width=1)
                lo = min(float(drv["pct"].min()), 0)
                hi = max(float(drv["pct"].max()), 0)
                fig.update_xaxes(range=[lo * 1.9 if lo < 0 else 0, hi * 1.35 if hi > 0 else 0], ticksuffix="%")
                fig.update_yaxes(tickfont=dict(size=10))
                st.plotly_chart(base_fig(fig, 270), width="stretch", config=PLOTLY_CONFIG)

    with r4:
        with st.container(border=True, key="p2_segments"):
            if len(cs) == 0:
                st.markdown(
                    T.chart_head("Churn per segmen"),
                    unsafe_allow_html=True,
                )
                st.info("Tidak ada pelanggan pada kombinasi filter ini.")
            else:
                g = (
                    cs.groupby("segmen", as_index=False)
                    .agg(n=("id_pelanggan", "count"), churn=("status", lambda s: int((s == "Win-back").sum())))
                )
                g["rate"] = g.apply(lambda r: (r["churn"] / r["n"] * 100) if r["n"] else 0.0, axis=1)
                g = g.sort_values("rate")
                st.markdown(
                    T.chart_head("Churn per segmen"),
                    unsafe_allow_html=True,
                )
                colors = [
                    C["bad"] if r >= THRESHOLDS["churn_bad"]
                    else C["warn"] if r >= THRESHOLDS["churn_warn"]
                    else C["primary"]
                    for r in g["rate"]
                ]
                fig = go.Figure(
                    go.Bar(
                        x=list(g["rate"]),
                        y=list(g["segmen"]),
                        orientation="h",
                        marker_color=colors,
                        text=[f"{D.fmt_pct(r, 1)}, {c} dari {n}" for r, c, n in zip(g["rate"], g["churn"], g["n"])],
                        textposition="outside",
                        textfont=dict(size=10, color=C["ink"]),
                        hovertemplate="%{y}<br>%{x:.1f}%<extra></extra>",
                    )
                )
                fig.update_xaxes(
                    range=[-2, max(float(g["rate"].max()) * 2.0, 20.0)],
                    ticksuffix="%",
                )
                fig.update_yaxes(tickfont=dict(size=10))
                st.plotly_chart(base_fig(fig, 270), width="stretch", config=PLOTLY_CONFIG)

    st.write("")

    with st.container(border=True, key="p2_table"):
        st.markdown(
            T.chart_head("20 pelanggan prioritas"),
            unsafe_allow_html=True,
        )
        top = cs[cs["status"] == "Aktif"].sort_values("peringkat_risiko").head(20).copy() if len(cs) else cs
        if len(top) == 0:
            st.info("Tidak ada pelanggan aktif pada kombinasi filter ini.")
        else:
            top["Omzet 12 bulan"] = top["omzet_12"].map(lambda v: f"Rp{D.fmt_num(float(v))}")
            top["Probabilitas"] = top["prob_ensamble"].map(lambda v: f"{float(v):.2f}".replace(".", ","))
            table = top[
                ["nama_pelanggan", "jenis_pelanggan", "segmen", "region", "recency_hari",
                 "Omzet 12 bulan", "Probabilitas", "band_kuantil"]
            ].rename(
                columns={
                    "nama_pelanggan": "Pelanggan",
                    "jenis_pelanggan": "Jenis",
                    "segmen": "Segmen",
                    "region": "Region",
                    "recency_hari": "Hari sejak order",
                    "band_kuantil": "Pita",
                }
            )
            st.dataframe(
                table,
                hide_index=True,
                width="stretch",
                height=700,
            )
            st.download_button(
                "Unduh CSV",
                data=table.to_csv(index=False).encode("utf-8"),
                file_name="pelanggan_prioritas.csv",
                mime="text/csv",
            )


def _render_forecast() -> None:
    fv = D.forecast_values()
    pred = fv[(fv["seri"] == "omzet") & (fv["model"] == "sarima") & (fv["jenis"] == "prediksi")]
    p6 = pred[pred["horizon_ke"] <= 6].copy()
    p12 = pred[pred["horizon_ke"] <= 12].copy()
    rec = D.forecast_recommendation()
    wape_row = rec[(rec["seri"] == "omzet") & (rec["model"] == "sarima")]
    wape = float(wape_row["wape"].iloc[0]) if len(wape_row) else 0.0
    scenario = D.forecast_scenario()
    s20 = scenario[scenario["skenario"].str.contains("20%")]
    s20_val = float(s20["tambahan_omzet_12_bulan"].iloc[0]) if len(s20) else 0.0

    c1, c2, c3, c4 = st.columns(4, gap="small")
    with c1:
        st.markdown(T.kpi_card("Ramalan 6 bulan", D.fmt_rp(float(p6["nilai"].sum()))), unsafe_allow_html=True)
    with c2:
        st.markdown(T.kpi_card("Ramalan 12 bulan", D.fmt_rp(float(p12["nilai"].sum()))), unsafe_allow_html=True)
    with c3:
        st.markdown(T.kpi_card("WAPE omzet", D.fmt_pct(wape, 2)), unsafe_allow_html=True)
    with c4:
        st.markdown(T.kpi_card("Skenario retensi 20%", f"+{D.fmt_rp(s20_val)}"), unsafe_allow_html=True)

    st.write("")

    with st.container(border=True, key="p2_forecast"):
        st.markdown(
            T.chart_head("Aktual dan ramalan omzet"),
            unsafe_allow_html=True,
        )
        act = fv[(fv["seri"] == "omzet") & (fv["jenis"] == "aktual")].tail(24)
        anchor = act.tail(1)
        band_x = list(anchor["bulan"]) + list(p6["bulan"])
        anchor_y = list(anchor["nilai"] / 1e6)
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=band_x, y=anchor_y + list(p6["hi95"] / 1e6),
                mode="lines", line=dict(width=0), showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=band_x, y=anchor_y + list(p6["lo95"] / 1e6),
                mode="lines", line=dict(width=0),
                fill="tonexty", fillcolor="rgba(43,92,143,0.08)", showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=band_x, y=anchor_y + list(p6["hi80"] / 1e6),
                mode="lines", line=dict(width=0), showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=band_x, y=anchor_y + list(p6["lo80"] / 1e6),
                mode="lines", line=dict(width=0),
                fill="tonexty", fillcolor="rgba(43,92,143,0.18)", showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=act["bulan"], y=act["nilai"] / 1e6, mode="lines", name="Aktual",
                line=dict(color=C["compare_dark"], width=2.0),
                hovertemplate="%{x|%b %Y}<br>Rp%{y:,.0f} juta<extra></extra>",
            )
        )
        fx = band_x
        fy = anchor_y + list(p6["nilai"] / 1e6)
        fig.add_trace(
            go.Scatter(
                x=fx, y=fy, mode="lines+markers", name="Ramalan",
                line=dict(color=C["primary"], width=2.4), marker=dict(size=5),
                hovertemplate="%{x|%b %Y}<br>Rp%{y:,.0f} juta<extra></extra>",
            )
        )
        fig.add_vline(x=act["bulan"].max(), line_dash="dot", line_color=C["ink"], line_width=1.2)
        fig.update_yaxes(ticksuffix=" juta", tickprefix="Rp", tickformat=",.0f")
        fig = base_fig(fig, 320)
        fig.update_layout(
            showlegend=True,
            legend=dict(orientation="h", y=1.02, x=0, font=dict(size=10), bgcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)

    st.write("")

    r1, r2 = st.columns([1, 1], gap="small")
    with r1:
        with st.container(border=True, key="p2_wape"):
            st.markdown(
                T.chart_head("Perbandingan WAPE"),
                unsafe_allow_html=True,
            )
            r = rec[rec["seri"] == "omzet"].sort_values("wape")
            fig = go.Figure(
                go.Bar(
                    x=list(r["wape"]),
                    y=[MODEL_LABELS.get(m, m) for m in r["model"]],
                    orientation="h",
                    marker_color=[C["primary"] if m == "sarima" else C["compare"] for m in r["model"]],
                    text=[D.fmt_pct(v, 2) for v in r["wape"]],
                    textposition="outside",
                    textfont=dict(size=10, color=C["ink"]),
                    hovertemplate="%{y}<br>WAPE %{x:.2f}%<extra></extra>",
                )
            )
            fig.update_xaxes(range=[0, max(float(r["wape"].max()) * 1.4, 5)], ticksuffix="%")
            fig.update_yaxes(tickfont=dict(size=10))
            st.plotly_chart(base_fig(fig, 270), width="stretch", config=PLOTLY_CONFIG)

    with r2:
        with st.container(border=True, key="p2_ftable"):
            st.markdown(
                T.chart_head("Ramalan 6 bulan"),
                unsafe_allow_html=True,
            )
            rows = []
            for _, row in p6.iterrows():
                rows.append(
                    f"<tr><td>{_month_label(row['bulan'])}</td>"
                    f"<td>Rp{D.fmt_num(float(row['nilai']))}</td>"
                    f"<td>Rp{D.fmt_num(float(row['lo95']))}</td>"
                    f"<td>Rp{D.fmt_num(float(row['hi95']))}</td></tr>"
                )
            st.markdown(
                """
                <table class="metric-table">
                  <thead><tr><th>Bulan</th><th>Ramalan</th><th>Batas bawah 95%</th><th>Batas atas 95%</th></tr></thead>
                  <tbody>
                """
                + "".join(rows)
                + "</tbody></table>",
                unsafe_allow_html=True,
            )

    st.write("")

    with st.container(border=True, key="p2_season"):
        seas = D.forecast_seasonality()
        peak = int(seas.loc[seas["omzet"].idxmax(), "bulan"])
        trough = int(seas.loc[seas["omzet"].idxmin(), "bulan"])
        st.markdown(
            T.chart_head("Pola musiman omzet"),
            unsafe_allow_html=True,
        )
        colors = [
            C["primary_dark"] if int(m) == peak else C["compare"] if int(m) == trough else C["primary"]
            for m in seas["bulan"]
        ]
        fig = go.Figure(
            go.Bar(
                x=[MONTH_ID[int(m)] for m in seas["bulan"]],
                y=list(seas["omzet"]),
                marker_color=colors,
                text=[f"{v:.2f}".replace(".", ",") for v in seas["omzet"]],
                textposition="outside",
                textfont=dict(size=9, color=C["ink"]),
                hovertemplate="%{x}<br>Indeks %{y:.2f}<extra></extra>",
            )
        )
        fig.add_hline(y=1.0, line_dash="dot", line_color=C["axis"], line_width=1)
        ymax = max(float(seas["omzet"].max()) * 1.18, 1.05)
        yticks = [v for v in (0, 0.5, 1.0, 1.5) if v <= ymax]
        fig.update_yaxes(
            range=[0, ymax],
            tickvals=yticks,
            ticktext=[f"{v:.2f}".replace(".", ",") for v in yticks],
            title=dict(text="Indeks musiman", font=dict(size=9, color=C["muted"])),
        )
        fig.update_xaxes(tickfont=dict(size=10))
        st.plotly_chart(base_fig(fig, 240), width="stretch", config=PLOTLY_CONFIG)

    st.write("")

    st.markdown('<p class="section-label">Skenario retensi</p>', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3, gap="small")
    scenarios = [
        ("Pertahankan 10%", 0),
        ("Pertahankan 20%", 1),
        ("Pertahankan 30%", 2),
    ]
    for col, (label, idx) in zip([s1, s2, s3], scenarios):
        row = scenario.iloc[idx]
        with col:
            st.markdown(
                T.kpi_card(
                    label,
                    f"+{D.fmt_rp(float(row['tambahan_omzet_12_bulan']))}",
                    tone="good" if idx == 1 else "neutral",
                ),
                unsafe_allow_html=True,
            )
