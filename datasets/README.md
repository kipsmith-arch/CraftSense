# Datasets catalog

Local store for CraftSense Build+Fit trial data.  
**Verified** copies live under `verified/`. Machine-readable catalog: `manifest.json`.  
**Git：** `raw/`、`verified/`、`fit_cases/` 及各类矩阵/表数据均被忽略，只提交本 README、脚本与 `manifest.json`。本地用下方脚本重新生成。

## Layout

| Path | Role |
|------|------|
| `raw/` | Acquisition copies |
| `verified/` | Passed load + shape + column checks |
| `fit_cases/` | Case tables for Fit dry-runs |
| `manifest.json` | Sources, tasks, verification results |
| `ingest_local_and_verify.py` | Offline ingest (scanpy-packaged demos) |
| `download_and_verify.py` | Online pull from scverse/10x (needs working CDN) |

## Verified now

### `verified/pbmc68k_reduced.h5ad`

| Field | Value |
|-------|--------|
| Cells × genes | 700 × 765 |
| Acquisition | Copied from installed `scanpy` package file `10x_pbmc68k_reduced.h5ad` (offline). Same public demo scanpy ships. |
| Upstream | 10x Genomics Fresh 68k PBMCs donor A (reduced by scanpy authors) — https://www.10xgenomics.com/datasets/fresh-68-k-pbm-cs-donor-a-1-standard-1-1-0 |
| Docs | https://scanpy.readthedocs.io/en/stable/generated/scanpy.datasets.pbmc68k_reduced.html |
| License | Public 10x educational demo; follow 10x terms |

**Supported bioinformatics / CraftSense tasks**

- **QC (line A):** `n_counts`, `n_genes`, `percent_mito` already in `.obs` — threshold Fit / keep-discard cases  
- **Annotation (line B):** `bulk_labels` (coarse immune types) as gold; `louvain` as weak clusters  
- Marker / embedding demos: `uns['rank_genes_groups']`, `obsm['X_umap']`, `obsm['X_pca']`

**Derived Fit cases**

- `fit_cases/pbmc68k_qc_fit_cases.csv` — QC self-check rehearsal (soft suggested actions; not expert gold)  
- `fit_cases/pbmc68k_annotation_fit_cases.csv` — one cell per `bulk_labels` class with gold label  

## Pending (network)

This environment could not finish CDN downloads (scverse / 10x stalled at ~KB/s then timeout). When network works:

```powershell
python datasets/download_and_verify.py
```

Expected additional verified sets:

| ID | URL | Tasks |
|----|-----|--------|
| `pbmc3k_raw` | https://exampledata.scverse.org/scanpy/pbmc3k_raw.h5ad | Raw-count QC Fit |
| `pbmc3k_processed` | https://exampledata.scverse.org/scanpy/pbmc3k.h5ad | Small annotation demo |
| `pbmc3k` 10x tar | https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz | Official 10x matrices |

Atlas-scale sets (Tabula Sapiens, Azimuth, HLCA) are listed in `docs/resources/build-fit-trial-resources.md` but **not** downloaded here (size / license / network).

## Re-verify

```powershell
python datasets/ingest_local_and_verify.py
```
