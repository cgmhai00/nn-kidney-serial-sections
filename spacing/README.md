# Section spacing: fitted clusters of nuclei

`glom_sphere_fits.csv` holds the fits behind the section-spacing estimate of the descriptor
(Technical validation, "Section spacing"). `code/spacing_summary.py` applies the selection the
descriptor states and prints its numbers; `code/check_numbers.py` checks them against the text.

## Method, as described in the descriptor

No cutting log was kept and the 5 µm microtome setting could not be confirmed, so the spacing of
the sections was estimated from the images. In cortical regions of about 550 × 550 µm, 51
consecutive sections each were aligned rigidly at 10x magnification. Compact three-dimensional
clusters of nuclei, mostly glomerular tufts, were fitted with a model of a sphere cut into sections
of equal thickness, which estimates the radius in the section plane and the spacing from the number
of sections the sphere spans (the principle of the cylindrical diameters method).

## Selection and summary (spacing_summary.py)

- Region 11 is a second run on the stack of region 3 (profile A, sections 425 to 475) and is left out,
  so each stack counts once: 10 regions, sections 120 to 700, both profiles.
- Well fitted: `r2` above 0.3 and `R` from 20 to 50 µm. 12 clusters in 5 regions.
- Median spacing 4.0 µm; 95% confidence interval 3.6 to 4.6 µm by percentile bootstrap of the median
  (10,000 resamples of the 12 clusters, seed 1; the rounded interval is the same for other seeds);
  median radius 31 µm; 907 sections at the median spacing span 3.6 mm.

## Columns of glom_sphere_fits.csv (one row per fitted cluster)

| Column | Meaning | Unit |
|---|---|---|
| k | Section number at which the cluster was detected | section |
| y, x | Position of the cluster in the aligned region image at 10x (0.92 µm per pixel) | pixel |
| R | Fitted radius of the sphere in the section plane | µm |
| t | Fitted section spacing | µm |
| z0 | Fitted position of the sphere centre along the cutting axis, relative to section k | µm |
| c1 | Fitted amplitude of the model (not used in the summary) | arbitrary |
| r2 | Coefficient of determination of the fit | 1 |
| prof | Kidney profile, A or B | |
| start | First section of the 51-section stack | section |
| region | Region number (1 to 9, 11 and 12; 11 repeats region 3) | |
| step_ncc_median | Median normalized cross-correlation between consecutive aligned sections of the stack; blank where not recorded (region 3) | 1 |

The fitting parameters were bounded: `R` 15 to 70 µm, `t` 1.5 to 12 µm, `z0` −40 to 40 µm.

## Limitation

The code that detected the clusters in the images and fitted each sphere was not kept. This folder
starts from the fitted values: the summary and every number the descriptor states about the
spacing can be recomputed exactly from them, but the fits themselves cannot be rerun from this
repository. The values are provided under CC BY 4.0, as the tables in `deposit_nn_z1/`.
