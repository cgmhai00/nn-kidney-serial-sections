# Whole-slide images of 907 serial histological sections from both kidneys of one mouse

Code and accompanying tables for the Scientific Data descriptor of the same title (Lin, Hsieh & Kuo).
The collection holds 907 consecutively numbered haematoxylin and eosin sections
through both kidneys of one mouse, the two kidneys side by side on each slide,
imaged at 40x (series NN, files NN_0001_Z1.ndpi to NN_0907_Z1.ndpi, one per
section). The images (907 NDPI files, 1.06 TB) are in the BioImage Archive (CC BY 4.0).

## Contents

| Path | Contents |
|---|---|
| `code/` | Analysis scripts, `check_numbers.py` and the quick-start notebook |
| `deposit_nn_z1/` | The tables that describe the images: metadata.csv, qc.csv, data_dictionary.csv, and a copy of the README.txt of the archive entry |
| `spacing/` | The fitted clusters of nuclei behind the section-spacing estimate (glom_sphere_fits.csv) and their description (README.md) |
| `changes_qc_v1.0_to_v1.1.csv` | Every qc.csv row changed, added or removed between versions 1.0 and 1.1, with both values |
| `RELEASE_NOTES_v1.1.0.md` to `RELEASE_NOTES_v1.1.4.md` | Changes in each release |
| `LICENSE` | MIT licence of the code |

The BioImage Archive entry holds only the image folder `nn_z1/` and README.txt;
the tables and the code are here. `deposit_nn_z1/README.txt` describes the
specimen, the sections, how to read the files and the missing values.
`metadata.csv` has one row per file, including the scanner file name
(`scanner_filename`), JPEG settings and the file size in bytes
(`file_size_bytes`, to check each downloaded file).

The scanner file names of two pairs of sections were interchanged and have been
corrected: NN_0006_Z1 and NN_0007_Z1, and NN_0293_Z1 and NN_0294_Z1, each carry the
other's scanner name. File names give the cutting order; `scanner_filename` keeps
the original names. Scan times do not follow section order.

Version 1.1 (December 2026): section 42, not imaged before, and the ten sections whose
2018 files held several focal planes (130, 153, 266, 389, 854, 901, 904, 905, 906, 907)
were scanned as single-plane files on 21 December 2026 on the same scanner unit
(NZAcquire 3.3.10). metadata.csv now has 907 rows, every file one focal plane; qc.csv has
907 slide rows and 1,802 pair rows (sections 41-42 and 42-43 replace the former 41-43
gap pair). The rows of the eleven rescanned files and of their pairs were computed with
the same scripts (Python 3.10, tifffile 2025.5.10, imagecodecs 2025.3.30, scipy 1.15.3,
scikit-image 0.25.2, with the equivalent `min_size=1251` / `area_threshold=5001`
arguments of that scikit-image version); rerun in that environment, the other rows
matched the deposited values (slide values exactly, pair NCC within 0.001), so they
were kept.

Version 1.1.1 (December 2026): the quick-start notebook, whose saved output still showed
the version 1.0 tables (906 files), was brought up to date. The tables are unchanged.

Version 1.1.2 (December 2026): the fitted values behind the section-spacing estimate
(`spacing/glom_sphere_fits.csv`) and `code/spacing_summary.py` were added, and
`check_numbers.py` now also checks the spacing numbers. Recomputed from the fitted values,
the bootstrap 95% confidence interval of the median spacing (4.0 µm) is 3.6 to 4.6 µm, not
3.4 to 4.6 µm as stated before, and deposit_nn_z1/README.txt was corrected. The other tables
are unchanged.

Version 1.1.3 (December 2026): a compiled Python cache file included in the version 1.1.2
archive by mistake was removed. Nothing else changed.

Version 1.1.4 (December 2026): the descriptor was retitled "Whole-slide images of 907
serial histological sections from both kidneys of one mouse". The titles and descriptions
in this README, deposit_nn_z1/README.txt and spacing/README.md were brought into line with
it, and `check_numbers.py` now also checks the further values the revised descriptor
quotes (59 numbers). The tables, the fitted values and the analysis scripts are unchanged.

## Installation

```
python -m pip install -r code/requirements.txt
```

The pinned versions are those of the verification environment (Python 3.11.9).
`check_numbers.py` uses the Python standard library only.

## Without images

```
cd code
python check_numbers.py [deposit_dir]
```

Recomputes every number the descriptor quotes from metadata.csv, qc.csv and
`changes_qc_v1.0_to_v1.1.csv`, and
the section-spacing numbers from `spacing/glom_sphere_fits.csv` (via
`spacing_summary.py`), prints OK or MISMATCH per number and exits with code 1 on any
mismatch. By default it reads `deposit_nn_z1/` of this repository.

## With images

Download the BioImage Archive entry, then copy `metadata.csv`, `qc.csv` and
`data_dictionary.csv` from `deposit_nn_z1/` into the downloaded folder, next to
`nn_z1/`. That folder is called the image folder below.

### Quickstart

`code/quickstart/quickstart.ipynb`, run from `code` or `code/quickstart`, reads
`nn_z1/NN_0060_Z1.ndpi`. Set NN_DEPOSIT to the image folder, or NN_STACK_FILE to a
read-only copy of NN_0060_Z1.ndpi. It verifies the file against the MD5 in
example_window.json, lists the pages, reads one 512 x 512 window at 40x and lists
the sections. The saved outputs document a run on a copy of NN_0060_Z1.

### Analysis scripts

Copy `code/config.example.json` to `config.json`, set `data_root` to the image
folder and pass `--config config.json`; `data_root` and `output_root` resolve
relative to the config file. (Instead of copying the tables, `metadata` can point
to `deposit_nn_z1/metadata.csv` by an absolute path.) Results go to `output_root`
(default `../analysis-output`), which must lie outside `data_root`. `read_headers.py`
and `screen_sections.py` accept `--help`. `spacing_summary.py` needs no configuration
and no images; its only, optional, argument is the path of `glom_sphere_fits.csv`.

| File | Purpose |
|---|---|
| read_headers.py | Header inventory (metadata.csv; Table 1): focal offsets, pages, dimensions, pixel size, scanner, software, acquisition time, JPEG settings, autofocus points, file sizes |
| screen_sections.py | Collection screen at 2.5x and 1.25x (tissue area, stain angle, profile tracking) and adjacent-section rigid screen in section order (qc.csv; run `--fetch`, then `--pairs`) |
| register_serial_sections.py | Registration functions used by the screen |
| package_io.py | Configuration, coded inventory and atomic file writes |
| spacing_summary.py | Section-spacing summary from `spacing/glom_sphere_fits.csv` (no images needed; see `spacing/README.md`) |

Run from the cached inputs of the original run, the screen script reproduced the
deposited values exactly for NN_0060_Z1 (`--fetch` record and cached crops), for
two section pairs (`--pairs` job) and for the profile assignment of sections 881
to 907. At the end of the series, where most sections hold one tissue piece, the
assignment keeps the piece with the profile it overlaps best; the original run
left that piece unassigned to profile A, which was corrected before deposit. The
screen writes more columns than the deposited qc.csv keeps (rigid transforms,
crop origins, local thresholds); qc.csv holds the values the descriptor uses.

## Licence

Code: MIT licence (LICENSE). Tables and README.txt in `deposit_nn_z1/`, the files in
`spacing/`, and the images: CC BY 4.0.
