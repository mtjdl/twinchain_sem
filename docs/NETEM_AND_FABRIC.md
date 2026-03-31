# NETEM and Fabric Notes

## tc netem
The helper script `scripts/apply_netem_profile.sh` maps named profiles from
`configs/network_profiles.yaml` into explicit `tc` commands.

## Fabric note
This repository documents the fields that must be committed on-chain for the
appendix claims:
- version_id
- manifest hash
- manifest pointer
- payload budget tag
- update-form tag
- timestamp

It does **not** claim to be a complete production Fabric deployment.
Instead, it provides a scaffold that can be aligned with the authors' full
project-specific network.