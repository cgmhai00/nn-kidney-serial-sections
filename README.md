# Whole-slide images of 907 consecutive sections through both kidneys of one mouse at 40x

Code accompanying the Scientific Data descriptor of the same title (Lin, Hsieh & Kuo).
The collection holds 907 consecutive haematoxylin and eosin sections cut through
both kidneys of one mouse, every section retained and numbered in cutting order
and imaged at 40x (series NN, files NN_0001_Z1.ndpi to NN_0907_Z1.ndpi, one per
section; section 42 was not imaged). The images (906 native NDPI files, 1.07 TB)
are in the BioImage Archive (CC BY 4.0).

## Contents

| Path | Contents |
|---|---|
| `code/` | Analysis scripts, `check_numbers.py` and the quick-start notebook |
| `deposit_nn_z1/` | The four accompanying files of the archive entry: README.txt, metadata.csv, qc.csv, data_dictionary.csv (no images) |

In the BioImage Archive entry, `code/` sits in the deposit root next to the
accompanying files and the image folder `nn_z1/`. The scripts that need only the
tables find them in either place by default.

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

Recomputes every number the descriptor quotes from metadata.csv and qc.csv,
prints OK or MISMATCH per number and exits with code 1 on any mismatch.

## Quickstart

`code/quickstart/quickstart.ipynb`, run from `code` or `code/quickstart`, reads
`nn_z1/NN_0060_Z1.ndpi` from the deposit root (set NN_DEPOSIT to another deposit
folder, or NN_STACK_FILE to a read-only copy of the file). It verifies the file
against the MD5 in example_window.json, lists the pages, reads one 512 x 512
window at 40x and lists the sections. The saved outputs document a run on a copy
of NN_0060_Z1.

## Analysis scripts (need the native images)

Copy `code/config.example.json` to `config.json` and pass `--config config.json`;
paths resolve relative to the config file. Set `data_root` to the folder of the
downloaded BioImage Archive entry (the one holding metadata.csv and `nn_z1/`);
the default `..` is the deposit root when `code/` sits inside it. Results go to
`output_root` (default `../analysis-output`), which must lie outside the image
folder. Every script accepts `--help`.

| File | Purpose |
|---|---|
| read_headers.py | Header inventory (metadata.csv; Table 1): focal offsets, pages, dimensions, pixel size, scanner, software, acquisition time, JPEG settings, autofocus points, file sizes |
| screen_sections.py | Collection screen at 2.5x and 1.25x (tissue area, stain angle, profile tracking) and adjacent-section rigid screen in section order (qc.csv; run `--fetch`, then `--pairs`) |
| register_serial_sections.py | Registration functions used by the screen |
| package_io.py | Configuration, coded inventory and atomic file writes |

Run from the cached inputs of the original run, the screen script reproduced the
deposited values exactly for NN_0060_Z1 (`--fetch` record and cached crops), for
two section pairs (`--pairs` job) and for the profile assignment of sections 881
to 907. At the end of the series, where most sections hold one tissue piece, the
assignment keeps the piece with the profile it overlaps best; the original run
left that piece unassigned to profile A, which was corrected before deposit. The
screen writes more columns than the deposited qc.csv keeps (rigid transforms,
crop origins, local thresholds); qc.csv holds the values the descriptor uses.

## Licence

Code: MIT licence (LICENSE). Accompanying files in `deposit_nn_z1/`: CC BY 4.0.
