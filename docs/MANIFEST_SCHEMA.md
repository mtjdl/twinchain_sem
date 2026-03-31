# Manifest Schema

Every off-chain manifest should be canonicalized before hashing.
Recommended fields:

- `version_id`
- `asset_group`
- `payload_budget_bytes`
- `update_form`
- `participants`
- `aggregator`
- `rul_metric`
- `drift_context`
- `model_digest`
- `created_at`

The repository utility computes:

`sha256(canonical_json(manifest))`

and returns a lowercase hexadecimal digest.