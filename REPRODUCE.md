# Reproduction protocol

This walkthrough takes a clean checkout to the numbers in Tables 1-6. Every step names
the file that controls it, so a number can always be traced to one configuration.

## 0. Environment

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Four RTX 3090 GPUs were used for training. Latency in Table 5 is measured on a single
RTX 3090 with batch size 1 and excludes detection and segmentation; it is averaged over
100 forward passes. All experiments use a fixed random seed of 0 (Sec. 4.1.3).

## 1. Assets

Follow `docs/ASSETS.md`: place REAL275 and CAMERA25 under `data/`, and install the
backbones. Confirm that Depth Anything 3 has **not** been fine-tuned on REAL275 — the
paper's main claim depends on it staying external.

## 2. Closed-set run (Table 1)

```bash
bash scripts/train_closed_set.sh
bash scripts/eval_closed_set.sh
```

Training uses CAMERA25 synthetic plus the REAL275 real training split; evaluation uses
the REAL275 test split. Expected: `3D IoU50 = 30.2`, `10° = 57.3`, joint = 23.9.

## 3. Reproduced baseline

The baseline row of Table 1 is our own reproduction of MonoDiff9D, retrained under the
same protocol — not the number published by its authors. To rebuild it, disable all three
changes at once:

```bash
bash scripts/train_closed_set.sh --config configs/closed_set.yaml baseline
```

Expected: `22.4` at 3D IoU50. Keep this run separate from the ablation runs: the ablation
in Table 3 is cumulative and measures marginal changes against *this* baseline, under one
order of addition.

## 4. Cumulative ablation (Table 3)

```bash
bash scripts/train_closed_set.sh --ablation
```

Four configurations (A-D), adding metric depth, bidirectional attention and NOCS
supervision in that order. Expected marginal shares: 5.7, 1.3 and 0.8 points, summing to
the 7.8-point gap over the baseline.

## 5. Depth references (Table 5)

```bash
bash scripts/train_closed_set.sh --depth-ref
```

O1 swaps in the measured REAL275 depth without retraining, O2 retrains after the swap,
O3 additionally injects the dataset metric scale on top of O2. O3 is an upper reference,
not a deployable setting: it uses ground-truth scale.

Expected 3D IoU50 / translation error (cm): full model `30.2` / `8.6`; O1 `35.2` /
`7.1`; O2 `38.5` / `6.2`; O3 `39.6` / `5.6`; Metric3D v2 `33.6` / `7.9`. Relative to
the full model, Fig. 5(b) shows scale-error changes of -39.5%, -59.3% and -70.4% and
translation-error changes of -17.4%, -27.9% and -34.9% for O1, O2 and O3.

## 6. Attention direction (Table 6)

```bash
bash scripts/train_closed_set.sh --direction
```

Variants A (no interaction), B (visual to geometry), C (geometry to visual), D (both).
The two one-way variants come out within 0.3 points of each other, which is why the paper
does not order them.

Expected 3D IoU50: A `28.1` (the Ours-Concat configuration of Table 4 and experiment 2
of Table 3), B `28.4`, C `28.7`, D `30.2`, D' `28.3`. D reproduces the 30.2% of
Table 1, experiment 4 of Table 3 and the full model of Table 5; A reproduces 28.1%.
The 2.1-point A-D gap is the sum of the interaction and NOCS-supervision shares
(1.3 + 0.8), which are not separated. B, C and D' keep the NOCS head of D and A does
not, so direction is read among B, C, D and D'; D' is a widened B matched to the
parameter count of D (0.3 M, 0.4% apart), and D leads D' by 1.9 points, above the
1.8-point sampling reference of Sec. 4.1.2.

## 7. Leave-one-category-out (Table 2, Fig. 4a)

```bash
bash scripts/train_leave_one_out.sh
bash scripts/eval_leave_one_out.sh
```

Six folds. Both REAL275 real and CAMERA25 synthetic samples of the held-out class are
removed. Each fold keeps the REAL275 NOCS convention — principal axes, origin, scale and
symmetry handling — and the text condition is *not* used to rediscover it. For the
symmetric categories (bottle, bowl, can and mug) the rotation error is computed with the
symmetry-aware convention of REAL275, taking the minimum over the category's symmetry
transformations; camera and laptop are evaluated without symmetry. Expected mean:
`25.6` for the full model against `5.7` for the baseline.

Leave-one-out and closed-set results come from different training configurations, so the
ratio between them is a descriptive reference, not a retention rate.

## 8. Robustness (Table 4, Fig. 3)

```bash
python scripts/make_perturbations.py --config configs/perturbation.yaml \
    --images data/REAL275/test --out data/REAL275/test_degraded --export-examples
bash scripts/eval_closed_set.sh --data data/REAL275/test_degraded/low_light
```

Repeat for `occlusion` and `combined`. Expected 3D IoU50 for the full model: 19.7 (low
light), 27.4 (occlusion), 18.7 (combined). See `docs/PERTURBATION.md` for the exact
degradation semantics. The parameters in `configs/perturbation.yaml` are the ones used
for Fig. 3 and Table 4 (Sec. 4.3.2): low light uses brightness 0.15, gamma 2.2, Gaussian
noise sigma 0.02 and 8-bit quantisation; occlusion draws three zero-filled rectangles
covering 15% of the image in total, with aspect ratios in [0.5, 2.0], positions sampled
uniformly and the layout seeded from the file name; combined applies low light first
and occlusion second. Each degradation is applied at a single severity, and the depth
estimator's accuracy under degradation is not reported separately.

## What a single run does and does not establish

All results come from a single training and evaluation run; no multi-seed repetition was
performed. The binomial standard error from the 2760 REAL275 test targets describes the
sampling fluctuation of one proportion and contains no training randomness, so it is not
a test between two methods on the same test set. Roughly 1.8 percentage points is a
descriptive scale reference in the manuscript, not a universal threshold. If you need
inferential claims, add multi-seed training and scene-clustered intervals.
