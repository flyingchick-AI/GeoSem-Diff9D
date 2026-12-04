#!/usr/bin/env bash
# Six-fold leave-one-category-out training. Produces Table 2 and Fig. 4(a).
#
# One REAL275 class is held out per fold; both its real and its synthetic samples are
# removed from training. Each fold keeps the REAL275 NOCS convention.
set -euo pipefail

CONFIG=${CONFIG:-configs/leave_one_out.yaml}
OUT=${OUT:-outputs/leave_one_out}

python -m src.train --config "${CONFIG}" --output "${OUT}" --folds 6 "$@"
