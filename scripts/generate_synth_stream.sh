#!/usr/bin/env bash
set -euo pipefail

python -m src.twinchain_sem.data.synthetic_pdm   --config configs/drift_profiles.yaml   --seeds configs/seeds.yaml   --output examples/synth_default   --profile default
