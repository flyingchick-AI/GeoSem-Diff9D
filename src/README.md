# src

Implementation modules. Layout and the role each one plays:

| Module | Responsibility |
| --- | --- |
| `src/data/` | REAL275 and CAMERA25 loaders, NOCS map decoding, box building from predicted pose, degraded-input loading |
| `src/models/` | geometric stream (masked depth to point cloud, PointNet++), visual stream (DINOv3), text stream (CLIP), bidirectional cross-attention, NOCS head, regression head |
| `src/diff/` | DDPM schedule (T = 1000), DDIM sampler (10 steps at inference), conditioning on the 1024-d condition vector |
| `src/eval/` | 3D IoU at 50 and 75, 10 cm, 10° and the joint 10°/10 cm thresholds, latency measurement |
| `src/train.py` | entry point used by `scripts/train_*.sh` |
| `src/eval.py` | entry point used by `scripts/eval_*.sh` |

The configuration files in `configs/` are the single source of truth for
hyperparameters: `scripts/` only selects which experiment to run, never how.
