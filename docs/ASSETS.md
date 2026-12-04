# External assets

This file lists every pretrained model and dataset the pipeline depends on, with the
role each one plays. None of them is redistributed in this repository.

## Datasets

| Dataset | Role | Source |
| --- | --- | --- |
| REAL275 | real images, category-level split of the NOCS benchmark; train and test | released with the NOCS benchmark by the original authors |
| CAMERA25 | synthetic images of the same benchmark; training only | released with the NOCS benchmark by the original authors |

Both are used for research purposes under the terms set by their original authors.
Confirm those terms on the dataset's own page before redistributing anything derived
from them, including perturbed copies of the test images.

The loader expects this layout:

```
data/
├── REAL275/
│   ├── train/          real images + NOCS maps + poses
│   └── test/           real images + NOCS maps + poses
└── CAMERA25/
    └── train/          synthetic images + NOCS maps + poses
```

## Backbones

| Component | Version | Role | Fine-tuned |
| --- | --- | --- | --- |
| DINOv3 | ViT-L/14 | visual features | no |
| CLIP | ViT-L/14, 77-token context | category text condition | no |
| Depth Anything 3 | Large | external metric depth prior | **no** (not fine-tuned on REAL275) |
| Grounding DINO | detection | target box, inference only | no |
| SAM | segmentation | target mask, inference only | no |
| PointNet++ | geometric stream | 1024-point encoder | trained with the model |

The "not fine-tuned" column matters for the paper's claim: metric depth is used as an
*external* prior, so the depth model never sees REAL275 during training. If you
fine-tune it, the comparison is no longer the one reported.

## Weights

Trained GeoSem-Diff9D weights are released alongside the code. Their download location
and checksums are added here at release time.
