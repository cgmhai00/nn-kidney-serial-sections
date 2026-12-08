"""Shared configuration and coded deposit inventory (series NN, single-plane collection); no image reads on import."""
import argparse
import csv
import json
import os
import re
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def settings():
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--config", default=str(Path(__file__).with_name("config.example.json")))
    a, _ = p.parse_known_args()
    fn = Path(a.config).resolve()
    d = json.loads(fn.read_text(encoding="utf-8"))
    d.setdefault("data_root", "..")
    for k in ("data_root", "output_root"):
        d[k] = (fn.parent / d[k]).resolve()
    if d["output_root"] == d["data_root"] or d["data_root"] in d["output_root"].parents:
        raise ValueError("output_root must be outside data_root")
    return d


def parser(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--config", default=str(Path(__file__).with_name("config.example.json")))
    return p


def work(*parts):
    return str(settings()["output_root"].joinpath(*parts))


def mkdirs(*paths):
    for p in paths:
        Path(p).mkdir(parents=True, exist_ok=True)


def write_json(path, obj):
    import numpy as np
    def convert(x):
        if isinstance(x, np.generic): return x.item()
        if isinstance(x, np.ndarray): return x.tolist()
        raise TypeError(type(x).__name__)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=convert), encoding="utf-8")
    os.replace(tmp, path)


@lru_cache(maxsize=1)
def metadata():
    d = settings()
    with (d["data_root"] / d["metadata"]).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for r in rows:
        k = r["acquisition_id"]
        if not re.fullmatch(r"NN_\d{4}_Z1", k) or k in seen:
            raise ValueError("Invalid or duplicate coded acquisition ID")
        seen.add(k)
        r["series"], number, r["mode"] = k.split("_")
        r["slide"] = int(number)
    return rows


def image_path(row):
    d = settings()
    name = row["deposit_filename"]
    if name != row["acquisition_id"] + ".ndpi":
        raise ValueError("Expected a coded deposit filename")
    sub = Path(d["image_folders"][row["series"] + "_" + row["mode"]])
    if sub.is_absolute() or ".." in sub.parts:
        raise ValueError("Image folder must be relative to data_root")
    return str(d["data_root"] / sub / name)


def scrub(s):
    s = re.sub(r"(//|\\\\|[A-Za-z]:[\\/])[^\'\"\n]*", "<path>", str(s))
    return re.sub(r"[^\'\"\\/]*\.ndpi", "<file>", s, flags=re.I)
