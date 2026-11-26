# 数据集目录

CraftSense 测评与试跑的**输入**存放处：矩阵、按任务划分的校准集/检验集、以及构建用材料链接。  
核查通过的矩阵在 `verified/`。机器可读目录：`manifest.json`。  
测评产出（三份技能与打分结果）在 `experiments/`，不在本目录。

**Git：** `raw/`、`verified/`、`cases/` 及各类矩阵/表数据均被忽略，只提交本 README、脚本与 `manifest.json`。本地用下方脚本重新生成。

## 目录结构

| 路径 | 作用 |
|------|------|
| `raw/` | 获取副本（下载或从软件包拷贝） |
| `verified/` | 全量核查通过的源矩阵（**测评调参/打分不要直接用全量**） |
| `splits/<数据 id>/calib.h5ad` | **校准集矩阵**：拟合只加载这个 |
| `splits/<数据 id>/holdout.h5ad` | **检验集矩阵**：三方打分只加载这个 |
| `cases/<任务>/calib/` | 校准案例 + `MATRIX.txt`（指向 calib 矩阵） |
| `cases/<任务>/holdout/` | 检验案例 + `MATRIX.txt`（指向 holdout 矩阵） |
| `manifest.json` | 来源、可支持任务、核查与切分结果 |
| `ingest_local_and_verify.py` | 离线入库、**按细胞**切分、再生成案例 |
| `download_and_verify.py` | 在线拉取 scverse / 10x（需可用 CDN） |

任务短名示例：`scrna-qc`（质控）、`scrna-annotation`（细胞标注）。

## 校准集 / 检验集（矩阵 + 案例）

1. 先把全量细胞按 `seed=42`、约 60% / 40% 切成 **无交集** 的两份矩阵（`splits/pbmc68k_reduced/`）。  
2. 各任务的案例**只从对应分片里抽**，保证案例细胞 ⊆ 分片细胞。  
3. 拟合只许：`splits/.../calib.h5ad` + `cases/<任务>/calib/`。  
4. 打分只许：`splits/.../holdout.h5ad` + `cases/<任务>/holdout/`。  
5. `verified/` 全量仅作溯源与重新切分输入，**不要**拿全量去做拟合调参。

| 用途 | 矩阵 | 案例 |
|------|------|------|
| 拟合 | `splits/pbmc68k_reduced/calib.h5ad` | `cases/<任务>/calib/cases.csv` |
| 打分 | `splits/pbmc68k_reduced/holdout.h5ad` | `cases/<任务>/holdout/cases.csv` |

两任务共用同一套细胞切分；案例表按任务分别从分片生成。

## 当前已核查矩阵

### `verified/pbmc68k_reduced.h5ad`（全量源）

| 字段 | 值 |
|------|--------|
| 细胞 × 基因 | 700 × 765 |
| 获取方式 | 离线从已安装的 `scanpy` 包内文件 `10x_pbmc68k_reduced.h5ad` 拷贝 |
| 上游 | 10x Genomics Fresh 68k PBMCs donor A（经 scanpy 作者缩减）— https://www.10xgenomics.com/datasets/fresh-68-k-pbm-cs-donor-a-1-standard-1-1-0 |
| 文档 | https://scanpy.readthedocs.io/en/stable/generated/scanpy.datasets.pbmc68k_reduced.html |
| 许可 | 公开 10x 教学演示数据；遵守 10x 使用条款 |

### `splits/pbmc68k_reduced/`（测评用）

由 ingest 脚本按细胞切分生成；具体细胞数以 `manifest.json` / `splits/.../split_manifest.json` 为准。

**可支持任务**

- **质控（`scrna-qc`）：** `.obs` 已有 `n_counts`、`n_genes`、`percent_mito`  
- **细胞标注（`scrna-annotation`）：** `bulk_labels` 作金标准；`louvain` 作弱聚类标签  
- 标记基因 / 嵌入：`uns['rank_genes_groups']`、`obsm['X_umap']`、`obsm['X_pca']`

## 构建材料（试跑包）

面向构建决策点技能；与 `experiments/` 中三方对照配合使用。

### 线 A — 质控（任务 `scrna-qc`）

| 名称 | 用途 | 链接 |
|------|------|------|
| Single-cell Best Practices · Quality Control | Build 首选 | https://www.sc-best-practices.org/preprocessing-visualization/quality-control/ |
| Single-cell Best Practices（全书） | Build 背景 | https://www.sc-best-practices.org/ |
| Luecken & Theis 2019 | Build 对照旧尺子 | https://pmc.ncbi.nlm.nih.gov/articles/PMC6582955/ |
| 10x QC filter considerations | Build / 叙事 | https://www.10xgenomics.com/analysis-guides/common-considerations-for-quality-control-filters-for-single-cell-rna-seq-data |
| Seurat Guided Clustering Tutorial | Build（易出硬数字） | 搜索官方 “Seurat Guided Clustering Tutorial” |
| ddqc (Fleming et al.) | 自适应阈叙事 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9793662/ |

本地矩阵：`verified/pbmc68k_reduced.h5ad`。案例：上表 `scrna-qc` calib/holdout。

### 线 B — 细胞标注（任务 `scrna-annotation`）

| 名称 | 用途 | 链接 |
|------|------|------|
| Azimuth 文档 / 参考映射 | Build 首选之一 | Azimuth / Satija lab 官方文档 |
| Best Practices 标注相关章 | Build | https://www.sc-best-practices.org/ |
| CASSIA 等自动标注文 | Build 辅 | 检索 CASSIA cell annotation |
| OnClass / 层级 ontology | 粒度决策 | 检索 OnClass cell ontology annotation |
| Tabula Sapiens / HLCA / CELLxGENE | Fit 金标取材（大体量，需抽子集） | CELLxGENE 等发布页 |

本地可先用 PBMC68k 的 `bulk_labels` 做小规模对照；图谱级数据此处**未**下载。

### 推荐顺序

1. 包 A（`scrna-qc`）：Best Practices QC 构建 → calib 拟合 → holdout 上三方打分（见 `experiments/scrna-qc/`）。  
2. 包 B（`scrna-annotation`）：同理。  
3. 可选串联：先 QC 再标注，看过紧过滤是否吃掉稀有类型。

## 待下载（网络）

```powershell
python datasets/download_and_verify.py
```

| 编号 | 地址 | 任务 |
|------|------|------|
| `pbmc3k_raw` | https://exampledata.scverse.org/scanpy/pbmc3k_raw.h5ad | 原始计数质控 |
| `pbmc3k_processed` | https://exampledata.scverse.org/scanpy/pbmc3k.h5ad | 小规模标注演示 |
| `pbmc3k` 10x 压缩包 | https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz | 官方 10x 矩阵 |

## 重新核查并划分案例

```powershell
python datasets/ingest_local_and_verify.py
```

## 合规

遵守各数据集 license；案例与日志中勿写入未授权的人类可识别信息；大文件不入库。
