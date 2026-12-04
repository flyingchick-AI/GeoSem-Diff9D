# Perturbation specification

The robustness experiments (Fig. 3, Table 4) are only reproducible if the degraded
inputs can be rebuilt exactly. This document specifies how each degradation is applied.

All three degradations are applied to the **REAL275 test set**. The same perturbed
images are fed to every method in Table 4 (baseline, Ours-Concat, Ours-Full), which is
what makes the comparison paired rather than merely concurrent.

## Low light

Applied in floating point on the `[0, 1]` intensity scale:

```
x = clip(I * b, 0, 1)        # b: brightness factor
x = x ** gamma               # power-law response
x = clip(x + n, 0, 1)        # n ~ Normal(0, sigma^2), independent per pixel and channel
x = round(x * 255) / 255     # quantise back to 8 bit
```

Parameters live in `configs/perturbation.yaml` under `low_light`. The default values
shipped here are a reference implementation; if you are reproducing a specific published
row, check them against the settings the authors used.

## Rectangular occlusion

A fixed number of axis-aligned rectangles is placed at uniformly sampled positions. Each
rectangle covers an equal share of the target area:

| Parameter | Meaning |
| --- | --- |
| `num_rectangles` | how many rectangles per image |
| `area_fraction` | total occluded area as a fraction of the image |
| `aspect_range` | bounds on width/height for each rectangle |
| `fill` | `zero`, `mean`, or `noise` |

Rectangles may overlap; the effective occluded area is therefore at most `area_fraction`,
not exactly it. This is intentional and matches how the examples in Fig. 3 look.

## Combined

Low light first, then occlusion, in that order. The order is not symmetric: occluding
first and dimming second changes the noise statistics, because the noise is added to the
already-darkened signal. Keep the order as configured.

## Determinism

The random seed for an image is derived from `sha1("<kind>/<file name>")` plus the global
seed. Consequences:

* the same image always receives the same rectangles, whatever order the directory is
  walked in;
* adding or removing images does not shift the occlusion of the remaining ones;
* two different degradations never share a seed, so their rectangle layouts differ.

This is why `make_perturbations.py` can be re-run on a different machine and produce
byte-identical output, given the same OpenCV build and PNG encoder.

## Regenerating

```bash
python scripts/make_perturbations.py \
    --config configs/perturbation.yaml \
    --images data/REAL275/test \
    --out data/REAL275/test_degraded \
    --export-examples
```

Then point the evaluation config at `data/REAL275/test_degraded/<kind>` instead of the
clean test set.
