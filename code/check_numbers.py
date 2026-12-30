"""Recompute every number the descriptor quotes from the accompanying files (metadata.csv and qc.csv, and
changes_qc_v1.0_to_v1.1.csv in the repository root) and, for the
section spacing, from spacing/glom_sphere_fits.csv of this repository (via spacing_summary.py).

Each number is computed from the tables, formatted as the text writes it, and compared with the value stated in the
descriptor (CLAIMED below). Prints OK or MISMATCH per number; exit code 1 on any mismatch. Python standard library only.

Usage: python check_numbers.py [deposit_dir]   (default: the folder above this code directory if it holds metadata.csv,
otherwise the deposit_nn_z1 folder of this repository)
"""
import csv
import statistics
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
D = Path(sys.argv[1]) if len(sys.argv) > 1 else (HERE.parent if (HERE.parent / 'metadata.csv').is_file() else HERE.parent / 'deposit_nn_z1')
if not (D / 'metadata.csv').is_file():
    raise SystemExit(f'deposit not found: {D} (pass the folder holding metadata.csv)')

# The numbers the descriptor states (text, Table 1 and figure legends) and a few further summary values of the
# deposited tables and of README.txt (files per month, autofocus points, the spacing interval, radius and span).
CLAIMED = {
    'files': '907', 'sections numbered': '907', 'total size': '1.06 TB', 'nominal span at 5 um': '4.5 mm',
    'sections not imaged': '', 'files per section': '1',
    'files whose deposit name differs from the scanner name': 'NN_0006_Z1, NN_0007_Z1, NN_0293_Z1, NN_0294_Z1',
    'multi-plane files': '0', 'pages of the single-plane files': '8', 'macro pages per file': '2',
    'pixel size': '0.23047 × 0.23052 µm', 'scanner': 'C13220, unit serial 000046', 'software': 'NZAcquire 1.2.0.18; NZAcquire 3.3.10',
    'JPEG quality; chroma': '80; 4:4:4', 'acquisition period': '25 October 2018 to 21 December 2026',
    'files per month (2018-10; 2018-11; 2026-12)': '596; 300; 11', 'autofocus points per file (median; range)': '36; 6 to 89',
    'width range (px)': '19,200 to 161,280', 'height range (px)': '13,824 to 101,376',
    'accompanying files': '4',
    'slide rows of the collection screen': '907',
    'tissue area: median; range (mm2)': '69; 0.2 to 89.6',
    'stain angle: median (degrees)': '21.4',
    'tissue area: median, one decimal (mm2)': '68.6', 'stain angle: range (degrees)': '15.4 to 31.1',
    'sections within 3 scaled MAD of the median stain angle': '866 of 907',
    'pairs: profile A; profile B; total': '896; 906; 1,802',
    'median NCC: profile A; profile B': '0.74; 0.74', '5th percentile NCC: profile A; profile B': '0.60; 0.58',
    'pairs with NCC of 0.3 or above': '1,801 of 1,802',
    'median Dice of the registered profiles': '0.98',
    'section 41 to 42 and 42 to 43 NCC: profile A; profile B': '0.81, 0.83; 0.78, 0.83',
    'pairs below 0.3': 'B 294 to 295',
    'section 294 to 295 NCC: profile A; profile B': '0.68; 0.17', 'last section with profile A tracked': '897',
    'files with header fields read (pages, dimensions, pixel size, offsets)': '907',
    'pixel size at 40x, rounded (um)': '0.23', 'pixel size at 2.5x (um)': '3.69',
    'spacing: cortical regions; profiles; sections': '10; A, B; 120 to 700',
    'spacing: well-fitted clusters; their regions': '12; 5',
    'spacing: median (um); bootstrap 95% CI (um)': '4.0; 3.6 to 4.6', 'spacing: nominal 5 um outside the CI': 'yes',
    'spacing: median radius (um)': '31', 'spacing: span at the median spacing (mm)': '3.6',
    'spacing: nominal span longer than the estimated span by (%)': '25',
    'files acquired in 2018; in 2026': '896; 11',
    'image levels per file (magnifications)': '6 (40;20;10;5;2.5;1.25)',
    'pixel size at 1.25x, square approximation (um)': '7.375',
    'transitions between numbered slides': '906',
    'last section with profile B tracked': '907',
    'sections whose total area exceeds the tracked areas by more than 1 mm2': '16',
    'largest excess of total over tracked area (section: mm2)': '452: 7.89; 294: 6.84',
    'stain angle: scaled MAD; upper limit (degrees)': '2.37; 28.53',
    'sections above; below the 3 scaled MAD limits of the stain angle': '41; 0',
    'profile B area in sections 293; 294; 295 (mm2)': '34.81; 20.70; 34.76',
    'pair with the lowest Dice: pair; NCC; Dice': 'B 903 to 904; 0.38; 0.32',
    'release v1.0, section 41 to 43 NCC: profile A; profile B': '0.81; 0.81',
    'pair rows from v1.0 to v1.1: removed; added': '2; 4',
    'slide rows changed or added from v1.0 to v1.1; all from files scanned in 2026': '11; yes',
}

rd = lambda name: list(csv.DictReader(open(D / name, encoding='utf-8', newline='')))
M, Q = rd('metadata.csv'), rd('qc.csv')
f1, f2 = (lambda x: f'{x:.1f}'), (lambda x: f'{x:.2f}')
fl = lambda v: float(v)
sec = {r['acquisition_id']: int(r['section_number']) for r in M}
G = {}

G['files'] = str(len(M))
nums = sorted(sec.values())
assert all(r['acquisition_id'] == 'NN_%04d_Z1' % int(r['section_number']) and r['deposit_filename'] == r['acquisition_id'] + '.ndpi' for r in M)
G['sections numbered'] = str(nums[-1])
G['total size'] = f2(sum(int(r['file_size_bytes']) for r in M) / 1e12) + ' TB'
G['nominal span at 5 um'] = f1(nums[-1] * 5 / 1000) + ' mm'
G['sections not imaged'] = ', '.join(map(str, sorted(set(range(1, nums[-1] + 1)) - set(nums))))
G['files per section'] = str(max(nums.count(n) for n in set(nums)))
G['files whose deposit name differs from the scanner name'] = ', '.join(r['acquisition_id'] for r in M if r['deposit_filename'] != r['scanner_filename'])
G['multi-plane files'] = str(sum(r['n_z_planes'] != '1' for r in M))
G['pages of the single-plane files'] = ', '.join(sorted({r['n_pages'] for r in M if r['n_z_planes'] == '1'}))
one = lambda k: (lambda s: s.pop() if len(s) == 1 else f'not constant: {sorted(s)}')({r[k] for r in M})
G['macro pages per file'] = one('macro_pages')
G['pixel size'] = f"{one('mpp_x_um')} × {one('mpp_y_um')} µm"
G['scanner'] = f"{one('scanner_model')}, unit serial {one('scanner_serial')}"
G['software'] = '; '.join(sorted({r['software'] for r in M}))
G['JPEG quality; chroma'] = f"{one('jpeg_quality')}; {one('chroma_sampling')}"
dt = sorted(datetime.fromisoformat(r['scan_datetime_tiff']) for r in M)
G['acquisition period'] = f'{dt[0].day} {dt[0]:%B} to {dt[-1].day} {dt[-1]:%B} {dt[-1].year}' if dt[0].year == dt[-1].year else f'{dt[0].day} {dt[0]:%B} {dt[0].year} to {dt[-1].day} {dt[-1]:%B} {dt[-1].year}'
mon = {}
for r in M: mon[r['scan_datetime_tiff'][:7]] = mon.get(r['scan_datetime_tiff'][:7], 0) + 1
G['files per month (2018-10; 2018-11; 2026-12)'] = f"{mon.get('2018-10', 0)}; {mon.get('2018-11', 0)}; {mon.get('2026-12', 0)}" if len(mon) == 3 else str(mon)
fp = [int(r['n_focus_points']) for r in M]
G['autofocus points per file (median; range)'] = f'{statistics.median(fp):g}; {min(fp)} to {max(fp)}'
w = [int(r['width_px']) for r in M]; h = [int(r['height_px']) for r in M]
G['width range (px)'] = f'{min(w):,} to {max(w):,}'; G['height range (px)'] = f'{min(h):,} to {max(h):,}'
G['accompanying files'] = str(sum((D / n).is_file() for n in ('README.txt', 'metadata.csv', 'qc.csv', 'data_dictionary.csv')))

S = [r for r in Q if r['row_type'] == 'slide']
assert sorted(r['acquisition_id'] for r in S) == sorted(sec)
G['slide rows of the collection screen'] = str(sum(r['tissue_mm2'] != '' for r in S))
t = [fl(r['tissue_mm2']) for r in S]
G['tissue area: median; range (mm2)'] = f'{round(statistics.median(t))}; {f1(min(t))} to {f1(max(t))}'
a = [fl(r['stain_angle_deg']) for r in S]; med = statistics.median(a); mad = 1.4826 * statistics.median([abs(x - med) for x in a])
G['stain angle: median (degrees)'] = f1(med)
G['tissue area: median, one decimal (mm2)'] = f1(statistics.median(t))
G['stain angle: range (degrees)'] = f'{f1(min(a))} to {f1(max(a))}'
G['sections within 3 scaled MAD of the median stain angle'] = f'{sum(abs(x - med) <= 3 * mad for x in a)} of {len(a)}'
P = [r for r in Q if r['row_type'] == 'pair']
PA, PB = [r for r in P if r['profile'] == 'A'], [r for r in P if r['profile'] == 'B']
nc = lambda rows: [fl(r['ncc']) for r in rows]


def pct5(v):   # linear interpolation, as numpy.percentile
    v = sorted(v); k = (len(v) - 1) * .05; i = int(k); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


G['pairs: profile A; profile B; total'] = f'{len(PA)}; {len(PB)}; {len(P):,}'
G['median NCC: profile A; profile B'] = f'{f2(statistics.median(nc(PA)))}; {f2(statistics.median(nc(PB)))}'
G['5th percentile NCC: profile A; profile B'] = f'{f2(pct5(nc(PA)))}; {f2(pct5(nc(PB)))}'
G['pairs with NCC of 0.3 or above'] = f"{sum(x >= .3 for x in nc(P)):,} of {len(P):,}"
G['median Dice of the registered profiles'] = f2(statistics.median(fl(r['dice']) for r in P))
n42 = {(r['profile'], r['section_number']): fl(r['ncc']) for r in P if r['section_number'] in ('41', '42')}
G['section 41 to 42 and 42 to 43 NCC: profile A; profile B'] = '; '.join(f"{f2(n42[(p, '41')])}, {f2(n42[(p, '42')])}" for p in 'AB')
low = sorted((r['profile'], int(r['section_number']), sec[r['next_acquisition_id']]) for r in P if fl(r['ncc']) < .3)
G['pairs below 0.3'] = '; '.join(f'{p} {x} to {y}' for p, x, y in low)
p294 = {r['profile']: fl(r['ncc']) for r in P if r['section_number'] == '294'}
G['section 294 to 295 NCC: profile A; profile B'] = f"{f2(p294['A'])}; {f2(p294['B'])}"
G['last section with profile A tracked'] = str(max(int(r['section_number']) for r in S if r['profile_A_area_mm2']))
G['files with header fields read (pages, dimensions, pixel size, offsets)'] = str(sum(all(r[k] for k in ('n_pages', 'width_px', 'height_px', 'mpp_x_um', 'z_offsets_nm')) for r in M))
G['pixel size at 40x, rounded (um)'] = f2(float(one('mpp_x_um')))
G['pixel size at 2.5x (um)'] = f2(float(one('mpp_x_um')) * 16)

sys.path.insert(0, str(HERE))
from spacing_summary import summarise   # noqa: E402  (reads spacing/glom_sphere_fits.csv of this repository)
SP = summarise(); lo, hi = SP['bootstrap 95% CI (um)']
G['spacing: cortical regions; profiles; sections'] = f"{SP['regions']}; {', '.join(SP['profiles'])}; {SP['first section']} to {SP['last section']}"
G['spacing: well-fitted clusters; their regions'] = f"{SP['well-fitted clusters']}; {SP['regions with a well-fitted cluster']}"
G['spacing: median (um); bootstrap 95% CI (um)'] = f"{f1(SP['median spacing (um)'])}; {f1(lo)} to {f1(hi)}"
G['spacing: nominal 5 um outside the CI'] = 'yes' if not lo <= 5 <= hi else 'no'
G['spacing: median radius (um)'] = f"{SP['median radius (um)']:.0f}"
G['spacing: span at the median spacing (mm)'] = f1(SP['span at the median spacing (mm)'])
G['spacing: nominal span longer than the estimated span by (%)'] = f"{(SP['nominal span over estimated span'] - 1) * 100:.0f}"

G['files acquired in 2018; in 2026'] = f"{sum(r['scan_datetime_tiff'][:4] == '2018' for r in M)}; {sum(r['scan_datetime_tiff'][:4] == '2026' for r in M)}"
G['image levels per file (magnifications)'] = f"{one('pyramid_levels')} ({one('magnifications')})"
G['pixel size at 1.25x, square approximation (um)'] = f"{float(one('mpp_x_um')) * 32:.3f}"
G['transitions between numbered slides'] = str(len({(r['section_number'], r['next_acquisition_id']) for r in P}))
G['last section with profile B tracked'] = str(max(int(r['section_number']) for r in S if r['profile_B_area_mm2']))
ex = sorted(((fl(r['tissue_mm2']) - sum(fl(r[k]) for k in ('profile_A_area_mm2', 'profile_B_area_mm2') if r[k]), int(r['section_number'])) for r in S), reverse=True)
G['sections whose total area exceeds the tracked areas by more than 1 mm2'] = str(sum(e > 1 for e, _ in ex))
G['largest excess of total over tracked area (section: mm2)'] = '; '.join(f'{n}: {f2(e)}' for e, n in ex[:2])
G['stain angle: scaled MAD; upper limit (degrees)'] = f'{f2(mad)}; {f2(med + 3 * mad)}'
G['sections above; below the 3 scaled MAD limits of the stain angle'] = f'{sum(x > med + 3 * mad for x in a)}; {sum(x < med - 3 * mad for x in a)}'
bA = {int(r['section_number']): fl(r['profile_B_area_mm2']) for r in S if r['profile_B_area_mm2']}
G['profile B area in sections 293; 294; 295 (mm2)'] = '; '.join(f2(bA[n]) for n in (293, 294, 295))
dm = min(P, key=lambda r: fl(r['dice']))
G['pair with the lowest Dice: pair; NCC; Dice'] = f"{dm['profile']} {int(dm['section_number'])} to {sec[dm['next_acquisition_id']]}; {f2(fl(dm['ncc']))}; {f2(fl(dm['dice']))}"
CH = list(csv.DictReader(open(HERE.parent / 'changes_qc_v1.0_to_v1.1.csv', encoding='utf-8', newline='')))   # in the repository root
g43 = {r['profile']: fl(r['ncc_v1.0']) for r in CH if r['change'] == 'removed' and r['acquisition_id'] == 'NN_0041_Z1' and r['next_acquisition_id'] == 'NN_0043_Z1'}
G['release v1.0, section 41 to 43 NCC: profile A; profile B'] = f"{f2(g43['A'])}; {f2(g43['B'])}"
G['pair rows from v1.0 to v1.1: removed; added'] = f"{sum(r['row_type'] == 'pair' and r['change'] == 'removed' for r in CH)}; {sum(r['row_type'] == 'pair' and r['change'] == 'added' for r in CH)}"
cs = {r['acquisition_id'] for r in CH if r['row_type'] == 'slide'}
y26 = {r['acquisition_id'] for r in M if r['scan_datetime_tiff'][:4] == '2026'}
G['slide rows changed or added from v1.0 to v1.1; all from files scanned in 2026'] = f"{len(cs)}; {'yes' if cs == y26 else 'no'}"

bad = []
for k, want in CLAIMED.items():
    got = G[k]; good = got == want
    print(('OK  ' if good else 'MISMATCH'), f'{k}: computed {got} | stated {want}')
    if not good: bad.append(k)
assert set(G) == set(CLAIMED)
print(f'\n{len(CLAIMED)} numbers checked; MISMATCHES:', bad if bad else 'none')
sys.exit(1 if bad else 0)
