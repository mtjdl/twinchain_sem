import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict


def canonical_json_bytes(obj: Dict[str, Any]) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_digest_hex(obj: Dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json_bytes(obj)).hexdigest()


def example_manifest() -> Dict[str, Any]:
    manifest = {
        "version_id": "epoch_0042",
        "asset_group": "turbofan_fd001",
        "payload_budget_bytes": 32,
        "update_form": "semantic",
        "participants": ["edge_01", "edge_02", "edge_05"],
        "aggregator": "trimmed_mean",
        "rul_metric": {"name": "MAE", "value": 8.7},
        "drift_context": {"regime": "abrupt", "event_epoch": 41},
        "model_digest": "sha256:placeholder_model_digest",
        "created_at": "2026-03-31T09:00:00Z",
    }
    manifest["manifest_digest"] = sha256_digest_hex(manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description="Create an example manifest JSON.")
    parser.add_argument("--output", required=True, help="Output JSON file")
    args = parser.parse_args()

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = example_manifest()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()