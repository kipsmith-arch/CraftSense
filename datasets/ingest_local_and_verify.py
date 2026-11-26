"""将本地可用的公开演示数据入库到 datasets/，按细胞切分 calib/holdout，再生成案例。"""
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
SPLITS = ROOT / "splits"
CASES = ROOT / "cases"
REPORT = ROOT / "manifest.json"
SPLIT_SEED = 42
CALIB_FRAC = 0.6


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
        errors.append(f"细胞数过少: {adata.n_obs}")
    if adata.n_vars < min_genes:
        errors.append(f"基因数过少: {adata.n_vars}")
    try:
        if hasattr(adata.X, "data"):
            sample = np.asarray(adata.X.data[:2000], dtype=float)
        else:
            sample = np.asarray(adata.X[:20, :20], dtype=float).ravel()
        if sample.size and not np.isfinite(sample).all():
            errors.append("矩阵抽样中存在非有限值")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"矩阵抽样失败: {exc}")
    return errors


def ingest_pbmc68k_reduced() -> tuple[dict, ad.AnnData]:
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
            errors.append(f"缺少预期 obs 列: {col}")
    out = {
        "id": dataset_id,
        "title": "10x PBMC 68k 缩减版（scanpy 包内演示数据，全量）",
        "acquisition": "离线从已安装的 scanpy 包拷贝；上游为 10x Genomics PBMC 68k 演示，经 scanpy 作者缩减",
        "source": {
            "provider": f"scanpy=={sc.__version__} 包内文件 10x_pbmc68k_reduced.h5ad",
            "upstream_10x": "https://www.10xgenomics.com/datasets/fresh-68-k-pbm-cs-donor-a-1-standard-1-1-0",
            "scanpy_docs": "https://scanpy.readthedocs.io/en/stable/generated/scanpy.datasets.pbmc68k_reduced.html",
            "network_download": "本文件随 scanpy 分发，无需联网下载",
        },
        "license_note": "公开的 10x 衍生教学演示，随 scanpy 再分发；遵守 10x Genomics 数据集条款。",
        "tasks_supported": [
            "全量源矩阵；测评请用 splits/ 下 calib 与 holdout 分片",
            "CraftSense 线路 A（质控）：n_counts / n_genes / percent_mito",
            "CraftSense 线路 B（标注）：bulk_labels + louvain",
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


def split_adata_cells(adata: ad.AnnData, *, seed: int = SPLIT_SEED, calib_frac: float = CALIB_FRAC) -> tuple[ad.AnnData, ad.AnnData, list[str], list[str]]:
    """按细胞随机划分校准集 / 检验集（无交集）。"""
    ids = adata.obs_names.to_numpy().astype(str)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(ids))
    n_cal = max(1, int(round(len(ids) * calib_frac)))
    if n_cal >= len(ids):
        n_cal = len(ids) - 1
    cal_ids = ids[order[:n_cal]].tolist()
    hold_ids = ids[order[n_cal:]].tolist()
    calib = adata[cal_ids].copy()
    holdout = adata[hold_ids].copy()
    return calib, holdout, cal_ids, hold_ids


def write_matrix_splits(adata: ad.AnnData, dataset_id: str = "pbmc68k_reduced") -> dict:
    """写出共享矩阵分片：splits/<id>/{calib,holdout}.h5ad。"""
    SPLITS.mkdir(parents=True, exist_ok=True)
    out_dir = SPLITS / dataset_id
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    calib, holdout, cal_ids, hold_ids = split_adata_cells(adata)
    assert set(cal_ids).isdisjoint(hold_ids)

    calib_path = out_dir / "calib.h5ad"
    holdout_path = out_dir / "holdout.h5ad"
    calib.write_h5ad(calib_path, compression="gzip")
    holdout.write_h5ad(holdout_path, compression="gzip")

    meta = {
        "id": f"{dataset_id}-cell-split",
        "title": f"{dataset_id} 按细胞划分的校准集 / 检验集矩阵",
        "parent": dataset_id,
        "split": {"seed": SPLIT_SEED, "calib_frac": CALIB_FRAC, "unit": "cell"},
        "calib_path": str(calib_path.relative_to(ROOT)).replace("\\", "/"),
        "holdout_path": str(holdout_path.relative_to(ROOT)).replace("\\", "/"),
        "n_calib_cells": int(calib.n_obs),
        "n_holdout_cells": int(holdout.n_obs),
        "overlap_cells": 0,
        "tasks_supported": [
            "拟合只加载 calib.h5ad",
            "三方打分只加载 holdout.h5ad",
            "案例表仅从对应分片抽样，见 cases/",
        ],
        "verification": {
            "ok": True,
            "errors": [],
            "calib_summary": summarize(calib),
            "holdout_summary": summarize(holdout),
        },
    }
    (out_dir / "split_manifest.json").write_text(
        json.dumps(
            {
                "seed": SPLIT_SEED,
                "calib_frac": CALIB_FRAC,
                "n_calib": len(cal_ids),
                "n_holdout": len(hold_ids),
                "calib_cell_ids_head": cal_ids[:5],
                "holdout_cell_ids_head": hold_ids[:5],
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    return meta, calib, holdout


def _qc_cases_from_partition(part: ad.AnnData) -> pd.DataFrame:
    qc = part.obs[["n_counts", "n_genes", "percent_mito", "bulk_labels"]].copy()
    qc["cell_id"] = qc.index.astype(str)
    n = len(qc)
    k = min(5, max(1, n // 3))
    high_mito = qc.nlargest(k, "percent_mito")
    low_counts = qc.nsmallest(k, "n_counts")
    mid_start = max(0, n // 2 - k // 2)
    mid = qc.iloc[mid_start : mid_start + k]
    frames = []
    for tag, frame in ("high_mito", high_mito), ("low_counts", low_counts), ("mid", mid):
        f = frame.copy()
        f["case_tag"] = tag
        frames.append(f)
    cases = pd.concat(frames).drop_duplicates(subset=["cell_id"])

    def qc_decision(row: pd.Series) -> str:
        if row["percent_mito"] > 0.05 and row["n_counts"] < qc["n_counts"].median():
            return "discard_suspect"
        if row["n_counts"] < qc["n_counts"].quantile(0.05):
            return "discard_suspect"
        return "keep"

    cases["suggested_action"] = cases.apply(qc_decision, axis=1)
    cases["note"] = "分片内合成软标签；非专家金标准。阈值统计仅用本分片。"
    return cases


def _ann_cases_from_partition(part: ad.AnnData) -> pd.DataFrame:
    rows = []
    for label, group in part.obs.groupby("bulk_labels", observed=False):
        row = group.iloc[0]
        rows.append(
            {
                "cell_id": str(group.index[0]),
                "bulk_labels": str(label),
                "louvain": str(row["louvain"]),
                "n_counts": float(row["n_counts"]),
                "percent_mito": float(row["percent_mito"]),
                "gold_label": str(label),
                "note": "金标准 = 本分片内 bulk_labels；仅含该分片出现的类型。",
            }
        )
    return pd.DataFrame(rows)


def write_task_cases(
    task: str,
    calib: ad.AnnData,
    holdout: ad.AnnData,
    *,
    matrix_calib: str,
    matrix_holdout: str,
    build_cases,
) -> dict:
    """案例只从对应矩阵分片抽样；目录内写明矩阵路径。"""
    calib_dir = CASES / task / "calib"
    holdout_dir = CASES / task / "holdout"
    calib_dir.mkdir(parents=True, exist_ok=True)
    holdout_dir.mkdir(parents=True, exist_ok=True)

    cal_cases = build_cases(calib)
    hold_cases = build_cases(holdout)
    cal_path = calib_dir / "cases.csv"
    hold_path = holdout_dir / "cases.csv"
    cal_cases.to_csv(cal_path, index=False)
    hold_cases.to_csv(hold_path, index=False)

    # 硬约束：案例细胞必须落在对应分片
    cal_ids = set(calib.obs_names.astype(str))
    hold_ids = set(holdout.obs_names.astype(str))
    assert set(cal_cases["cell_id"].astype(str)).issubset(cal_ids)
    assert set(hold_cases["cell_id"].astype(str)).issubset(hold_ids)
    assert set(cal_cases["cell_id"].astype(str)).isdisjoint(set(hold_cases["cell_id"].astype(str)))

    (calib_dir / "MATRIX.txt").write_text(matrix_calib + "\n", encoding="utf-8")
    (holdout_dir / "MATRIX.txt").write_text(matrix_holdout + "\n", encoding="utf-8")

    return {
        "id": f"{task}-cases",
        "title": f"{task} 案例（仅从对应矩阵分片抽样）",
        "task": task,
        "split": {"seed": SPLIT_SEED, "calib_frac": CALIB_FRAC, "matrix": "splits/pbmc68k_reduced"},
        "matrix_calib": matrix_calib,
        "matrix_holdout": matrix_holdout,
        "calib_path": str(cal_path.relative_to(ROOT)).replace("\\", "/"),
        "holdout_path": str(hold_path.relative_to(ROOT)).replace("\\", "/"),
        "n_calib_cases": int(len(cal_cases)),
        "n_holdout_cases": int(len(hold_cases)),
        "n_calib_cells_in_matrix": int(calib.n_obs),
        "n_holdout_cells_in_matrix": int(holdout.n_obs),
        "tasks_supported": ["拟合：calib 矩阵 + calib 案例；打分：holdout 矩阵 + holdout 案例"],
        "verification": {"ok": True, "errors": []},
    }


def pending_network_downloads() -> list[dict]:
    return [
        {
            "id": "pbmc3k_raw",
            "title": "10x PBMC 3k 原始数据（待联网下载）",
            "status": "pending_download",
            "source": {
                "preferred_url": "https://exampledata.scverse.org/scanpy/pbmc3k_raw.h5ad",
                "upstream_10x_tar": "https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz",
                "upstream_page": "https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0",
            },
            "tasks_supported": ["下载后须同样做细胞级 calib/holdout 切分"],
            "verification": {
                "ok": False,
                "errors": ["本机 CDN 下载曾超时。网络可用时重跑 download_and_verify.py，再接入切分。"],
            },
        },
        {
            "id": "pbmc3k_processed",
            "title": "10x PBMC 3k 已处理数据（待联网下载）",
            "status": "pending_download",
            "source": {"preferred_url": "https://exampledata.scverse.org/scanpy/pbmc3k.h5ad"},
            "tasks_supported": ["下载后须同样做细胞级 calib/holdout 切分"],
            "verification": {"ok": False, "errors": ["与 pbmc3k_raw 相同的网络限制。"]},
        },
    ]


def main() -> None:
    rec, adata = ingest_pbmc68k_reduced()
    records: list[dict] = [rec]
    if rec["verification"]["ok"]:
        split_rec, calib, holdout = write_matrix_splits(adata)
        records.append(split_rec)
        m_cal = split_rec["calib_path"]
        m_hold = split_rec["holdout_path"]
        records.append(
            write_task_cases(
                "scrna-qc",
                calib,
                holdout,
                matrix_calib=m_cal,
                matrix_holdout=m_hold,
                build_cases=_qc_cases_from_partition,
            )
        )
        records.append(
            write_task_cases(
                "scrna-annotation",
                calib,
                holdout,
                matrix_calib=m_cal,
                matrix_holdout=m_hold,
                build_cases=_ann_cases_from_partition,
            )
        )

    records.extend(pending_network_downloads())
    passed = [d for d in records if d.get("verification", {}).get("ok")]
    failed = [d for d in records if not d.get("verification", {}).get("ok")]
    manifest = {
        "generated_at": utc_now(),
        "scanpy_version": sc.__version__,
        "anndata_version": ad.__version__,
        "n_passed": len(passed),
        "n_failed_or_pending": len(failed),
        "note": (
            "pbmc68k_reduced 已入库；细胞级 calib/holdout 见 splits/pbmc68k_reduced/；"
            "案例仅从对应分片抽样。拟合勿加载全量 verified 矩阵做调参。"
        ),
        "split": {"seed": SPLIT_SEED, "calib_frac": CALIB_FRAC, "unit": "cell"},
        "datasets": records,
    }
    REPORT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": len(passed),
                "failed_or_pending": len(failed),
                "report": str(REPORT),
                "n_calib": int(calib.n_obs) if rec["verification"]["ok"] else None,
                "n_holdout": int(holdout.n_obs) if rec["verification"]["ok"] else None,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
