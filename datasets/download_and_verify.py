"""Download public demo datasets with HTTP, verify, write datasets/manifest.json."""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import anndata as ad
import numpy as np
import requests
import scanpy as sc

ROOT = Path(__file__).resolve().parent
VERIFIED = ROOT / "verified"
RAW = ROOT / "raw"
REPORT = ROOT / "manifest.json"

URLS = {
    "pbmc3k_raw": {
        "url": "https://exampledata.scverse.org/scanpy/pbmc3k_raw.h5ad",
        "title": "10x PBMC 3k raw counts (scverse exampledata mirror)",
        "upstream": "https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0",
        "tasks": [
            "scRNA-seq QC (after computing mito%/n_genes/total counts)",
            "CraftSense line A: Build+Fit on QC thresholds",
            "normalization / HVG / clustering prelude",
        ],
    },
    "pbmc3k_processed": {
        "url": "https://exampledata.scverse.org/scanpy/pbmc3k.h5ad",
        "title": "10x PBMC 3k processed (clusters; scverse exampledata)",
        "upstream": "https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0",
        "tasks": [
            "cluster-level annotation exercises (louvain/leiden as weak labels)",
            "CraftSense line B: annotation decision points at small scale",
            "embedding / marker inspection",
        ],
    },
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_dirs() -> None:
    VERIFIED.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)


def download_file(url: str, dest: Path, timeout: int = 120) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=timeout) as r:
        r.raise_for_status()
        with dest.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                if chunk:
                    f.write(chunk)


def summarize(adata: ad.AnnData) -> dict:
    X = adata.X
    nnz = int(X.nnz) if hasattr(X, "nnz") else int(np.count_nonzero(X))
    return {
        "n_obs": int(adata.n_obs),
        "n_vars": int(adata.n_vars),
        "nnz": nnz,
        "obs_columns": list(map(str, adata.obs.columns)),
        "obsm_keys": list(map(str, adata.obsm.keys())),
    }


def verify_basic(adata: ad.AnnData, *, min_cells: int = 100, min_genes: int = 50) -> list[str]:
    errors: list[str] = []
    if adata.n_obs < min_cells:
        errors.append(f"too few cells: {adata.n_obs}")
    if adata.n_vars < min_genes:
        errors.append(f"too few genes: {adata.n_vars}")
    try:
        if hasattr(adata.X, "data"):
            sample = np.asarray(adata.X.data[:2000], dtype=float)
        else:
            sample = np.asarray(adata.X[:20, :20], dtype=float).ravel()
        if sample.size and not np.isfinite(sample).all():
            errors.append("non-finite values in matrix sample")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"matrix sample failed: {exc}")
    return errors


def record_download(dataset_id: str, meta: dict) -> dict:
    url = meta["url"]
    raw_path = RAW / f"{dataset_id}.h5ad"
    print(f"download {url}")
    download_file(url, raw_path)
    adata = ad.read_h5ad(raw_path)
    errors = verify_basic(adata)
    out = {
        "id": dataset_id,
        "title": meta["title"],
        "source": {
            "download_url": url,
            "upstream_dataset": meta["upstream"],
            "via": "scverse exampledata.scverse.org (scanpy dataset mirror)",
        },
        "license_note": "Public 10x Genomics demo data redistributed via scverse exampledata; follow 10x dataset terms.",
        "tasks_supported": meta["tasks"],
        "downloaded_at": utc_now(),
        "bytes": raw_path.stat().st_size,
        "raw_path": str(raw_path.relative_to(ROOT)).replace("\\", "/"),
        "verification": {"ok": not errors, "errors": errors, "summary": summarize(adata)},
    }
    if out["verification"]["ok"]:
        verified = VERIFIED / f"{dataset_id}.h5ad"
        shutil.copy2(raw_path, verified)
        out["verified_path"] = str(verified.relative_to(ROOT)).replace("\\", "/")
    return out


def copy_pbmc68k_from_scanpy_package() -> dict:
    """Bundled reduced PBMC68k inside scanpy wheel — no network."""
    dataset_id = "pbmc68k_reduced"
    pkg = Path(sc.datasets.__file__).resolve().parent
    src = pkg / "10x_pbmc68k_reduced.h5ad"
    raw_path = RAW / f"{dataset_id}.h5ad"
    print(f"copy {src}")
    if not src.exists():
        return {
            "id": dataset_id,
            "verification": {"ok": False, "errors": [f"missing packaged file {src}"]},
            "downloaded_at": utc_now(),
        }
    shutil.copy2(src, raw_path)
    adata = ad.read_h5ad(raw_path)
    errors = verify_basic(adata)
    out = {
        "id": dataset_id,
        "title": "10x PBMC 68k reduced (bundled with scanpy package)",
        "source": {
            "provider": f"scanpy=={sc.__version__} package data",
            "package_path": str(src),
            "upstream": "https://www.10xgenomics.com/datasets/fresh-68-k-pbm-cs-donor-a-1-standard-1-1-0",
            "scanpy_docs": "https://scanpy.readthedocs.io/en/stable/generated/scanpy.datasets.pbmc68k_reduced.html",
        },
        "license_note": "Public 10x-derived demo shipped with scanpy; follow 10x / scanpy norms.",
        "tasks_supported": [
            "larger PBMC clustering / annotation demos",
            "CraftSense Fit stress-test vs pbmc3k",
            "immune-mix exploratory analysis",
        ],
        "downloaded_at": utc_now(),
        "bytes": raw_path.stat().st_size,
        "raw_path": str(raw_path.relative_to(ROOT)).replace("\\", "/"),
        "verification": {"ok": not errors, "errors": errors, "summary": summarize(adata)},
    }
    if out["verification"]["ok"]:
        verified = VERIFIED / f"{dataset_id}.h5ad"
        shutil.copy2(raw_path, verified)
        out["verified_path"] = str(verified.relative_to(ROOT)).replace("\\", "/")
    return out


def derive_qc_metrics(parent_id: str = "pbmc3k_raw") -> dict:
    dataset_id = "pbmc3k_qc_metrics"
    src = VERIFIED / f"{parent_id}.h5ad"
    if not src.exists():
        return {
            "id": dataset_id,
            "verification": {"ok": False, "errors": [f"missing verified parent {src}"]},
            "downloaded_at": utc_now(),
        }
    adata = ad.read_h5ad(src)
    adata.var["mt"] = adata.var_names.str.upper().str.startswith("MT-")
    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], percent_top=None, log1p=False, inplace=True)
    errors = verify_basic(adata)
    for col in ("n_genes_by_counts", "total_counts", "pct_counts_mt"):
        if col not in adata.obs:
            errors.append(f"missing {col}")
    out = {
        "id": dataset_id,
        "title": "PBMC 3k with QC metrics (derived)",
        "source": {
            "provider": "derived locally",
            "parent": parent_id,
            "method": "scanpy.pp.calculate_qc_metrics; MT- mitochondrial genes",
        },
        "license_note": "Same as parent PBMC 3k demo.",
        "tasks_supported": [
            "CraftSense line A Fit: observables total_counts / n_genes_by_counts / pct_counts_mt",
            "threshold case writing (keep/discard)",
            "joint QC covariate plots",
        ],
        "downloaded_at": utc_now(),
        "verification": {"ok": not errors, "errors": errors, "summary": summarize(adata)},
    }
    if out["verification"]["ok"]:
        path = VERIFIED / f"{dataset_id}.h5ad"
        adata.write_h5ad(path, compression="gzip")
        out["verified_path"] = str(path.relative_to(ROOT)).replace("\\", "/")
        out["verification"]["qc_ranges"] = {
            "pct_counts_mt_min": float(adata.obs["pct_counts_mt"].min()),
            "pct_counts_mt_median": float(adata.obs["pct_counts_mt"].median()),
            "pct_counts_mt_max": float(adata.obs["pct_counts_mt"].max()),
            "total_counts_median": float(adata.obs["total_counts"].median()),
            "n_genes_median": float(adata.obs["n_genes_by_counts"].median()),
        }
        # also keep under raw/ as derived artifact
        shutil.copy2(path, RAW / f"{dataset_id}.h5ad")
        out["raw_path"] = f"raw/{dataset_id}.h5ad"
    return out


def main() -> int:
    ensure_dirs()
    records: list[dict] = []
    for dataset_id, meta in URLS.items():
        print(f"==> {dataset_id}")
        try:
            rec = record_download(dataset_id, meta)
            print("OK" if rec["verification"]["ok"] else "VERIFY_FAIL", dataset_id)
        except Exception as exc:  # noqa: BLE001
            rec = {
                "id": dataset_id,
                "verification": {"ok": False, "errors": [str(exc)]},
                "downloaded_at": utc_now(),
                "source": {"download_url": meta["url"]},
            }
            print("FAIL", dataset_id, exc)
        records.append(rec)

    print("==> pbmc68k_reduced")
    rec = copy_pbmc68k_from_scanpy_package()
    print("OK" if rec.get("verification", {}).get("ok") else "VERIFY_FAIL", rec.get("id"))
    records.append(rec)

    print("==> pbmc3k_qc_metrics")
    rec = derive_qc_metrics()
    print("OK" if rec.get("verification", {}).get("ok") else "VERIFY_FAIL", rec.get("id"))
    records.append(rec)

    passed = [r for r in records if r.get("verification", {}).get("ok")]
    failed = [r for r in records if not r.get("verification", {}).get("ok")]
    manifest = {
        "generated_at": utc_now(),
        "scanpy_version": sc.__version__,
        "anndata_version": ad.__version__,
        "n_passed": len(passed),
        "n_failed": len(failed),
        "layout": {
            "raw": "original downloads / copies",
            "verified": "passed verification (and derived QC table)",
            "manifest.json": "machine-readable catalog",
            "README.md": "human-readable catalog",
        },
        "datasets": records,
    }
    REPORT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {REPORT} passed={len(passed)} failed={len(failed)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
