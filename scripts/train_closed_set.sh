#!/usr/bin/env bash
# Closed-set training. Produces Table 1, and with a flag, Tables 3, 5 and 6.
#
#   bash scripts/train_closed_set.sh                  # full model  -> Table 1
#   bash scripts/train_closed_set.sh baseline         # reproduced MonoDiff9D baseline
#   bash scripts/train_closed_set.sh --ablation       # cumulative A-D -> Table 3
#   bash scripts/train_closed_set.sh --depth-ref      # O1/O2/O3     -> Table 5
#   bash scripts/train_closed_set.sh --direction      # A/B/C/D      -> Table 6
set -euo pipefail

CONFIG=${CONFIG:-configs/closed_set.yaml}
OUT=${OUT:-outputs/closed_set}

python -m src.train \
    --config "${CONFIG}" \
    --output "${OUT}" \
    "$@"
