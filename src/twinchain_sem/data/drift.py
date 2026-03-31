from typing import List, Dict

import numpy as np
import pandas as pd


def _feature_columns(df: pd.DataFrame):
    return [c for c in df.columns if c.startswith("f")]


def gradual_wear(df: pd.DataFrame, start_frac: float, end_frac: float, delta_alpha: float) -> pd.DataFrame:
    out = df.copy()
    n = len(out)
    s = int(start_frac * n)
    e = max(s + 1, int(end_frac * n))
    ramp = np.linspace(0.0, delta_alpha, e - s)
    out.loc[s:e - 1, "health"] = np.maximum(0.0, out.loc[s:e - 1, "health"].to_numpy() - ramp)
    return out


def regime_switch(df: pd.DataFrame, epoch_frac: float, from_regime: int, to_regime: int) -> pd.DataFrame:
    out = df.copy()
    n = len(out)
    tau = int(epoch_frac * n)
    mask = out.index >= tau
    out.loc[mask, "regime"] = int(to_regime)
    feat_cols = _feature_columns(out)
    if feat_cols:
        out.loc[mask, feat_cols] = out.loc[mask, feat_cols].to_numpy() * 1.05 + 0.10
    return out


def abrupt(df: pd.DataFrame, epoch_frac: float, magnitude: float, affected_dims: int, seed: int) -> pd.DataFrame:
    out = df.copy()
    n = len(out)
    tau = int(epoch_frac * n)
    feat_cols = _feature_columns(out)
    rng = np.random.default_rng(seed)
    chosen = feat_cols[: min(affected_dims, len(feat_cols))]
    if chosen:
        delta = rng.normal(loc=magnitude, scale=0.05, size=(n - tau, len(chosen)))
        out.loc[out.index >= tau, chosen] = out.loc[out.index >= tau, chosen].to_numpy() + delta
    out.loc[out.index >= tau, "health"] = np.minimum(1.0, out.loc[out.index >= tau, "health"] + 0.15)
    return out


def apply_events(df: pd.DataFrame, events: List[Dict], seed: int) -> pd.DataFrame:
    out = df.copy()
    local_seed = seed
    for event in events:
        kind = event["kind"]
        if kind == "gradual_wear":
            out = gradual_wear(out, float(event["start_frac"]), float(event["end_frac"]), float(event["delta_alpha"]))
        elif kind == "regime_switch":
            out = regime_switch(out, float(event["epoch_frac"]), int(event["from_regime"]), int(event["to_regime"]))
        elif kind == "abrupt":
            out = abrupt(
                out,
                epoch_frac=float(event["epoch_frac"]),
                magnitude=float(event["magnitude"]),
                affected_dims=int(event["affected_dims"]),
                seed=local_seed,
            )
            local_seed += 1
        else:
            raise ValueError(f"Unsupported event kind: {kind}")
    return out