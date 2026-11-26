"""用 HTTP 下载公开演示数据，核查后写入 datasets/manifest.json。"""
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
        "title": "10x PBMC 3k 原始计数（scverse exampledata 镜像）",
        "upstream": "https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0",
        "tasks": [
            "单细胞转录组质控（计算线粒体比例 / 基因数 / 总计数后）",
            "CraftSense 线路 A：质控阈值的构建 + 拟合",
            "归一化 / 高变基因 / 聚类前置步骤",
        ],
    },
    "pbmc3k_processed": {
        "url": "https://exampledata.scverse.org/scanpy/pbmc3k.h5ad",
        "title": "10x PBMC 3k 已处理（含聚类；scverse exampledata）",
        "upstream": "https://www.10xgenomics.com/datasets/3-k-pbm-cs-from-a-healthy-donor-1-standard-1-1-0",
        "tasks": [
            "聚类级标注练习（louvain/leiden 作弱标签）",
            "CraftSense 线路 B：小规模标注决策点",
            "嵌入 / 标记基因查看",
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


def record_download(dataset_id: str, meta: dict) -> dict:
    url = meta["url"]
    raw_path = RAW / f"{dataset_id}.h5ad"
    print(f"下载 {url}")
    download_file(url, raw_path)
    adata = ad.read_h5ad(raw_path)
    errors = verify_basic(adata)
    out = {
        "id": dataset_id,
        "title": meta["title"],
        "source": {
            "download_url": url,
            "upstream_dataset": meta["upstream"],
            "via": "scverse exampledata.scverse.org（scanpy 数据镜像）",
        },
        "license_note": "公开的 10x Genomics 演示数据，经 scverse exampledata 再分发；遵守 10x 数据集条款。",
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
    """scanpy 轮子内自带的缩减版 PBMC68k — 无需联网。"""
    dataset_id = "pbmc68k_reduced"
    pkg = Path(sc.datasets.__file__).resolve().parent
    src = pkg / "10x_pbmc68k_reduced.h5ad"
    raw_path = RAW / f"{dataset_id}.h5ad"
    print(f"拷贝 {src}")
    if not src.exists():
        return {
            "id": dataset_id,
            "verification": {"ok": False, "errors": [f"缺少包内文件 {src}"]},
            "downloaded_at": utc_now(),
        }
    shutil.copy2(src, raw_path)
    adata = ad.read_h5ad(raw_path)
    errors = verify_basic(adata)
    out = {
        "id": dataset_id,
        "title": "10x PBMC 68k 缩减版（随 scanpy 包分发）",
        "source": {
            "provider": f"scanpy=={sc.__version__} 包内数据",
            "package_path": str(src),
            "upstream": "https://www.10xgenomics.com/datasets/fresh-68-k-pbm-cs-donor-a-1-standard-1-1-0",
            "scanpy_docs": "https://scanpy.readthedocs.io/en/stable/generated/scanpy.datasets.pbmc68k_reduced.html",
        },
        "license_note": "公开的 10x 衍生演示，随 scanpy 分发；遵守 10x / scanpy 惯例。",
        "tasks_supported": [
            "更大规模的 PBMC 聚类 / 标注演示",
            "相对 pbmc3k 的 CraftSense 拟合压力测试",
            "免疫混合样本探索分析",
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
            "verification": {"ok": False, "errors": [f"缺少已核查的父数据 {src}"]},
            "downloaded_at": utc_now(),
        }
    adata = ad.read_h5ad(src)
    adata.var["mt"] = adata.var_names.str.upper().str.startswith("MT-")
    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], percent_top=None, log1p=False, inplace=True)
    errors = verify_basic(adata)
    for col in ("n_genes_by_counts", "total_counts", "pct_counts_mt"):
        if col not in adata.obs:
            errors.append(f"缺少 {col}")
    out = {
        "id": dataset_id,
        "title": "带质控指标的 PBMC 3k（衍生）",
        "source": {
            "provider": "本地衍生",
            "parent": parent_id,
            "method": "scanpy.pp.calculate_qc_metrics；MT- 为线粒体基因",
        },
        "license_note": "与父级 PBMC 3k 演示相同。",
        "tasks_supported": [
            "CraftSense 线路 A 拟合：观测指标 total_counts / n_genes_by_counts / pct_counts_mt",
            "阈值案例编写（保留/丢弃）",
            "联合质控协变量作图",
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
            print("通过" if rec["verification"]["ok"] else "核查失败", dataset_id)
        except Exception as exc:  # noqa: BLE001
            rec = {
                "id": dataset_id,
                "verification": {"ok": False, "errors": [str(exc)]},
                "downloaded_at": utc_now(),
                "source": {"download_url": meta["url"]},
            }
            print("失败", dataset_id, exc)
        records.append(rec)

    print("==> pbmc68k_reduced")
    rec = copy_pbmc68k_from_scanpy_package()
    print("通过" if rec.get("verification", {}).get("ok") else "核查失败", rec.get("id"))
    records.append(rec)

    print("==> pbmc3k_qc_metrics")
    rec = derive_qc_metrics()
    print("通过" if rec.get("verification", {}).get("ok") else "核查失败", rec.get("id"))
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
            "raw": "原始下载 / 拷贝",
            "verified": "核查通过（及衍生质控表）",
            "manifest.json": "机器可读目录",
            "README.md": "人可读目录",
        },
        "datasets": records,
    }
    REPORT.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"已写入 {REPORT} 通过={len(passed)} 失败={len(failed)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
