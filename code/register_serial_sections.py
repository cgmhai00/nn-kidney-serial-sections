"""Rigid registration helpers shared by the collection low-resolution screen (screen_sections.py).
M maps fixed (y,x,1) to moving (y,x,1). No entry point; no image reads on import.
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "2"
import numpy as np
from scipy import ndimage as ndi
from skimage import color, morphology
from skimage.registration import phase_cross_correlation
from skimage.transform import downscale_local_mean
UM40 = 10000.0 / 43389.0


def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.integer): return int(o)
    if isinstance(o, np.bool_): return bool(o)
    if isinstance(o, np.ndarray): return clean(o.tolist())
    return o


def grey(rgb): return np.rint(255 - rgb.astype(np.float32).mean(-1)).astype(np.uint8)


def tissue_mask_125(rgb):
    """Tissue mask at 1.25x: HSV saturation > 0.08 and value < 0.95, closing with a disk of radius 3, then removal of objects of up to 1,250 pixels and holes of up to 5,000 pixels."""
    hsv = color.rgb2hsv(rgb)
    m = (hsv[..., 1] > 0.08) & (hsv[..., 2] < 0.95)
    m = morphology.closing(m, morphology.disk(3))
    m = morphology.remove_small_objects(m, max_size=1250)
    return morphology.remove_small_holes(m, max_size=5000)


def bp(g, s1=1, s2=8): g = g.astype(np.float32); return ndi.gaussian_filter(g, s1) - ndi.gaussian_filter(g, s2)


def ncc(a, b):
    a = a.astype(np.float64) - a.mean(); b = b.astype(np.float64) - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 0 else float('nan')


def shiftm(d): m = np.eye(3); m[:2, 2] = d; return m


def rotm(theta_deg, flip=False):
    t = np.deg2rad(theta_deg); m = np.eye(3); m[:2, :2] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]
    if flip: m = m @ np.diag([1., -1., 1.])
    return m


def warp_a(img, M, shape, order=1, cval=0.):
    return ndi.affine_transform(img.astype(np.float32), M[:2, :2], M[:2, 2], output_shape=shape, order=order, cval=cval, prefilter=False)


def Sm(d):
    """small-grid -> full-grid coordinates for downscale_local_mean blocks (block centre at d*i + (d-1)/2)"""
    m = np.diag([d, d, 1.]); m[:2, 2] = (d - 1) / 2; return m


def small(a, ds):
    return a.astype(np.float32) if ds == 1 else downscale_local_mean(a.astype(np.float32), (ds, ds))


def overlap_score(f, w, fm, wm):
    ov = fm & wm
    if ov.sum() < 100: return -2.
    return ncc(f[ov], w[ov]) * ov.sum() / max(fm.sum(), wm.sum())


def rigid(fg, fm, mg, mm, search=True, M0=None, ds=(16, 4, 2)):
    """fg/mg uint8 grey, fm/mm bool masks. Returns M (fixed->moving, full res), info."""
    cf = np.array(ndi.center_of_mass(fm)); cm = np.array(ndi.center_of_mass(mm))
    feats = {}
    def stage(d):
        if d not in feats:
            F = small(fg, d) / 255 * small(fm, d); Mi = small(mg, d) / 255 * small(mm, d)
            feats[d] = (F, Mi, small(fm, d) > .5, small(mm, d) > .5)
        return feats[d]
    def evaluate(M, d):
        F, Mi, FM, MM = stage(d); S = Sm(d); Ms = np.linalg.inv(S) @ M @ S
        w = warp_a(Mi, Ms, F.shape); wm = warp_a(MM, Ms, F.shape) > .5
        s = phase_cross_correlation(F, w, normalization=None)[0]
        Ms = Ms @ shiftm(-s); w = warp_a(Mi, Ms, F.shape); wm = warp_a(MM, Ms, F.shape) > .5
        return overlap_score(F, w, FM, wm), S @ Ms @ np.linalg.inv(S)
    cand = lambda th, fl: shiftm(cm) @ rotm(th, fl) @ shiftm(-cf)
    best = (-3, None, 0., False)
    if search:
        for fl in (False, True):
            for th in np.arange(-180, 180, 4.):
                s, M = evaluate(cand(th, fl), ds[0])
                if s > best[0]: best = (s, M, th, fl)
        th0, fl = best[2], best[3]; best = (-3, None, th0, fl)   # scores are not comparable across ds; restart at ds[1]
        for th in th0 + np.arange(-4, 4.01, .5):
            s, M = evaluate(cand(th, fl), ds[1])
            if s > best[0]: best = (s, M, th, fl)
    else:
        M0 = np.eye(3) if M0 is None else M0
        for th in np.arange(-1, 1.01, .25):
            s, M = evaluate(M0 @ shiftm(cf) @ rotm(th) @ shiftm(-cf), ds[1])
            if s > best[0]: best = (s, M, th, False)
    M = best[1]
    if ds[2]:  # sub-pixel band-pass translation
        d = ds[2]; F, Mi, FM, MM = stage(d); S = Sm(d); Ms = np.linalg.inv(S) @ M @ S
        w = warp_a(small(mg, d), Ms, F.shape)
        s = phase_cross_correlation(bp(small(fg, d), 1, 6), bp(w, 1, 6), upsample_factor=4, normalization=None)[0]
        if np.hypot(*s) < 8: M = S @ (Ms @ shiftm(-s)) @ np.linalg.inv(S)
    mirror = bool(np.linalg.det(M[:2, :2]) < 0)
    return M, dict(rigid_score=best[0], angle_deg=best[2], mirror=mirror)


def pair_ncc(f, w):
    m = (f > 15.3) & (w > 15.3)   # tissue pixels only: grey/255 > 0.06 in both images
    return ncc(f[m], w[m]) if m.sum() > 100 else float('nan')
