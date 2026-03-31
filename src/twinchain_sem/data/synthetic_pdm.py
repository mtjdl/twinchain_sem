import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import yaml

from src.twinchain_sem.utils.seeding import load_seeds, apply_basic_seeds
from src.twinchain_sem.data.drift import apply_events


@dataclass
class AssetConfig:
    asset_id: str
    length: int
    alpha: float


def _regime_matrices(num_regimes: int, feature_dim: int, rng: np.random.Generator):
    base_latent = 6
    mats = []
    biases = []
    for _ in range(num_regimes):
        mats.append(rng.normal(0.0, 0.6, size=(feature_dim, base_latent)))
        biases.append(rng.normal(0.0, 0.2, size=(feature_dim,)))
    return mats, biases


def build_asset_stream(
    asset_cfg: AssetConfig,
    feature_dim: int,
    sigma_health: float,
    sigma_feature: float,
    omega: float,
    num_regimes: int,
    rng: np.random.Generator,
) -> pd.DataFrame:
    mats, biases = _regime_matrices(num_regimes, feature_dim, rng)
    length = asset_cfg.length
    load = 0.5 + 0.2 * np.sin(np.linspace(0, 3.0, length)) + rng.normal(0, 0.05, size=length)
    regime = np.zeros(length, dtype=int)

    rows = []
    for t in range(length):
        h = max(0.0, 1.0 - asset_cfg.alpha * (t / max(1, length - 1))) + rng.normal(0, sigma_health)
        z = np.array([
            h,
            h ** 2,
            np.sin(omega * t),
            np.cos(omega * t),
            load[t],
            h * load[t],
        ])
        x = mats[regime[t]] @ z + biases[regime[t]] + rng.normal(0, sigma_feature, size=feature_dim)
        row = {
            "asset_id": asset_cfg.asset_id,
            "epoch": t,
            "rul": max(0, length - 1 - t),
            "health": h,
            "load": float(load[t]),
            "regime": int(regime[t]),
        }
        for j in range(feature_dim):
            row[f"f{j:02d}"] = float(x[j])
        rows.append(row)
    return pd.DataFrame(rows)


def generate_dataset(config: Dict, seed_path: str, output_dir: str, profile: str) -> None:
    seeds = load_seeds(seed_path)
    apply_basic_seeds(seeds)
    rng = np.random.default_rng(int(seeds["numpy"]))

    profile_cfg = config[profile]
    feature_dim = int(profile_cfg["feature_dim"])
    num_assets = int(profile_cfg["num_assets"])

    assets = []
    frames = []
    for idx in range(num_assets):
        length = int(rng.integers(profile_cfg["min_length"], profile_cfg["max_length"] + 1))
        alpha = float(rng.uniform(0.9, 1.2))
        cfg = AssetConfig(asset_id=f"asset_{idx:02d}", length=length, alpha=alpha)
        assets.append(cfg)
        df = build_asset_stream(
            asset_cfg=cfg,
            feature_dim=feature_dim,
            sigma_health=float(profile_cfg["sigma_health"]),
            sigma_feature=float(profile_cfg["sigma_feature"]),
            omega=float(profile_cfg["omega"]),
            num_regimes=int(profile_cfg["regimes"]),
            rng=rng,
        )
        df = apply_events(df, profile_cfg["events"], seed=int(seeds["drift_scheduler"]) + idx)
        frames.append(df)

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data = pd.concat(frames, ignore_index=True)
    data.to_csv(out_dir / "synthetic_pdm_stream.csv", index=False)

    meta = {
        "profile": profile,
        "assets": [asdict(a) for a in assets],
        "feature_dim": feature_dim,
        "seed_file": seed_path,
        "events": profile_cfg["events"],
    }
    with open(out_dir / "synthetic_pdm_metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Generate a synthetic PdM stream.")
    parser.add_argument("--config", required=True, help="Path to drift_profiles.yaml")
    parser.add_argument("--seeds", required=True, help="Path to seeds.yaml")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--profile", default="default", help="Profile key in the YAML file")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    generate_dataset(cfg, args.seeds, args.output, args.profile)


if __name__ == "__main__":
    main()