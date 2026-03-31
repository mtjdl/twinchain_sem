#!/usr/bin/env bash
set -euo pipefail

PROFILE="${1:-nominal}"
DEVICE="${2:-eth0}"

python - <<'PY' "$PROFILE" "$DEVICE"
import sys, yaml
profile = sys.argv[1]
device = sys.argv[2]
with open('configs/network_profiles.yaml', 'r', encoding='utf-8') as f:
    cfg = yaml.safe_load(f)['profiles'][profile]
bw = cfg['bandwidth_kbps']
loss = cfg['loss_percent']
lat = cfg['latency_ms']
burst = cfg['burst_kbit']
print(f"sudo tc qdisc replace dev {device} root handle 1: tbf rate {bw}kbit burst {burst}kbit latency {lat}ms")
print(f"sudo tc qdisc replace dev {device} parent 1:1 handle 10: netem loss {loss}%")
PY
