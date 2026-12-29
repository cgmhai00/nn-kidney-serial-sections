# Release v1.1.1 (December 2026)

Data Descriptor: Whole-slide images of 907 consecutive sections through both kidneys of a single mouse at 40x magnification (Lin, Hsieh & Kuo). Images: BioImage Archive S-BIAD4347.

## What changed
- code/quickstart/quickstart.ipynb: the saved output of the last cell still showed the v1.0 tables (906 files, section 42 not imaged, 895 and 905 pairs). It now shows the v1.1 tables: 907 files, no section without an image, 896 (A) and 906 (B) pairs. That cell reads only metadata.csv and qc.csv; the outputs of the other cells, from NN_0060_Z1.ndpi, are unchanged.
- The notebook introduction and code/check_numbers.py no longer say that the code and the tables sit in the BioImage Archive entry: the entry holds nn_z1/ and README.txt, and the tables are in deposit_nn_z1/ of this repository.
- README.md: title as in the descriptor; the contents table lists every file.
- metadata.csv, qc.csv, data_dictionary.csv, deposit_nn_z1/README.txt and the analysis scripts are identical to v1.1.0. check_numbers.py: 38 numbers, no mismatch.
