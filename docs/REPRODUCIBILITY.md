# Reproducibility Notes

## Determinism
Use the same values from `configs/seeds.yaml` for:
- Python random,
- NumPy random,
- any framework-side RNGs in the main project.

## Data split
Use contiguous 60/20/20 train/validation/test splits.
Inject drift only into validation/test segments.

## Raw upload convention
The supplementary package assumes a 64-dimensional raw feature vector with float32 transport.
Therefore raw upload = 64 * 4 = 256 bytes/update.

## Stress grid
The bandwidth-loss grid follows the supplementary appendix exactly:
- 1 Mbps, 256 kbps, 64 kbps
- 0%, 5%, 10% packet loss