#!/usr/bin/env bash
set -euo pipefail
python -m src.twinchain_sem.accounting.payload --config configs/payload_profiles.yaml
