"""Collection screen and adjacent-section screen of the NN single-plane collection (qc.csv; Figure 2).

--fetch: per file, the 2.5x and 1.25x pages at focal offset 0: tissue area and pieces at 1.25x, Macenko stain angle at 2.5x, the two
largest tissue profiles (grey crops and masks cached), scanner focus-point count (tag 65439).
--pairs: profile identity carried from section to section by rigid overlap at 1.25x; rigid registration at 2.5x of each pair of
consecutive sections in section_number order, profiles A and B separately, with the normalised
cross-correlation (NCC), Dice, rotation, reflection, the 3 x 3 transform and both crop origins; the pair across a section without
an image is a gap_pair (a file marked repeat in an optional acquisition_role column would be paired with the file of its section as a
repeat_pair, outside the local rule; the deposit has none).
Local rule: NCC below the median minus 3 x 1.4826 x MAD of the same profile over the pairs within 20 positions either side.
Outputs in output_root: screen_summary.json, screen_slides.csv, screen_pairs.csv.
Run --fetch, then --pairs.
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import json, csv, time, traceback
from multiprocessing import Pool
import numpy as np, tifffile
from scipy import ndimage as ndi
import register_serial_sections as P40
from package_io import metadata, image_path, parser, work, scrub

CACHE = work("lowres")
NPROF = 2   # tissue profiles A and B per slide
MM2_125 = (P40.UM40 * 32 / 1000) ** 2
WIN = 20


def macenko(rgb, Io=255.0, beta=0.15, alpha=1.0):
    """H and E unit OD vectors (Macenko et al. 2009); returns (h, e, angle_deg, n_px)."""
    x = rgb.reshape(-1, 3).astype(np.float64); od = -np.log((x + 1) / Io); od = od[(od > beta).all(1)]
    if len(od) > 400000: od = od[np.random.default_rng(0).choice(len(od), 400000, replace=False)]
    w, v = np.linalg.eigh(np.cov(od.T)); v = v[:, [1, 2]]
    if v[0, 0] < 0: v[:, 0] *= -1
    if v[0, 1] < 0: v[:, 1] *= -1
    th = od @ v; phi = np.arctan2(th[:, 1], th[:, 0]); lo, hi = np.percentile(phi, alpha), np.percentile(phi, 100 - alpha)
    a = v @ np.array([np.cos(lo), np.sin(lo)]); b = v @ np.array([np.cos(hi), np.sin(hi)])
    h, e = (a, b) if a[0] > b[0] else (b, a); h = h / np.linalg.norm(h); e = e / np.linalg.norm(e)
    return h.tolist(), e.tolist(), float(np.degrees(np.arccos(np.clip(h @ e, -1, 1)))), int(len(od))


def file_list():
    return sorted([dict(key=r["acquisition_id"], slide=r["slide"], true=int(r["section_number"]), role=r.get("acquisition_role", "primary"),
                        bytes=int(r["file_size_bytes"]), path=image_path(r), serial=r["scanner_serial"], ym=r["scan_datetime_tiff"][:7])
                   for r in metadata()], key=lambda d: (d["true"], d["role"] != "primary"))


def save_json(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(P40.clean(obj), f, indent=1)
    os.replace(tmp, path)


def save_csv(path, rows, cols):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    os.replace(tmp, path)


def fetch(d):
    key = d['key']; js = os.path.join(CACHE, key + '.json')
    if os.path.exists(js): return key, 'cached'
    t = time.time()
    try:
        tf = tifffile.TiffFile(d['path']); pg = {}; off25 = []; nfp = None
        for p in tf.pages:
            if 65421 not in p.tags: continue
            mag, off = float(p.tags[65421].value), (p.tags[65424].value if 65424 in p.tags else 0)
            if mag == 2.5: off25.append(int(off))
            if mag == 40 and off == 0 and nfp is None: nfp = len(p.tags[65439].value) // 3 if 65439 in p.tags else 0
            if mag in (1.25, 2.5) and off == 0: pg[mag] = p
        r25 = pg[2.5].asarray()
        if 1.25 in pg: r125 = pg[1.25].asarray(); src125 = 'page'
        else:   # a file without a 1.25x page: 2 x 2 mean of the 2.5x page
            h2, w2 = r25.shape[0] // 2 * 2, r25.shape[1] // 2 * 2
            r125 = np.rint(r25[:h2, :w2].astype(np.float32).reshape(h2 // 2, 2, w2 // 2, 2, 3).mean((1, 3))).astype(np.uint8); src125 = 'from_2p5x'
        tf.close()
        lab = ndi.label(P40.tissue_mask_125(r125))[0]
        sizes = np.bincount(lab.ravel())[1:]
        order = np.argsort(-sizes)[:NPROF] + 1
        rec = dict({k: v for k, v in d.items() if k != 'path'}, shape_125=list(r125.shape[:2]), shape_25=list(r25.shape[:2]), level_125=src125,
                   z_offsets_2p5x_pages=sorted(off25), z_offset_used=0, n_focus_points=nfp,
                   tissue_mm2=float(sizes.sum() * MM2_125), n_pieces_ge_1mm2=int((sizes * MM2_125 >= 1).sum()), profiles=[])
        h, e, ang, npx = macenko(r25); rec.update(stain_angle_deg=ang, stain_n_px=npx)
        arr = {}
        for i, lb in enumerate(order):
            ys, xs = np.where(lab == lb); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            Y0, Y1, X0, X1 = max(2 * y0 - 16, 0), min(2 * y1 + 16, r25.shape[0]), max(2 * x0 - 16, 0), min(2 * x1 + 16, r25.shape[1])
            rec['profiles'].append(dict(label=int(lb), area_mm2=float(sizes[lb - 1] * MM2_125), bbox125=[int(y0), int(y1), int(x0), int(x1)],
                                        crop25_origin=[int(Y0), int(X0)]))
            arr[f'g125_{i}'] = P40.grey(r125[y0:y1, x0:x1]); arr[f'm125_{i}'] = lab[y0:y1, x0:x1] == lb
            m25 = np.repeat(np.repeat(lab == lb, 2, 0), 2, 1)[Y0:Y1, X0:X1]
            g25 = P40.grey(r25[Y0:Y1, X0:X1]); m25 = m25[:g25.shape[0], :g25.shape[1]]
            arr[f'g25_{i}'] = g25; arr[f'm25_{i}'] = m25
        tmp = os.path.join(CACHE, key + '.tmp.npz'); np.savez_compressed(tmp, **arr); os.replace(tmp, os.path.join(CACHE, key + '.npz'))
        rec['seconds'] = time.time() - t
        save_json(js, rec); return key, round(rec['seconds'], 1)
    except Exception:
        return key, 'ERROR ' + scrub(traceback.format_exc())


def load(key):
    rec = json.load(open(os.path.join(CACHE, key + '.json'), encoding='utf-8'))
    z = np.load(os.path.join(CACHE, key + '.npz')); return rec, {k: z[k] for k in z.files}


def pair_job(a):
    pn, ka, ia, kb, ib, ta, tb, ptype = a
    base = dict(profile=pn, a=ta, b=tb, file_a=ka, file_b=kb, pair_type=ptype)
    try:
        ra, A = load(ka); rb, B = load(kb)
        fg, fm, mg, mm = A[f'g25_{ia}'], A[f'm25_{ia}'], B[f'g25_{ib}'], B[f'm25_{ib}']
        t = time.time()
        M, info = P40.rigid(fg, fm, mg, mm, search=True, ds=(8, 2, 1))
        w = P40.warp_a(mg, M, fg.shape); wm = P40.warp_a(mm.astype(np.float32), M, fg.shape) > .5
        dice = float(2 * (fm & wm).sum() / (fm.sum() + wm.sum()))
        return dict(base, ncc=P40.pair_ncc(fg.astype(np.float32), w), dice=dice, angle_deg=info['angle_deg'], mirror=info['mirror'],
                    rigid_M=np.asarray(M).tolist(), crop25_origin_a=ra['profiles'][ia]['crop25_origin'],
                    crop25_origin_b=rb['profiles'][ib]['crop25_origin'], seconds=time.time() - t)
    except Exception:
        return dict(base, error=scrub(traceback.format_exc()))


def ident_job(pc):
    """rigid overlap scores (rigid search at 1.25x, ds = (4, 2, None)) of profiles a of key prev and b of key cur"""
    prev, cur = pc
    rp, A = load(prev); rc, B = load(cur)
    sc = lambda a, b: P40.rigid(A[f'g125_{a}'], A[f'm125_{a}'], B[f'g125_{b}'], B[f'm125_{b}'], search=True, ds=(4, 2, None))[1]['rigid_score']
    return pc, {(a, b): sc(a, b) for a in range(len(rp['profiles'])) for b in range(len(rc['profiles']))}


def assign(prev_ids, s):
    """profile indices [A, B] of the current section from the previous section's [A, B] and the overlap scores s[(prev, cur)].
    Two tracked profiles and two pieces: the pairing with the higher summed score. Otherwise (the end of the series, where sections
    hold one piece) each tracked profile keeps its best-matching piece, the better-scoring one when they compete; an untracked
    profile stays untracked. (The original run gave [0, None] here without a score; this was corrected before the values were deposited.)"""
    pA, pB = prev_ids; ncur = 1 + max(b for _, b in s) if s else 0
    if pA is not None and pB is not None and ncur >= 2:
        return [0, 1] if s[(pA, 0)] + s[(pB, 1)] >= s[(pA, 1)] + s[(pB, 0)] else [1, 0]
    best = {i: max(range(ncur), key=lambda b: s[(p, b)]) for i, p in enumerate((pA, pB)) if p is not None and ncur}
    if len(best) == 2 and best[0] == best[1]:
        keep = 0 if s[(pA, best[0])] >= s[(pB, best[1])] else 1; best = {keep: best[keep]}
    return [best.get(0), best.get(1)]


def rolling_flags(pairs):
    x = np.array([p['ncc'] for p in pairs], float)
    for i in range(len(x)):
        w = x[max(0, i - WIN): i + WIN + 1]; w = w[np.isfinite(w)]
        med = np.median(w); mad = np.median(np.abs(w - med)); thr = med - 3 * 1.4826 * mad
        pairs[i]['local_threshold'] = float(thr); pairs[i]['flag'] = bool(not np.isfinite(x[i]) or x[i] < thr)
    return pairs


def q(v, p): return float(np.percentile(v, p))


def summarise(files, pairs, recs):
    out = dict(method='collection screen and adjacent-section screen, single-plane collection', n_files_listed=len(files),
               created=time.strftime('%Y-%m-%dT%H:%M:%S'), n_slides_processed=len(recs))
    out['missing'] = sorted(set(f['key'] for f in files) - set(r['key'] for r in recs))
    R = [r for r in recs if r['role'] == 'primary']
    ang = np.array([r['stain_angle_deg'] for r in R]); med = np.median(ang); mad = np.median(np.abs(ang - med))
    nfp = np.array([r['n_focus_points'] for r in recs if r['n_focus_points'] is not None])
    out['slides'] = dict(n_primary=len(R), n_repeat=len(recs) - len(R),
                         tissue_mm2=dict(median=float(np.median([r['tissue_mm2'] for r in R])), min=float(min(r['tissue_mm2'] for r in R)), max=float(max(r['tissue_mm2'] for r in R))),
                         stain_angle=dict(median=float(med), p5=q(ang, 5), p95=q(ang, 95), n_within_3mad=int((np.abs(ang - med) <= 3 * 1.4826 * mad).sum())),
                         multi_plane_offsets={r['key']: r['z_offsets_2p5x_pages'] for r in recs if len(r['z_offsets_2p5x_pages']) > 1},
                         focus_points=dict(median=float(np.median(nfp)), min=int(nfp.min()), max=int(nfp.max())) if len(nfp) else None)
    out['pairs'] = {}
    for pn in ('A', 'B'):
        Pp = [p for p in pairs if p['profile'] == pn and p['pair_type'] != 'repeat_pair' and 'error' not in p]
        x = np.array([p['ncc'] for p in Pp])
        out['pairs'][f'NN_{pn}'] = dict(n_pairs=len(Pp), n_errors=len([p for p in pairs if p['profile'] == pn and 'error' in p]),
                                        ncc_median=float(np.median(x)), ncc_p5=q(x, 5), n_ge_0p3=int((x >= 0.3).sum()),
                                        dice_median=float(np.median([p['dice'] for p in Pp])), n_reflected=sum(p['mirror'] for p in Pp),
                                        n_below_local_threshold=sum(p['flag'] for p in Pp),
                                        gap_pair=[[p['a'], p['b'], p['ncc']] for p in Pp if p['pair_type'] == 'gap_pair'],
                                        repeat_pair=[[p['file_a'], p['file_b'], p['ncc']] for p in pairs if p['profile'] == pn and p['pair_type'] == 'repeat_pair' and 'error' not in p])
    return out


SLIDE_COLS = ['key', 'slide', 'true', 'role', 'bytes', 'serial', 'ym', 'z_offsets_2p5x_pages', 'z_offset_used', 'n_focus_points', 'level_125',
              'tissue_mm2', 'n_pieces_ge_1mm2', 'stain_angle_deg', 'stain_n_px', 'profile0_area_mm2', 'profile1_area_mm2', 'profile_A_index', 'profile_B_index']
PAIR_COLS = ['profile', 'pair_type', 'a', 'b', 'file_a', 'file_b', 'ncc', 'dice', 'local_threshold', 'flag', 'angle_deg', 'mirror',
             'M00', 'M01', 'M02', 'M10', 'M11', 'M12', 'crop25_origin_a', 'crop25_origin_b', 'error']


def main():
    ap = parser(__doc__); ap.add_argument('--fetch', action='store_true'); ap.add_argument('--pairs', action='store_true')
    ap.add_argument('--procs', type=int, default=6); a = ap.parse_args()
    os.makedirs(CACHE, exist_ok=True)
    files = file_list(); print('files', len(files), 'repeat', [f['key'] for f in files if f['role'] == 'repeat'], flush=True)
    if a.fetch:
        t = time.time()
        with Pool(a.procs) as pool:
            for i, (k, s) in enumerate(pool.imap_unordered(fetch, files)):
                if i % 50 == 0 or str(s).startswith('ERROR'): print(time.strftime('%H:%M:%S'), i, k, s, round(time.time() - t), flush=True)
    if a.pairs:
        recs = {f['key']: json.load(open(os.path.join(CACHE, f['key'] + '.json'), encoding='utf-8'))
                for f in files if os.path.exists(os.path.join(CACHE, f['key'] + '.json'))}
        if not recs: raise SystemExit(f'No cached records in {CACHE}; run --fetch first')
        seq = [r for r in sorted(recs.values(), key=lambda r: r['true']) if r['role'] == 'primary']
        while seq and len(seq[0]['profiles']) < 2: seq = seq[1:]
        idpairs = [(p['key'], c['key']) for p, c in zip(seq[:-1], seq[1:])]
        prim = {r['true']: r['key'] for r in seq}
        rep = [(prim[r['true']], r['key']) for r in recs.values() if r['role'] == 'repeat' and r['true'] in prim]
        t = time.time()
        with Pool(a.procs) as pool: S4 = dict(pool.map(ident_job, idpairs + rep))
        print('identity scores', len(S4), round(time.time() - t), 's', flush=True)
        ids = {seq[0]['key']: [0, 1]}
        for prev, cur in idpairs: ids[cur] = assign(ids[prev], S4[(prev, cur)])
        for pk, rk in rep: ids[rk] = assign(ids[pk], S4[(pk, rk)])
        save_json(os.path.join(CACHE, '_nn_identity.json'), dict(ids=ids))
        gid = lambda k, pi: (ids[k] + [None, None])[pi]
        jobs = []
        for pi, pn in enumerate(('A', 'B')):
            for ka, kb in idpairs + rep:
                if gid(ka, pi) is None or gid(kb, pi) is None: continue
                ta, tb = recs[ka]['true'], recs[kb]['true']
                ptype = 'repeat_pair' if (ka, kb) in rep else ('adjacent' if tb == ta + 1 else 'gap_pair')
                jobs.append((pn, ka, gid(ka, pi), kb, gid(kb, pi), ta, tb, ptype))
        print('pair jobs', len(jobs), flush=True)
        t = time.time(); res = []
        with Pool(a.procs) as pool:
            for i, r in enumerate(pool.imap_unordered(pair_job, jobs, chunksize=4)):
                res.append(r)
                if i % 100 == 0 or 'error' in r: print(time.strftime('%H:%M:%S'), i, r.get('profile'), r.get('a'), round(r.get('ncc', -9), 3), r.get('error', '')[-300:], round(time.time() - t), flush=True)
        pairs = []
        for pn in ('A', 'B'):
            pairs += rolling_flags(sorted([r for r in res if r['profile'] == pn and r['pair_type'] != 'repeat_pair' and 'error' not in r], key=lambda r: r['a']))
        pairs += [r for r in res if r['pair_type'] == 'repeat_pair' and 'error' not in r] + [r for r in res if 'error' in r]
        for p in pairs:
            if 'rigid_M' in p: p.update({f'M{i}{j}': p['rigid_M'][i][j] for i in (0, 1) for j in (0, 1, 2)})
        srows = []
        for r in sorted(recs.values(), key=lambda r: (r['true'], r['role'] != 'primary')):
            pr = r['profiles']; srows.append(dict(r, z_offsets_2p5x_pages=';'.join(map(str, r['z_offsets_2p5x_pages'])),
                                                  profile0_area_mm2=pr[0]['area_mm2'] if pr else '', profile1_area_mm2=pr[1]['area_mm2'] if len(pr) > 1 else '',
                                                  profile_A_index=gid(r['key'], 0) if r['key'] in ids else '', profile_B_index=gid(r['key'], 1) if r['key'] in ids else ''))
        save_csv(work('screen_slides.csv'), srows, SLIDE_COLS)
        save_csv(work('screen_pairs.csv'), [dict(p, error=p.get('error', '')[-300:]) for p in pairs], PAIR_COLS)
        save_json(work('screen_summary.json'), summarise(files, pairs, list(recs.values())))
        print('written', work('screen_summary.json'), flush=True)


if __name__ == "__main__":
    main()
