# Release v1.1.0 (December 2026)

Data Descriptor: Whole-slide images of 907 consecutive sections through both kidneys of a single mouse at 40x magnification (Lin, Hsieh & Kuo). Images: BioImage Archive S-BIAD4347.

## What changed
- Section 42, not imaged in v1.0, has a file (NN_0042_Z1.ndpi). The collection holds 907 files, one per section 1 to 907 (1.06 TB).
- The ten files that held several focal planes in v1.0 (NN_0130_Z1, NN_0153_Z1, NN_0266_Z1, NN_0389_Z1, NN_0854_Z1, NN_0901_Z1, NN_0904_Z1, NN_0905_Z1, NN_0906_Z1, NN_0907_Z1) were replaced by single-plane scans. Every file holds one focal plane (offset 0).
- The eleven new files were scanned on 21 December 2026 on the same NanoZoomer S360 unit (C13220, serial 000046) with NZAcquire 3.3.10; all other files are the 2018 originals (NZAcquire 1.2.0.18), unchanged.
- metadata.csv: 907 rows; the rows of the eleven files were read from the new files.
- qc.csv: 907 slide rows and 1,802 pair rows. The gap pair 41-43 is replaced by the adjacent pairs 41-42 and 42-43 in each profile. Slide rows of the eleven files and pair rows that include one of them were recomputed with code/screen_sections.py (Python 3.10, tifffile 2025.5.10, imagecodecs 2025.3.30, scipy 1.15.3, scikit-image 0.25.2); all other rows are unchanged (a rerun in that environment reproduced them: slide values exactly, pair NCC within 0.001). changes_qc_v1.0_to_v1.1.csv lists every changed, added and removed row.
- Section thickness: nominal 5 µm (laboratory standard setting, unconfirmed); an image-based estimate from glomerular profiles gave 4.0 µm (95% CI 3.4-4.6 µm).
- data_dictionary.csv, deposit_nn_z1/README.txt, README.md and code/check_numbers.py updated (check_numbers.py: 38 numbers, no mismatch).

## Summary values (v1.1)
Tissue area median 68.6 mm2 (range 0.2-89.6); stain angle median 21.4 degrees (range 15.4-31.1), 866 of 907 within 3 scaled MAD; pairs 896 (A) + 906 (B) = 1,802; median NCC 0.74 in each profile (5th percentile 0.60 and 0.58); 1,801 of 1,802 pairs at NCC 0.3 or above (exception: section 294 to 295, profile B, 0.17); median Dice 0.98; NCC 41-42 and 42-43: 0.81 and 0.83 (A), 0.78 and 0.83 (B).
