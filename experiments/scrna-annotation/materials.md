# scrna-annotation 构建材料

本任务用 CraftSense **构建**细胞标注决策点技能时读这些材料；数据与切分见 `datasets/`。

| 角色 | 名称 | 链接 |
|------|------|------|
| **主材料** | Azimuth 文档 / 参考映射说明 | Azimuth / Satija lab 官方文档（按组织选参考） |
| **可选对照** | Single-cell Best Practices（标注相关章节） | https://www.sc-best-practices.org/ |

只跟主材料构建即可开跑；对照用于和主材料比对标注决策叙事，不是第二套必做流程。  
图谱级金标集本仓库未下载；本地可先用 PBMC68k 的 `bulk_labels` 做小规模对照。

## 本地数据指针

| 用途 | 路径 |
|------|------|
| 校准矩阵 | `datasets/splits/pbmc68k_reduced/calib.h5ad` |
| 检验矩阵 | `datasets/splits/pbmc68k_reduced/holdout.h5ad` |
| 校准案例 | `datasets/cases/scrna-annotation/calib/cases.csv` |
| 检验案例 | `datasets/cases/scrna-annotation/holdout/cases.csv` |

建议顺序：按主材料构建 → 用校准集拟合 → 在检验集上三方对照（见本目录 `skills/`、`results/`）。
