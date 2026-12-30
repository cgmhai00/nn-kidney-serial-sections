# Release v1.1.2 (December 2026)

Data Descriptor: Whole-slide images of 907 consecutive sections through both kidneys of a single mouse at 40x magnification (Lin, Hsieh & Kuo). Images: BioImage Archive S-BIAD4347.

## What changed
- spacing/glom_sphere_fits.csv (new): the fitted clusters of nuclei behind the section-spacing estimate of the descriptor (Technical validation, "Section spacing"), with spacing/README.md describing the method, the columns and the selection.
- code/spacing_summary.py (new): applies the selection (fit R² above 0.3, radius 20 to 50 µm; region 11, a second run on the stack of region 3, left out) and prints the summary: 10 regions, 12 well-fitted clusters in 5 regions, median spacing 4.0 µm, bootstrap 95% confidence interval 3.6 to 4.6 µm, median radius 31 µm, span 3.6 mm at that spacing. Python standard library only.
- code/check_numbers.py: now also checks the spacing numbers, from spacing/glom_sphere_fits.csv: 45 numbers, no mismatch.
- Corrections to the spacing values stated in v1.1.0 and v1.1.1 (deposit_nn_z1/README.txt, RELEASE_NOTES_v1.1.0.md) and in the descriptor draft, which were not reproducible from the fitted values: the confidence interval is 3.6 to 4.6 µm (was 3.4 to 4.6 µm), the median radius 31 µm (was 30 µm), and the regions sampled 10 (was 11, counting the repeated stack twice). The median spacing, 4.0 µm, is unchanged, and the nominal 5 µm lies outside the interval as before.
- deposit_nn_z1/README.txt: the interval corrected to 3.6 to 4.6 µm; the same file replaces README.txt in the BioImage Archive entry.
- The code that detected the clusters and fitted each sphere was not kept; the spacing can be recomputed from the fitted values, not from the images (spacing/README.md).
- metadata.csv, qc.csv, data_dictionary.csv and the analysis scripts are identical to v1.1.1.
