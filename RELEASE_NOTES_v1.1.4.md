# Release v1.1.4 (December 2026)

Data Descriptor: Whole-slide images of 907 serial histological sections from both kidneys of one mouse (Lin, Hsieh & Kuo). Images: BioImage Archive S-BIAD4347.

## What changed
- The descriptor was retitled. README.md, deposit_nn_z1/README.txt and spacing/README.md carry the new title, describe the sections as consecutively numbered, and describe the section-spacing estimate as exploratory.
- check_numbers.py also checks the further values quoted in the revised descriptor (area of untracked tissue, stain-angle limits, profile B area at section 294, the pair with the lowest Dice, release v1.0 values around section 42, the v1.0 to v1.1 changes, files per scan year, image levels): 59 numbers, no mismatch.
- code/spacing_summary.py: the opening comment was brought into line with spacing/README.md; the code is unchanged.
- metadata.csv, qc.csv, data_dictionary.csv, changes_qc_v1.0_to_v1.1.csv, spacing/glom_sphere_fits.csv and the analysis scripts are unchanged from v1.1.3.
