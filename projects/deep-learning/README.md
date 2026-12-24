# Text supervision for skin imaging

Can a model trained with paired clinical text still benefit when it only sees images at inference? On SD-198, our model reached **62.78% top-1 accuracy**. Standard two-model fusion reached 62.08%. Text supervision accounted for 0.71 percentage points of the 2.76-point gain over DINOv2, using unrounded averages.

## Recompute the metrics

From this directory, run the [Python script](demo.py) with the standard library.

```bash
python demo.py
```

The [aggregate counts](results.csv) cover four pooled ISIC comparisons and 27 SD-198 runs. The script checks the denominators, recomputes false-positive rates and detection counts, then averages top-1 and top-5 scores across splits. The repository excludes patient records, images and model weights.

## ISIC 2024 · Encoding the same metadata

Our team retained 400,945 images with binary labels, including 393 images of malignant lesions. We grouped images by patient across five folds. Within each training fold we reserved validation data to select a threshold targeting a 5% false-positive rate (FPR). We kept the PubMedCLIP image features and weighted logistic regression fixed while changing the metadata encoding.

| Fields | Tabular hits / 393 | Text hits / 393 | FPR, tabular / text | Extra hits (95% CI) |
| --- | ---: | ---: | ---: | ---: |
| Seven | 242 | 262 | 5.119% / 5.085% | +20 [6, 33] |
| Nine | 245 | 264 | 5.135% / 5.103% | +19 [4, 33] |

![Net changes in detected malignant images. Encoding seven or nine fields as text added 20 or 19 detections. Expanding the text added two.](cover.png)

The seven fields captured age, sex, anatomical site, longest diameter and three appearance features. Adding area and color contrast while shortening the text produced just **two additional detections**, with a 95% interval of [−9, 14]. We used the seven-field representation for transfer. The team estimated intervals from 2,000 paired bootstrap samples grouped by patient. Recomputing these intervals would require individual predictions and patient group IDs.

## SD-198 · Image-only transfer

A visual adapter learned to predict text embeddings from the paired images. On the 198-category target task, we combined the adapted PubMedCLIP scores with DINOv2 predictions. The standard fusion baseline isolates how much the second visual model already contributes.

| Top-1 accuracy | 5 images per category | Up to 20 per category | All 5,267 training images |
| --- | ---: | ---: | ---: |
| DINOv2 | 32.84% | 52.89% | 60.02% |
| Standard fusion | 35.34% | 55.92% | 62.08% |
| Text-supervised fusion | **35.60%** | **56.51%** | **62.78%** |

Each score weights three stratified splits equally. Models share the same test images within a split, and images may recur across splits. With all training images, the final model reached **86.33% top-5 accuracy**. These benchmark results do not establish clinical performance.

[Back to projects](../../README.md)
