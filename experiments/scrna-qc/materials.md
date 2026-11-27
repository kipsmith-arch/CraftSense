# scrna-qc 构建材料

本任务用 CraftSense **构建**质控决策点技能时读这些材料；数据与切分见 `datasets/`。

| 角色 | 名称 | 链接 |
|------|------|------|
| **主材料** | Single-cell Best Practices · Quality Control | https://www.sc-best-practices.org/preprocessing-visualization/quality-control/ |
| **可选对照** | Luecken & Theis 2019（旧尺子 / 示例硬阈） | https://pmc.ncbi.nlm.nih.gov/articles/PMC6582955/ |

只跟主材料构建即可开跑；对照用于和主材料比对取阈叙事，不是第二套必做流程。

## 本地数据指针

| 用途 | 路径 |
|------|------|
| 校准矩阵 | `datasets/splits/pbmc68k_reduced/calib.h5ad` |
| 检验矩阵 | `datasets/splits/pbmc68k_reduced/holdout.h5ad` |
| 校准案例 | `datasets/cases/scrna-qc/calib/cases.csv` |
| 检验案例 | `datasets/cases/scrna-qc/holdout/cases.csv` |

建议顺序：按主材料构建 → 用校准集拟合 → 在检验集上三方对照（见本目录 `skills/`、`results/`）。
