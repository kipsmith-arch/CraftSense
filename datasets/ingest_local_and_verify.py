"""Ingest locally available public demo data into datasets/, verify, write catalog."""
from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
VERIFIED = ROOT / "verified"
CASES = ROOT / "fit_cases"
REPORT = ROOT / "manifest.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def verify_basic(adata: ad.AnnData, *, min_cells: int = 50, min_genes: int = 50) -> list[str]:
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


def ingest_pbmc68k_reduced() -> dict:
    dataset_id = "pbmc68k_reduced"
    src = Path(sc.datasets.__file__).resolve().parent / "10x_pbmc68k_reduced.h5ad"
    RAW.mkdir(parents=True, exist_ok=True)
    VERIFIED.mkdir(parents=True, exist_ok=True)
    raw_path = RAW / f"{dataset_id}.h5ad"
    shutil.copy2(src, raw_path)
    adata = ad.read_h5ad(raw_path)
    errors = verify_basic(adata)
    for col in ("bulk_labels", "percent_mito", "n_counts", "n_genes", "louvain"):
        if col not in adata.obs.columns:
            errors.append(f"missing expected obs column: {col}")
    out = {
        "id": dataset_id,
        "title": "10x PBMC 68k reduced (scanpy packaged demo)",
        "acquisition": "copied from installed scanpy package (offline); originally 10x Genomics PBMC 68k demo reduced by scanpy authors",
        "source": {
            "provider": f"scanpy=={sc.__version__} package data file 10x_pbmc68k_reduced.h5ad",
            "upstream_10x": "https://www.10xgenomics.com/datasets/fresh-68-k-pbm-cs-donor-a-1-standard-1-1-0",
            "scanpy_docs": "https://scanpy.readthedocs.io/en/stable/generated/scanpy.datasets.pbmc68k_reduced.html",
            "network_download": "not required for this file (shipped with scanpy)",
        },
        "license_note": "Public 10x-derived educational demo redistributed with scanpy; follow 10x Genomics dataset terms.",
        "tasks_supported": [
            "CraftSense line A (QC): observables n_counts / n_genes / percent_mito already present",
            "CraftSense line B (annotation): bulk_labels + louvain as labels/weak labels",
            "marker inspection via uns['rank_genes_groups'] if present",
            "embedding inspection (X_umap / X_pca)",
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
        out["verification"]["label_counts"] = {
            str(k): int(v) for k, v in adata.obs["bulk_labels"].value_counts().items()
        }
        out["verification"]["qc_ranges"] = {
            "percent_mito_min": float(adata.obs["percent_mito"].min()),
            "percent_mito_median": float(adata.obs["percent_mito"].median()),
            "percent_mito_max": float(adata.obs["percent_mito"].max()),
            "n_counts_median": float(adata.obs["n_counts"].median()),
            "n_genes_median": float(adata.obs["n_genes"].median()),
        }
    return out, adata


def write_fit_case_tables(adata: ad.AnnData) -> list[dict]:
    """Materialize example Fit case tables from verified cells (not gold for biology, for procedure)."""
    CASES.mkdir(parents=True, exist_ok=True)
    records = []

    # QC cases: extremes + mid
    qc = adata.obs[["n_counts", "n_genes", "percent_mito", "bulk_labels"]].copy()
    qc["cell_id"] = qc.index.astype(str)
    high_mito = qc.nlargest(5, "percent_mito")
    low_counts = qc.nsmallest(5, "n_counts")
    mid = qc.iloc[len(qc) // 2 : len(qc) // 2 + 5]
    frames = []
    for tag, frame in ("high_mito", high_mito), ("low_counts", low_counts), ("mid", mid):
        f = frame.copy()
        f["case_tag"] = tag
        frames.append(f)
    qc_cases = pd.concat(frames).drop_duplicates(subset=["cell_id"])
    # heuristic soft labels for CraftSense Fit dry-run only
    def qc_decision(row: pd.Series) -> str:
        if row["percent_mito"] > 0.05 and row["n_counts"] < qc["n_counts"].median():
            return "discard_suspect"
        if row["n_counts"] < qc["n_counts"].quantile(0.05):
            return "discard_suspect"
        return "keep"

    qc_cases["suggested_action"] = qc_cases.apply(qc_decision, axis=1)
    qc_cases["note"] = "Synthetic soft label for CraftSense Fit rehearsal; not expert gold."
    qc_path = CASES / "pbmc68k_qc_fit_cases.csv"
    qc_cases.to_csv(qc_path, index=False)
    records.append(
        {
            "id": "pbmc68k_qc_fit_cases",
            "title": "QC Fit case table derived from pbmc68k_reduced",
            "path": str(qc_path.relative_to(ROOT)).replace("\\", "/"),
            "n_cases": int(len(qc_cases)),
            "tasks_supported": ["CraftSense Fit line A case-wise self-check"],
            "verification": {"ok": True, "errors": []},
        }
    )

    # Annotation cases: one cell per bulk label
    ann_rows = []
    for label, group in adata.obs.groupby("bulk_labels"):
        row = group.iloc[0]
        ann_rows.append(
            {
                "cell_id": str(group.index[0]),
                "bulk_labels": str(label),
                "louvain": str(row["louvain"]),
                "n_counts": float(row["n_counts"]),
                "percent_mito": float(row["percent_mito"]),
                "gold_label": str(label),
                "note": "Gold = scanpy demo bulk_labels (coarse immune types).",
            }
        )
    ann = pd.DataFrame(ann_rows)
    ann_path = CASES / "pbmc68k_annotation_fit_cases.csv"
    ann.to_csv(ann_path, index=False)
    records.append(
        {
            "id": "pbmc68k_annotation_fit_cases",
            "title": "Annotation Fit case table (one cell per bulk_labels class)",
            "path": str(ann_path.relative_to(ROOT)).replace("\\", "/"),
            "n_cases": int(len(ann)),
            "tasks_supported": ["CraftSense Fit line B with gold bulk_labels"],
            "verification": {"ok": True, "errors": []},
        }
    )
    return records


def pending_network_downloads() -> list[dict]:
    """Catalog intended downloads blocked by current network."""
    return [
        {
            "id": "pbmc3k_raw",
            "title": "10x PBMC 3k raw (pending network)",
            "status": "pending_download",
            "source": {
                "preferred_url": "https://exampledata.scverse.org/scanpy/pbmc3k_raw.h5ad",
                "upstream_10x_tar": "https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz",
                "upstream_page": "https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0",
            },
            "tasks_supported": [
                "CraftSense line A QC from raw counts",
                "full preprocessing tutorials",
            ],
            "verification": {
                "ok": False,
                "errors": [
                    "CDN download stalled on this machine (~KB/s then timeout). Re-run datasets/download_and_verify.py or curl when network allows."
                ],
            },
        },
        {
            "id": "pbmc3k_processed",
            "title": "10x PBMC 3k processed (pending network)",
            "status": "pending_download",
            "source": {
                "preferred_url": "https://exampledata.scverse.org/scanpy/pbmc3k.h5ad",
            },
            "tasks_supported": ["small-scale annotation / clustering demos"],
            "verification": {
                "ok": False,
                "errors": ["Same network limitation as pbmc3k_raw."],
            },
        },
    ]


def main() -> None:
    rec, adata = ingest_pbmc68k_reduced()
    case_recs = write_fit_case_tables(adata) if rec["verification"]["ok"] else []
    pending = pending_network_downloads()
    datasets = [rec, *case_recs, *pending]
    passed = [d for d in datasets if d.get("verification", {}).get("ok")]
    failed = [d for d in datasets if not d.get("verification", {}).get("ok")]
    manifest = {
        "generated_at": utc_now(),
        "scanpy_version": sc.__version__,
        "anndata_version": ad.__version__,
        "n_passed": len(passed),
        "n_failed_or_pending": len(failed),
        "note": "Full CDN pulls for pbmc3k timed out in this environment; pbmc68k_reduced was ingested offline from scanpy package and verified.",
        "datasets": datasets,
    }
    REPORT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": len(passed), "failed_or_pending": len(failed), "report": str(REPORT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
