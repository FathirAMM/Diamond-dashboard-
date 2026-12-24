"""Data logic for the diamond dashboard: cleaning, filtering and counts (no Dash here)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import pandas as pd

DATA_FILE = Path(__file__).with_name("diamonds.csv")

ORDERS = {
    "color": ["J", "I", "H", "G", "F", "E", "D"],                              # worst -> best
    "clarity": ["I1", "SI2", "SI1", "VS2", "VS1", "VVS2", "VVS1", "IF"],
    "cut": ["Fair", "Good", "Very Good", "Premium", "Ideal"],
}
NUMERIC = ["carat", "depth", "table", "price", "x", "y", "z"]


def load(path=DATA_FILE) -> pd.DataFrame:
    """Read diamonds.csv and remove impossible or extreme rows (same rules as the notebook)."""
    df = pd.read_csv(path)
    df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed") or c == ""], errors="ignore")
    df = df[(df["x"] > 0) & (df["y"] > 0) & (df["z"] > 0)]
    df = df[(df["y"] < 20) & (df["z"] < 10)]
    df = df[df["depth"].between(50, 75, inclusive="neither")]
    df = df[df["table"].between(45, 80, inclusive="neither")]
    return df.reset_index(drop=True)


def apply_filters(df: pd.DataFrame, color="All", cut="All", clarity="All", exclude: Optional[str] = None):
    """Filter by any mix of color/cut/clarity. `exclude` leaves one filter out, so a bar
    chart of that attribute still shows all its values (the notebook did this with eight
    hand-written branches)."""
    for name, value in (("color", color), ("cut", cut), ("clarity", clarity)):
        if name != exclude and value not in (None, "All"):
            df = df[df[name] == value]
    return df


def counts(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Frequency of each value, in quality order, including values with zero rows.

    Works on pandas 1 and 2 (the old rename of 'index' broke on pandas 2)."""
    order = ORDERS.get(column, sorted(df[column].unique()))
    s = df[column].value_counts().reindex(order, fill_value=0)
    return pd.DataFrame({column: s.index, "frequency": s.values})


def price_summary(df: pd.DataFrame) -> Dict[str, Optional[float]]:
    if df.empty:
        return {"count": 0, "min": None, "max": None, "median": None}
    p = df["price"]
    return {"count": int(len(df)), "min": float(p.min()), "max": float(p.max()), "median": float(p.median())}


def correlation(df: pd.DataFrame) -> pd.DataFrame:
    # The notebook called df.corr() on text columns too, which raises on pandas 2.
    return df[NUMERIC].corr()
