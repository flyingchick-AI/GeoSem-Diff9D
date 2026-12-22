# GeoSem-Diff9D

Monocular category-level 9D pose estimation with metric depth and text-conditioned diffusion.

This repository accompanies a manuscript under review. It provides the reproduction
protocol, the exact configuration used for every reported number, the external asset
list, and the scripts that generate the degraded inputs for the robustness experiments.

## Status

| Item | State |
| --- | --- |
| Configuration files | available |
| External asset list and version pinning | available |
| Image perturbation scripts (Fig. 3, Table 4) | available |
| Evaluation protocol documentation | available |
| Model implementation | in preparation (to be released here upon acceptance) |
| Trained weights | in preparation (to be released here upon acceptance) |

Items marked *in preparation* will be added to this repository upon acceptance. Every number in the
manuscript is produced by the configuration in `configs/`, so the protocol is fully
specified even where the implementation is still being cleaned up.

## Method

Given a single RGB image, the model predicts a 9D pose (rotation, translation, size).
Three components are combined:

1. **External metric depth.** Depth Anything 3 (Large) supplies metric depth that is
   *not* fine-tuned on REAL275. The masked depth is back-projected with the camera
   intrinsics to an observed point cloud (N = 1024 points).
2. **Bidirectional cross-attention.** CLIP ViT-L/14 encodes the category description
   into 77 tokens. Both the geometric and the visual branch query the other branch
   together with the text condition, so a degraded visual stream can be corrected by
   geometry and by semantics.
3. **Diffusion pose head with NOCS supervision.** Pose prediction is a denoising
   process under multimodal conditions. A NOCS head constrains the geometric encoder
   as an auxiliary task and is active only during training; the regression head is
   likewise training-only, so inference is not slowed by either.

At deployment the target mask comes from Grounding DINO + SAM; all reported numbers use
the ground-truth instance masks of REAL275 (Sec. 4.1.1). Visual features come from
DINOv3 (ViT-L/16). The diffusion uses T = 1000 steps with DDIM sampling at 10 steps.

## Results (REAL275, protocols used in the paper)

| Metric | GeoSem-Diff9D | Reproduced MonoDiff9D baseline |
| --- | --- | --- |
| 3D IoU50 | 30.2% | 22.4% |
| 10° | 57.3% | 56.9% |
| 10°/10 cm (joint) | 23.9% | 17.6% |
| Leave-one-category-out, mean | 25.6% | 5.7% |

Under synthetic degradation, 3D IoU50 falls to **19.7%** (heavy low light) and
**27.4%** (rectangular occlusion), above the baseline in both settings. The perturbation
parameters are the ones in `configs/perturbation.yaml` (Sec. 4.3.2); one severity per
degradation is evaluated and depth accuracy under degradation is not separately reported.

The ablation attributes the largest single share to external metric depth (5.7 points),
followed by the interaction structure (1.3) and NOCS supervision (0.8). A parameter-matched
direction study confirms the interaction gain at 1.9 points (Table 6), above the 1.8-point
sampling reference of Sec. 4.1.2.

**Note on the baseline.** The comparison is internal to one training configuration: the
baseline is our own reproduction of MonoDiff9D, retrained under the same protocol. The
gaps therefore measure the effect of the changes introduced here, not a margin over
published numbers.

## Repository layout

```
configs/           exact configuration for each experiment group
docs/              reproduction protocol, perturbation spec, asset list
scripts/           perturbation generation and run scripts
src/               model, data, diffusion and evaluation modules
```

## Environment

Python 3.10, PyTorch 2.x, CUDA 11.8 or newer.

```bash
pip install -r requirements.txt
```

Training was performed on four NVIDIA RTX 3090 GPUs; latency was measured on a single
RTX 3090 with batch size 1, excluding detection and segmentation.

## Data

REAL275 and CAMERA25 are the datasets released with the NOCS benchmark. See
`docs/ASSETS.md` for the download sources, the license terms set by the original
authors, and the checksums expected by the loader. Neither dataset is redistributed
here.

## Training

```bash
bash scripts/train_closed_set.sh     # Table 1, Table 3, Table 5, Table 6
bash scripts/train_leave_one_out.sh  # six folds, Table 2 and Fig. 4(a)
```

Both scripts read their settings from `configs/`; no hyperparameter is set on the
command line, so the reported numbers can be traced to a single file.

## Evaluation

```bash
bash scripts/eval_closed_set.sh
bash scripts/eval_leave_one_out.sh
```

## Reproduction map

| Manuscript item | Command | Config |
| --- | --- | --- |
| Table 1, closed set | `scripts/eval_closed_set.sh` | `configs/closed_set.yaml` |
| Table 2, leave-one-out | `scripts/train_leave_one_out.sh` + eval | `configs/leave_one_out.yaml` |
| Table 3, cumulative ablation | `scripts/train_closed_set.sh --ablation` | `configs/closed_set.yaml` |
| Table 4, robustness | `scripts/make_perturbations.py` then eval | `configs/closed_set.yaml` |
| Table 5, depth references O1/O2/O3 | `scripts/train_closed_set.sh --depth-ref` | `configs/closed_set.yaml` |
| Table 6, attention direction | `scripts/train_closed_set.sh --direction` | `configs/closed_set.yaml` |
| Fig. 3, degraded examples | `scripts/make_perturbations.py --export-examples` | — |
| Fig. 4, panels (a) and (b) | outputs of the two eval runs | — |

## Reproducibility notes

All tables report a **single training and evaluation run**; no multi-seed repetition was
performed. All experiments use a fixed random seed (0) and latency is averaged over 100
forward passes. The standard error estimated from the 2760 REAL275 test targets describes
sampling fluctuation of one proportion only. It contains no training randomness and is
not a significance test between two methods on the same test set. Comparisons between
methods are paired sample by sample, and frames from one scene may be correlated, so
strict inference would require per-instance pairing or scene-clustered intervals
together with multi-seed training. Roughly 1.8 percentage points is used in the
manuscript as a descriptive scale reference, not as a universal threshold.

## License

To be determined. The work was carried out in collaboration with an industrial partner
and the release terms for the implementation are subject to that agreement. The
perturbation scripts and documentation in this repository are released for research
use. Dataset licenses remain with their original authors.

## Citation

See `CITATION.cff` for the author list and citation metadata.
