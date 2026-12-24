# BSD68 denoising benchmark

A bilateral filter tuned at a noise standard deviation of 25 beat a noise-specific baseline on **20 of 20** held-out images at that level. At a standard deviation of 50, it won on **one of 20**. We tested whether a single configuration could replace separate settings for different noise levels.

![Mean PSNR differences between a fixed tuned filter and noise-specific settings were −1.03, +0.93 and −2.29 dB at noise levels 15, 25 and 50.](cover.png)

## Recompute the paired comparisons

Run the [verification script](demo.py) from this directory with the Python standard library.

```bash
python demo.py
```

The [39-row summary](results.csv) contains 27 development configurations and 12 holdout results. The script selects the best development configuration at each noise level, verifies the holdout mapping and reconstructs paired intervals from the reported standard deviations. Re-running the filters requires the original images.

## Matched inputs

I downloaded and preprocessed the images and prepared the experiment labels. Our team assigned 48 grayscale images to development and held out 20 by image ID. For each image, we generated five noise draws and scaled each draw to three standard deviations, producing **1,020 noisy inputs**. The tuple of image ID, draw and noise level identifies the exact input shared by all filters.

We crossed Gaussian, median and bilateral filters with window sizes of 3, 5 and 7 pixels per side and three noise levels. This yielded 48 × 5 × 27 = 6,480 development measurements. For inference we averaged the five draws within each image and then paired the two methods on image ID.

## Holdout results

- **V2** selects the highest mean development peak signal-to-noise ratio (PSNR) at each level. The selected filters were bilateral 7×7, Gaussian 5×5 and Gaussian 7×7 in order of increasing noise.
- **V3** uses one bilateral 7×7 filter throughout. A response surface fitted at the middle noise level guided the choice of spatial and intensity scales.

| Noise SD | V2 (dB) | V3 (dB) | V3 − V2 (dB) | 95% CI (dB) | V3 wins |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 15 | 29.39 | 28.36 | −1.03 | [−1.54, −0.51] | 4 / 20 |
| 25 | 25.91 | 26.84 | +0.93 | [+0.63, +1.22] | 20 / 20 |
| 50 | 22.87 | 20.59 | −2.29 | [−2.71, −1.86] | 1 / 20 |

Higher PSNR indicates better reconstruction. Differences use unrounded means. Each paired t interval uses 19 degrees of freedom and applies to one noise level, without correction for multiple comparisons.

## Separating tuning from filter choice

V2 and V3 can differ in both filter and window size. Against the default bilateral 7×7 filter (V0), tuning improved PSNR by **2.87 dB** at the middle noise level. The original evaluation included the noisy input (V1), V2 and V3. Adding V0 brought the count to 1,200 measurements on the same 20 images. Testing generalization would require new images and noise patterns.

BSD68 uses images from the Berkeley segmentation dataset described by Martin et al. in “A Database of Human Segmented Natural Images and its Application to Evaluating Segmentation Algorithms and Measuring Ecological Statistics” (ICCV 2001).

[Back to projects](../../README.md)
