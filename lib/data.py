from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
GEO_DIR = DATA_DIR / "geo"
SNAPSHOT = pd.Timestamp("2026-10-31")

PROVINCE_MAP = {
    "DKI Jakarta": "Jakarta Special Capital Region",
    "Jawa Barat": "West Java",
    "Jawa Tengah": "Central Java",
    "Jawa Timur": "East Java",
    "Banten": "Banten",
    "Sulawesi Utara": "North Sulawesi",
    "Sulawesi Selatan": "South Sulawesi",
    "Kalimantan Timur": "East Kalimantan",
    "Kalimantan Selatan": "South Kalimantan",
    "Riau": "Riau",
    "Sumatera Utara": "North Sumatra",
    "Sumatera Barat": "West Sumatra",
    "Sumatera Selatan": "South Sumatra",
}

PERIOD_PRESETS = {
    "2026 YTD (Jan-Okt)": (pd.Timestamp("2026-01-01"), pd.Timestamp("2026-10-31")),
    "2025 penuh (Jan-Des)": (pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31")),
    "2024 penuh (Jan-Des)": (pd.Timestamp("2024-01-01"), pd.Timestamp("2024-12-31")),
    "Seluruh data": (pd.Timestamp("2019-01-01"), pd.Timestamp("2026-10-31")),
}

REGIONS = ["Semua region", "Jawa", "Sumatera", "Kalimantan", "Sulawesi"]
JENIS = ["Semua jenis", "Toko Bangunan", "Kontraktor", "Korporat", "Developer"]
SEGMEN = ["Semua segmen", "Bronze", "Silver", "Gold", "Platinum"]

VALUE_BANDS = [
    ("<Rp2 juta", 0, 2e6),
    ("Rp2-5 juta", 2e6, 5e6),
    ("Rp5-10 juta", 5e6, 10e6),
    ("Rp10-20 juta", 10e6, 20e6),
    (">Rp20 juta", 20e6, float("inf")),
]


@st.cache_data(show_spinner=False)
def transaksi() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "transaksi_analitik.csv")
    df["tanggal_transaksi"] = pd.to_datetime(df["tanggal_transaksi"])
    df["tanggal_kirim"] = pd.to_datetime(df["tanggal_kirim"])
    df["periode_dt"] = pd.to_datetime(df["periode"] + "-01")
    return df


@st.cache_data(show_spinner=False)
def churn_monthly() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "churn_rate_monthly.csv")
    df["bulan"] = pd.to_datetime(df["periode"] + "-01")
    df["rate_pct"] = df["churn_rate"] * 100
    df["baru"] = df["n_churn"].diff().fillna(df["n_churn"]).astype(int)
    return df


@st.cache_data(show_spinner=False)
def churn_scores() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "churn_scores.csv")


@st.cache_data(show_spinner=False)
def segment_risk() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "churn_segment_risk.csv")


def period_months() -> list[str]:
    t = transaksi()
    return sorted(t["periode"].unique().tolist())


def period_bounds(label: str, custom: tuple[str, str] | None = None) -> tuple[pd.Timestamp, pd.Timestamp]:
    if label == "Kustom (rentang bulan)" and custom:
        start = pd.to_datetime(custom[0] + "-01")
        end = pd.to_datetime(custom[1] + "-01") + pd.offsets.MonthEnd(0)
        return start, end
    return PERIOD_PRESETS[label]


def slice_period(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    return df[(df["tanggal_transaksi"] >= start) & (df["tanggal_transaksi"] <= end)]


def filter_dims(
    df: pd.DataFrame,
    region: str,
    jenis: str,
    segmen: str,
    with_jenis: bool = True,
) -> pd.DataFrame:
    out = df
    if region != "Semua region" and "region" in out.columns:
        out = out[out["region"] == region]
    if with_jenis and jenis != "Semua jenis" and "jenis_pelanggan" in out.columns:
        out = out[out["jenis_pelanggan"] == jenis]
    if segmen != "Semua segmen" and "segmen" in out.columns:
        out = out[out["segmen"] == segmen]
    return out


@dataclass(frozen=True)
class PageKpi:
    revenue: float
    orders: int
    aov: float
    late_rate: float | None
    revenue_delta: float | None
    orders_delta: float | None
    aov_delta: float | None
    late_delta_pp: float | None


def _slice_kpi(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> tuple[float, int, float, float | None]:
    selesai = df[df["status_pesanan"] == "Selesai"]
    d = slice_period(selesai, start, end)
    revenue = float(d["omzet"].sum())
    orders = int(d["nomor_pesanan"].nunique())
    aov = revenue / orders if orders else 0.0
    late_rate = float(d["is_terlambat_parah"].mean() * 100) if len(d) else None
    return revenue, orders, aov, late_rate


def page_kpi(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp, compare: bool = True) -> PageKpi:
    revenue, orders, aov, late_rate = _slice_kpi(df, start, end)
    rev_d = ord_d = aov_d = late_d = None
    if compare:
        p_start = start - pd.DateOffset(years=1)
        p_end = end - pd.DateOffset(years=1)
        if p_start >= pd.Timestamp("2019-01-01"):
            p_rev, p_ord, p_aov, p_late = _slice_kpi(df, p_start, p_end)
            rev_d = (revenue - p_rev) / p_rev * 100 if p_rev else None
            ord_d = (orders - p_ord) / p_ord * 100 if p_ord else None
            aov_d = (aov - p_aov) / p_aov * 100 if p_aov else None
            late_d = (late_rate - p_late) if (late_rate is not None and p_late is not None) else None
    return PageKpi(revenue, orders, aov, late_rate, rev_d, ord_d, aov_d, late_d)


def snapshot(df: pd.DataFrame) -> tuple[int, int, float, int]:
    active = int((df["status"] == "Aktif").sum())
    churn = int((df["status"] == "Win-back").sum())
    total = active + churn
    return active, churn, (churn / total * 100 if total else 0.0), total


def churn_by_jenis(df: pd.DataFrame) -> pd.DataFrame:
    g = (
        df.groupby("jenis_pelanggan", as_index=False)
        .agg(n=("id_pelanggan", "count"), churn=("status", lambda s: int((s == "Win-back").sum())))
    )
    g["rate"] = g.apply(lambda r: (r["churn"] / r["n"] * 100) if r["n"] else 0.0, axis=1)
    return g.sort_values("rate", ascending=True)


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    s = df[df["status_pesanan"] == "Selesai"]
    g = s.groupby("periode_dt", as_index=False).agg(omzet=("omzet", "sum"))
    g["juta"] = g["omzet"] / 1e6
    return g


def revenue_per_year(df: pd.DataFrame) -> pd.Series:
    s = df[df["status_pesanan"] == "Selesai"]
    return s.groupby("tahun")["omzet"].sum() / 1e9


def revenue_jan_okt_per_year(df: pd.DataFrame) -> pd.Series:
    s = df[df["status_pesanan"] == "Selesai"]
    s = s[s["tanggal_transaksi"].dt.month <= 10]
    return s.groupby("tahun")["omzet"].sum() / 1e9


def revenue_by_year_for_range(
    df: pd.DataFrame,
    start: pd.Timestamp,
    end: pd.Timestamp,
) -> pd.Series:
    s = df[df["status_pesanan"] == "Selesai"]
    if start.year == end.year:
        months = list(range(start.month, end.month + 1))
        s = s[s["tanggal_transaksi"].dt.month.isin(months)]
    return s.groupby("tahun")["omzet"].sum() / 1e9


def _order_counts_by_band(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> list[int]:
    s = slice_period(df[df["status_pesanan"] == "Selesai"], start, end)
    if s.empty:
        return [0] * len(VALUE_BANDS)
    orders = s.groupby("nomor_pesanan", as_index=False)["omzet"].sum()
    return [
        int(((orders["omzet"] >= lo) & (orders["omzet"] < hi)).sum())
        for _, lo, hi in VALUE_BANDS
    ]


def order_value_bands(
    df: pd.DataFrame,
    start: pd.Timestamp,
    end: pd.Timestamp,
    compare: bool = True,
) -> pd.DataFrame:
    current = _order_counts_by_band(df, start, end)
    previous = [0] * len(VALUE_BANDS)
    if compare:
        p_start = start - pd.DateOffset(years=1)
        p_end = end - pd.DateOffset(years=1)
        if p_start >= pd.Timestamp("2019-01-01"):
            previous = _order_counts_by_band(df, p_start, p_end)
    return pd.DataFrame(
        {
            "band": [b[0] for b in VALUE_BANDS],
            "current": current,
            "previous": previous,
        }
    )


def orders_by_jenis_period(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    s = slice_period(df[df["status_pesanan"] == "Selesai"], start, end)
    if s.empty:
        return pd.Series(dtype=int)
    return s.groupby("jenis_pelanggan")["nomor_pesanan"].nunique()


def fmt_rp(value: float) -> str:
    if value >= 1e12:
        txt, unit = f"{value / 1e12:.2f}", "triliun"
    elif value >= 1e9:
        txt, unit = f"{value / 1e9:.2f}", "miliar"
    elif value >= 1e6:
        txt, unit = f"{value / 1e6:.2f}", "juta"
    elif value >= 1e3:
        txt, unit = f"{value / 1e3:.0f}", "ribu"
    else:
        txt, unit = f"{value:.0f}", ""
    return f"Rp{txt.replace('.', ',')}" + (f" {unit}" if unit else "")


def fmt_rp_short(value: float, decimals: int = 0) -> str:
    if value >= 1e12:
        return f"Rp{fmt_num(value / 1e12, 2)} triliun"
    if value >= 1e9:
        return f"Rp{fmt_num(value / 1e9, 2)} miliar"
    if value >= 1e6:
        return f"Rp{fmt_num(value / 1e6, decimals)} juta"
    if value >= 1e3:
        return f"Rp{fmt_num(value / 1e3, 0)} ribu"
    return f"Rp{fmt_num(value, 0)}"


def fmt_num(value: float, decimals: int = 0) -> str:
    if decimals:
        return f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{value:,.0f}".replace(",", ".")


def fmt_pct(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}%".replace(".", ",")


def fmt_pp(value: float) -> str:
    return f"{value:.2f} poin".replace(".", ",")


@st.cache_data(show_spinner=False)
def churn_drivers() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "churn_drivers.csv")


@st.cache_data(show_spinner=False)
def churn_model_metrics() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "churn_model_metrics.csv")


@st.cache_data(show_spinner=False)
def churn_curve(kind: str) -> pd.DataFrame:
    name = "churn_curve_roc.csv" if kind == "roc" else "churn_curve_pr.csv"
    return pd.read_csv(DATA_DIR / name)


@st.cache_data(show_spinner=False)
def forecast_values() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "forecast_values.csv")
    df["bulan"] = pd.to_datetime(df["bulan"])
    return df


@st.cache_data(show_spinner=False)
def forecast_metrics() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "forecast_metrics.csv")


@st.cache_data(show_spinner=False)
def forecast_recommendation() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "forecast_recommendation.csv")


@st.cache_data(show_spinner=False)
def forecast_scenario() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "forecast_scenario.csv")


@st.cache_data(show_spinner=False)
def forecast_seasonality() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "forecast_seasonality.csv")


@st.cache_data(show_spinner=False)
def geo_provinsi() -> dict:
    with open(GEO_DIR / "indonesia_provinsi.geojson", encoding="utf-8") as f:
        return json.load(f)


def revenue_by_province(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    s = df[df["status_pesanan"] == "Selesai"]
    s = slice_period(s, start, end)
    if s.empty:
        return pd.DataFrame(columns=["provinsi", "peta", "omzet", "miliar", "pesanan", "pelanggan"])
    g = (
        s.groupby("provinsi", as_index=False)
        .agg(
            omzet=("omzet", "sum"),
            pesanan=("nomor_pesanan", "nunique"),
            pelanggan=("id_pelanggan", "nunique"),
        )
        .sort_values("omzet", ascending=False)
    )
    g["peta"] = g["provinsi"].map(PROVINCE_MAP)
    g = g[g["peta"].notna()].copy()
    g["miliar"] = g["omzet"] / 1e9
    return g


def customer_pareto(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    s = df[df["status_pesanan"] == "Selesai"]
    s = slice_period(s, start, end)
    if s.empty:
        return pd.DataFrame(columns=["id_pelanggan", "omzet", "share", "kumulatif", "persentil"])
    g = s.groupby("id_pelanggan", as_index=False)["omzet"].sum().sort_values("omzet", ascending=False)
    total = float(g["omzet"].sum())
    g["share"] = g["omzet"] / total * 100 if total else 0.0
    g["kumulatif"] = g["share"].cumsum()
    g["persentil"] = [i / len(g) * 100 for i in range(1, len(g) + 1)]
    return g

