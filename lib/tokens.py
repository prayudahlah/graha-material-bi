from __future__ import annotations

COLORS = {
    "bg": "#F4F6F9",
    "surface": "#FFFFFF",
    "border": "#E2E6EC",
    "ink": "#0F172A",
    "muted": "#5B6577",
    "primary": "#2B5C8F",
    "primary_dark": "#1E3A5F",
    "primary_soft": "#E6EEF7",
    "compare": "#B6C0CE",
    "compare_soft": "#D7DEE7",
    "compare_dark": "#94A3B8",
    "good": "#0E8F63",
    "good_text": "#087443",
    "bad": "#D92D20",
    "bad_text": "#B42318",
    "bad_tint": "#FEF0EE",
    "warn": "#E8A100",
    "warn_text": "#8A5A00",
    "warn_tint": "#FFF7E6",
    "brand": "#D4601F",
    "brand_soft": "#FBEBDD",
    "grid": "rgba(15,23,42,0.08)",
    "axis": "rgba(15,23,42,0.18)",
    "sidebar": "#0F172A",
    "sidebar_input": "#1B2A3E",
    "sidebar_border": "#334155",
    "sidebar_text": "#F1F5F9",
    "sidebar_muted": "#94A3B8",
}

MAP_RAMP = ["#E6EEF7", "#C9D9EA", "#8FB0D0", "#4F7FAD", "#1E3A5F"]

THRESHOLDS = {
    "churn_bad": 15.0,
    "churn_warn": 8.0,
    "late_bad": 15.0,
    "late_warn": 10.0,
    "concentration_warn": 40.0,
    "concentration_bad": 50.0,
    "customer_share_warn": 10.0,
}
