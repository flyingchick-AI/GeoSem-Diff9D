#!/usr/bin/env bash
# Closed-set evaluation. Pass --data to evaluate on a degraded test set (Table 4).
#
#   bash scripts/eval_closed_set.sh
#   bash scripts/eval_closed_set.sh --data data/REAL275/test_degraded/low_light
set -euo pipefail

CONFIG=${CONFIG:-configs/closed_set.yaml}
CKPT=${CKPT:-outputs/closed_set/best.pth}

python -m src.eval \
    --config "${CONFIG}" \
    --checkpoint "${CKPT}" \
    --metrics iou3d_50 iou3d_75 acc_10cm acc_10deg acc_10deg_10cm \
    "$@"
