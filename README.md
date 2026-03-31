# TwinChain-Sem Reproducibility Scaffold

This repository contains the supplementary-material support files for the manuscript:

**Blockchain-Assisted Semantic Twin Updates for Communication-Efficient and Auditable Industrial IoT Digital Twins**

The package focuses on four reproducibility targets:

1. synthetic PdM stream generation for controlled drift experiments,
2. deterministic seed and profile management,
3. payload-accounting utilities for budget-matched comparison,
4. compact provenance-manifest generation and documentation.

## What is included

- A runnable synthetic stream generator (`src/twinchain_sem/data/synthetic_pdm.py`)
- Drift injection helpers (`src/twinchain_sem/data/drift.py`)
- Payload-accounting code (`src/twinchain_sem/accounting/payload.py`)
- Manifest builder and SHA-256 commitment utility (`src/twinchain_sem/provenance/manifest.py`)
- Config files for seeds, drift profiles, network profiles, and budget settings
- Shell scripts that map the appendix settings to reproducible command lines
- Supplementary-document source (`../supplementary/supplementary_material.tex`)

## What is not included

This scaffold is **not** a full release of the authors' complete semantic-twin training/inference pipeline. In particular, the exact TwinChain-Sem encoder/decoder training code, evaluation loop, and ledger deployment scripts may remain in the main project repository. This package is designed so that those components can be dropped in cleanly.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Generate a synthetic stream with logged seeds and drift metadata
python -m src.twinchain_sem.data.synthetic_pdm   --config configs/drift_profiles.yaml   --seeds configs/seeds.yaml   --output examples/synth_run

# Print representative payload accounting at each budget
python -m src.twinchain_sem.accounting.payload   --config configs/payload_profiles.yaml

# Create an example manifest and commitment digest
python -m src.twinchain_sem.provenance.manifest   --output examples/manifest_example.json
```

## Directory layout

```text
configs/                     Reproducibility configuration files
docs/                        Submission-oriented technical notes
scripts/                     Shell helpers for experiment execution
src/twinchain_sem/           Python package
examples/                    Example outputs generated from the scaffold
```

## Recommended integration point

The main project can integrate this scaffold by routing its existing experiment runner through:

- `configs/experiment_grid.yaml` for stress-test enumeration,
- `src/twinchain_sem/accounting/payload.py` before each run,
- `src/twinchain_sem/provenance/manifest.py` after each epoch or evaluation round.

## Citation / submission note

If this repository is made public, keep the supplementary PDF and repository in sync:
- use the same seed file,
- keep the same network-profile names,
- keep the same drift-profile names,
- freeze any CSV or JSON tables used to generate the submitted appendix.