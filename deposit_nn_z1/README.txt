Whole-slide images of 907 serial histological sections from both kidneys of one mouse

1. Contents

907 consecutively numbered haematoxylin and eosin sections through both kidneys of one mouse,
the two kidneys side by side on each slide.
Images: 907 native NDPI files, 1.06 TB, one 40x file per section, in the nn_z1 directory
(NN_0001_Z1.ndpi to NN_0907_Z1.ndpi). Paths are relative to this root.

  nn_z1/               the 907 images
  README.txt           this file

The three tables that describe the images, the analysis code, check_numbers.py and the
quick-start notebook are in the code repository
https://github.com/cgmhai00/nn-kidney-serial-sections. The tables are in its folder
deposit_nn_z1:

  data_dictionary.csv  definition, unit, missing-value meaning and vocabulary of every column
  metadata.csv         one row per file: section number, scanner file name, focal offsets,
                       pyramid, size, pixel size, scanner, software, scan time, JPEG settings,
                       autofocus points, file size
  qc.csv               slide rows (tissue area, profile areas, stain angle) and pair rows
                       (similarity of each registered pair of sections)

2. Specimen and file names

Both kidneys of one mouse were embedded together and cut in serial sections on a rotary microtome.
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

Every section from 1 to 907 has one file. Sections 1 to 907 were scanned between 25 October and
8 November 2018 (NZAcquire 1.2.0.18), except eleven: section 42 and the ten sections whose 2018
files held several focal planes (130, 153, 266, 389, 854, 901, 904, 905, 906 and 907) were scanned
as single-plane files on 21 December 2026 on the same scanner unit (NZAcquire 3.3.10); the
scan_datetime_tiff and software columns of metadata.csv record this per file. No cutting log was
kept: section order
follows the numbered slides, and losses, re-cuts and trimming were not recorded. On section 294
profile B is torn, with a detached piece displaced below it; profile A is intact.

4. Reading

Each file holds an image pyramid from 40x (NDPI tag 65421) and macro pages (negative tag 65421).
Every file holds a single focal plane at the scanner focus surface (focal offset 0; NDPI tag
65424, 0 when absent), from which all values in qc.csv are read.
NDPI is a format read by OpenSlide, QuPath, Bio-Formats and tifffile; the values here were
produced with tifffile. The notebook code/quickstart/quickstart.ipynb in the code repository
verifies NN_0060_Z1.ndpi, lists its pages, reads one 512 x 512 window at 40x and lists the
sections.

Verification environment: Python 3.11.9; tifffile 2026.3.3; zarr 3.1.6; imagecodecs 2026.3.6;
numpy 2.4.6; scipy 1.17.1; scikit-image 0.26.0. The qc.csv rows of the eleven files scanned in
2026 (slide rows, and pair rows with a neighbouring section) were computed with the same scripts
in Python 3.10 with tifffile 2025.5.10, imagecodecs 2025.3.30, scipy 1.15.3 and scikit-image
0.25.2; rerun there, the other rows matched the deposited values (slide values exactly, pair NCC
within 0.001).

5. Missing values

A blank value in the tables means not applicable or not assessed (the missing column of
data_dictionary.csv gives the reason per column), never zero. The byte size of each image
file is given in the file_size_bytes column of metadata.csv; compare it with each downloaded
file.

6. Scope

One animal scanned on one scanner unit: the collection supports technical method development
such as serial-section registration and three-dimensional reconstruction. The laboratory's usual
microtome setting was 5 µm; no cutting log was kept, and the setting and the physical distance
between sections could not be confirmed. Use the section number as an ordinal index. An
exploratory image-based estimate of the section spacing from clusters of nuclei, mostly glomeruli
(folder spacing of the code repository), gave 4.0 µm (95% CI 3.6 to 4.6 µm); it assumes spherical
clusters and uniform spacing and does not measure the thickness of individual sections.

7. Licence

Images, this README and the tables in deposit_nn_z1 of the code repository: CC BY 4.0.
Code in the code repository: MIT licence.
