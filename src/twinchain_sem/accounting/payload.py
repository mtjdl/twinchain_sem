import argparse
import json
import math
from typing import Dict, Any

import yaml


def raw_upload_bytes(feature_dim: int, bits_per_value: int) -> int:
    return feature_dim * bits_per_value // 8


def residual_bytes(descriptors: int, bits_per_descriptor: int, header_bytes: int, extra_meta_bytes: int) -> int:
    return header_bytes + descriptors * bits_per_descriptor // 8 + extra_meta_bytes


def pca_bytes(rank: int, bits_per_coeff: int, header_bytes: int, extra_meta_bytes: int) -> int:
    return header_bytes + rank * bits_per_coeff // 8 + extra_meta_bytes


def topk_index_bytes(feature_dim: int) -> int:
    return math.ceil(math.ceil(math.log2(feature_dim)) / 8)


def topk_bytes(k: int, bits_per_value: int, feature_dim: int, header_bytes: int, extra_meta_bytes: int) -> int:
    return header_bytes + k * bits_per_value // 8 + k * topk_index_bytes(feature_dim) + extra_meta_bytes


def quantized_bytes(retained_dim: int, bits_per_value: int, header_bytes: int, scale_bytes: int) -> int:
    return header_bytes + retained_dim * bits_per_value // 8 + scale_bytes


def semantic_bytes(latent_dim: int, bits_per_value: int, header_bytes: int, semantic_meta_bytes: int) -> int:
    return header_bytes + latent_dim * bits_per_value // 8 + semantic_meta_bytes


def build_report(cfg: Dict[str, Any]) -> Dict[str, Any]:
    raw = cfg["raw"]
    budget_cfg = cfg["representative_budget_32"]
    header = int(budget_cfg["header_bytes"])
    methods = budget_cfg["methods"]

    report = {
        "raw_upload_bytes": raw_upload_bytes(int(raw["feature_dim"]), int(raw["bits_per_value"])),
        "representative_budget_32": {
            "residual": residual_bytes(
                int(methods["residual"]["descriptors"]),
                int(methods["residual"]["bits_per_descriptor"]),
                header,
                int(methods["residual"]["extra_meta_bytes"]),
            ),
            "pca": pca_bytes(
                int(methods["pca"]["rank"]),
                int(methods["pca"]["bits_per_coeff"]),
                header,
                int(methods["pca"]["extra_meta_bytes"]),
            ),
            "topk": topk_bytes(
                int(methods["topk"]["k"]),
                int(methods["topk"]["bits_per_value"]),
                int(methods["topk"]["feature_dim"]),
                header,
                int(methods["topk"]["extra_meta_bytes"]),
            ),
            "quantized": quantized_bytes(
                int(methods["quantized"]["retained_dim"]),
                int(methods["quantized"]["bits_per_value"]),
                header,
                int(methods["quantized"]["scale_bytes"]),
            ),
            "semantic": semantic_bytes(
                int(methods["semantic"]["latent_dim"]),
                int(methods["semantic"]["bits_per_value"]),
                header,
                int(methods["semantic"]["semantic_meta_bytes"]),
            ),
        },
        "topk_index_bytes_d64": topk_index_bytes(64),
    }
    return report


def main():
    parser = argparse.ArgumentParser(description="Print payload-accounting examples.")
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    report = build_report(cfg)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()