Whole-slide images of 907 consecutive sections through both kidneys of one mouse at 40x

1. Contents

907 consecutive haematoxylin and eosin sections cut through both kidneys of one mouse, every
section retained and numbered in cutting order, the two kidneys side by side on each slide.
Images: 906 native NDPI files, 1.07 TB, one 40x file per section, in the nn_z1 directory
(NN_0001_Z1.ndpi to NN_0907_Z1.ndpi; section 42 was not imaged). Paths are relative to this
root.

  nn_z1/               the 906 images
  README.txt           this file

The three tables that describe the images, the analysis code, check_numbers.py and the
quick-start notebook are in the code repository
https://github.com/cgmhai00/nn-kidney-serial-sections
(archived at https://doi.org/10.5281/zenodo.24990829). The tables are in its folder
deposit_nn_z1:

  data_dictionary.csv  definition, unit, missing-value meaning and vocabulary of every column
  metadata.csv         one row per file: section number, scanner file name, focal offsets,
                       pyramid, size, pixel size, scanner, software, scan time, JPEG settings,
                       autofocus points, file size
  qc.csv               slide rows (tissue area, profile areas, stain angle) and pair rows
                       (similarity of each registered pair of sections)

2. Specimen and file names

Both kidneys of one mouse were embedded together and cut in serial sections at a nominal 5 µm.
The animal was a female NZB/W F1 mouse from Chen et al., Sci. Rep. 11, 22953, 2021. Every slide
carries the two kidneys side by side as profiles A and B; which is the left and which the right
kidney was not recorded. NN is the source-study specimen code. Files are named
NN_SECTION_Z1.ndpi, where SECTION is the four-digit section number in cutting order, so ordering
by file name orders the series. The scanner file names of two pairs of sections were
interchanged and have been corrected: NN_0006_Z1 and NN_0007_Z1, and NN_0293_Z1 and
NN_0294_Z1, each carry the other's scanner name. The original names are in the
scanner_filename column of metadata.csv. Scan times do not follow section order; order the
series by file name.

3. Sections

Section 42 was not imaged. The series runs from section 41 to section 43 at that position, and
qc.csv pairs these two sections (pair_type gap_pair). No cutting log was kept: section order
follows the numbered slides, and losses, re-cuts and trimming were not recorded. On section 294
profile B is torn, with a detached piece displaced below it; profile A is intact.

4. Reading

Each file holds an image pyramid from 40x (NDPI tag 65421) and macro pages (negative tag 65421).
Read the plane at focal offset 0 (NDPI tag 65424; 0 when absent), as all values in qc.csv do.
Ten files hold more than one focal plane, as acquired (n_z_planes and z_offsets_nm in
metadata.csv); their plane at offset 0 is read as in every other file. They are
NN_0130_Z1, NN_0153_Z1, NN_0266_Z1, NN_0389_Z1, NN_0854_Z1,
NN_0901_Z1, NN_0904_Z1, NN_0905_Z1, NN_0906_Z1 and NN_0907_Z1.
NDPI is a format read by OpenSlide, QuPath, Bio-Formats and tifffile; the values here were
produced with tifffile. The notebook code/quickstart/quickstart.ipynb in the code repository
verifies NN_0060_Z1.ndpi, lists its pages, reads one 512 x 512 window at 40x and lists the
sections.

Verification environment: Python 3.11.9; tifffile 2026.3.3; zarr 3.1.6; imagecodecs 2026.3.6;
numpy 2.4.6; scipy 1.17.1; scikit-image 0.26.0. Headers record NZAcquire 1.2.0.18 for all files.

5. Missing values

A blank value in the tables means not applicable or not assessed (the missing column of
data_dictionary.csv gives the reason per column), never zero. The byte size of each image
file is given in the file_size_bytes column of metadata.csv; compare it with each downloaded
file.

6. Scope

One animal scanned on one scanner unit: the collection supports technical method development
such as serial-section registration and three-dimensional reconstruction. The 5 µm section
thickness is the nominal microtome setting.

7. Licence

Images, this README and the tables in deposit_nn_z1 of the code repository: CC BY 4.0.
Code in the code repository: MIT licence.
