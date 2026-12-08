"""Header-only extraction and inventory summaries of the NN single-plane collection (metadata.csv; Table 1)."""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "2"
import csv, collections
import numpy as np, tifffile
from package_io import metadata, image_path, parser, work, mkdirs, write_json, scrub
NSL = 907   # sections numbered in cutting order
def tag_dict(p): return {k.code: k.value for k in p.tags.values()}


def local_file(ser, mode, n, path):
    t = tifffile.TiffFile(path); pages = t.pages; P = []
    for i, p in enumerate(pages):
        tg = tag_dict(p); P.append(dict(i=i, mag=tg.get(65421), z=tg.get(65424, 0), w=p.imagewidth, h=p.imagelength, tg=tg))
    p40 = [d for d in P if d['mag'] == 40.0]; z = sorted(d['z'] for d in p40); tg = p40[0]['tg']
    mags = sorted(set(d['mag'] for d in P if d['mag'] and d['mag'] > 0), reverse=True)
    fp = np.asarray(tg.get(65439, []), dtype=float).reshape(-1, 3) if 65439 in tg else np.zeros((0, 3))
    if len(fp) > 1:
        d = np.hypot(fp[:, None, 0] - fp[None, :, 0], fp[:, None, 1] - fp[None, :, 1]); np.fill_diagonal(d, np.inf); nn_mm = float(np.median(d.min(1)) / 1e6)
    else: nn_mm = None
    dims = {(d['w'], d['h']) for d in p40}
    rec = dict(acquisition_id=f'{ser}_{n:04d}_{mode}', series=ser, slide=n, mode=mode, file_size_bytes=os.path.getsize(path),
               n_pages=len(pages), n_z_planes=len(z), z_offsets_nm=';'.join(str(v) for v in z), step_nm=(z[1] - z[0]) if len(z) > 1 else '',
               pyramid_levels=len(mags), magnifications=';'.join(f'{m:g}' for m in mags), macro_pages=sum(1 for d in P if d['mag'] in (-1.0, -2.0)),
               width_px=p40[0]['w'], height_px=p40[0]['h'], planes_same_dims=len(dims) == 1,
               mpp_x_um=round(1e4 * tg[282][1] / tg[282][0], 5), mpp_y_um=round(1e4 * tg[283][1] / tg[283][0], 5),
               scanner_model=tg.get(272), scanner_serial=tg.get(65442), software=tg.get(305), scan_datetime_tiff=tg.get(306, '').replace(':', '-', 2).replace(' ', 'T'),
               jpeg_quality=tg.get(65444), chroma_sampling='4:4:4' if tuple(tg.get(530, (2, 2))) == (1, 1) else str(tg.get(530)),
               n_focus_points=int(len(fp)), focus_point_nn_spacing_mm=round(nn_mm, 3) if nn_mm else '')
    t.close(); return rec


def collection(recs):
    if not recs: raise SystemExit('No metadata rows selected')
    R = recs; nums = collections.Counter(r['slide'] for r in R)
    ok = [r for r in R if not r['error']]
    out = dict(n_files=len(R), total_bytes=sum(r['bytes'] for r in R), unique_sections=len(nums), min_section=min(nums), max_section=max(nums),
               missing_section_numbers=sorted(set(range(1, NSL + 1)) - set(nums)), duplicate_section_numbers=sorted(k for k, v in nums.items() if v > 1),
               header_errors=sorted(r['slide'] for r in R if r['error']),
               n_planes=dict(collections.Counter(str(r['n_z']) for r in ok)), z_sets=dict(collections.Counter(','.join(map(str, r['z_nm'])) for r in ok)),
               jpeg_q=dict(collections.Counter(','.join(map(str, sorted(set(r['q'])))) for r in ok)), mag=dict(collections.Counter(str(r['mag']) for r in ok)),
               serial=dict(collections.Counter(r['serial'] for r in ok)), year_month=dict(sorted(collections.Counter(r['ym'] for r in ok).items())),
               gb_median=round(float(np.median([r['bytes'] for r in R])) / 1e9, 3), gb_range=[round(min(r['bytes'] for r in R) / 1e9, 3), round(max(r['bytes'] for r in R) / 1e9, 3)])
    out['anomalies'] = dict(
        unreadable=[f"{r['series']}_{r['slide']:04d}_{r['mode']}" for r in R if r['error']],
        not_40x=[f"{r['series']}_{r['slide']:04d}_{r['mode']}" for r in ok if r['mag'] != 40.0],
        jpeg_q_not_80=[f"{r['series']}_{r['slide']:04d}_{r['mode']}" for r in ok if set(r['q']) != {80}])
    return out


def main():
    parser(__doc__).parse_args()
    records, current, errors = [], [], []
    for row in metadata():
        s, n, m = row["series"], row["slide"], row["mode"]
        path = image_path(row)
        # A file whose header cannot be read is recorded as an error with its size on disk.
        try:
            d = local_file(s, m, n, path)
            current.append(d)
            z = [int(v) for v in d["z_offsets_nm"].split(";")]
            r = dict(series=s, mode=m, slide=n, bytes=d["file_size_bytes"], error=False,
                     n_z=len(z), z_nm=z, mag=float(d["magnifications"].split(";")[0]), q=[d["jpeg_quality"]],
                     serial=d["scanner_serial"], ym=d["scan_datetime_tiff"][:7])
        except Exception as e:
            r = dict(series=s, mode=m, slide=n, bytes=os.path.getsize(path), error=True)
            errors.append(dict(acquisition_id=row["acquisition_id"], error=scrub(e)))
        records.append(r)
    mkdirs(work())
    if current:
        fn = work("headers_per_file.csv")
        with open(fn + ".tmp", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(current[0]))
            w.writeheader(); w.writerows(current)
        os.replace(fn + ".tmp", fn)
    write_json(work("headers.json"), dict(collection=collection(records), read_errors=errors))


if __name__ == "__main__":
    main()
