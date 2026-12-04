#!/usr/bin/env bash
# Evaluate the six leave-one-out folds and write the per-fold table behind Fig. 4(a).
set -euo pipefail

CONFIG=${CONFIG:-configs/leave_one_out.yaml}
OUT=${OUT:-outputs/leave_one_out}

python -m src.eval \
    --config "${CONFIG}" \
    --checkpoint-dir "${OUT}" \
    --per-fold \
    --out-json "${OUT}/per_fold.json" \
    "$@"
