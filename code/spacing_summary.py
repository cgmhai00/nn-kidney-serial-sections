"""Summarise the section-spacing estimate of the descriptor from spacing/glom_sphere_fits.csv.

The table holds one row per cluster of nuclei (mostly glomerular tufts) fitted with a model of a sphere cut into
sections of equal thickness (see spacing/README.md). This script applies the selection the descriptor states and
prints the numbers of the Technical validation paragraph "Section spacing": the regions sampled, the well-fitted
clusters, the median spacing with its bootstrap 95% confidence interval, the median radius and the span of the
series at the median spacing. Python standard library only.

Usage: python spacing_summary.py [path to glom_sphere_fits.csv]
"""
import csv
import random
import statistics
import sys
from pathlib import Path

FITS = Path(__file__).resolve().parent.parent / 'spacing' / 'glom_sphere_fits.csv'
REPEATED_REGIONS = {11: 3}   # region 11 is a second run on the stack of region 3 (profile A, from section 425)
R2_MIN, R_MIN, R_MAX = 0.3, 20.0, 50.0   # well fitted: R2 above 0.3, radius 20 to 50 um
SECTIONS_PER_STACK, N_SECTIONS, NOMINAL_UM = 51, 907, 5.0
N_BOOT, SEED = 10_000, 1


def percentile(v, p):   # linear interpolation, as numpy.percentile
    v = sorted(v); k = (len(v) - 1) * p / 100; i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


def summarise(path=FITS):
    rows = [r for r in csv.DictReader(open(path, encoding='utf-8', newline=''))
            if int(r['region']) not in REPEATED_REGIONS]
    regions = {}
    for r in rows:
        regions[int(r['region'])] = (r['prof'], int(r['start']))
    good = [r for r in rows if float(r['r2']) > R2_MIN and R_MIN <= float(r['R']) <= R_MAX]
    t = [float(r['t']) for r in good]
    rng = random.Random(SEED)
    boot = [statistics.median(rng.choices(t, k=len(t))) for _ in range(N_BOOT)]
    med = statistics.median(t)
    return {
        'regions': len(regions),
        'profiles': sorted({p for p, _ in regions.values()}),
        'first section': min(s for _, s in regions.values()),
        'last section': max(s for _, s in regions.values()) + SECTIONS_PER_STACK - 1,
        'well-fitted clusters': len(good),
        'regions with a well-fitted cluster': len({int(r['region']) for r in good}),
        'median spacing (um)': med,
        'bootstrap 95% CI (um)': (percentile(boot, 2.5), percentile(boot, 97.5)),
        'median radius (um)': statistics.median(float(r['R']) for r in good),
        'span at the median spacing (mm)': N_SECTIONS * med / 1000,
        'nominal span over estimated span': NOMINAL_UM / med,
    }


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for k, v in summarise(Path(sys.argv[1]) if len(sys.argv) > 1 else FITS).items():
        print(f'{k}: {v}')
