#!/usr/bin/env bash
set -euo pipefail

echo "This scaffold documents the named grid in configs/experiment_grid.yaml."
echo "Connect your main experiment runner here to reproduce Appendix B exactly."
python - <<'PY'
import yaml, json
with open('configs/experiment_grid.yaml', 'r', encoding='utf-8') as f:
    cfg = yaml.safe_load(f)
print(json.dumps(cfg['bandwidth_loss_grid'], indent=2))
PY
