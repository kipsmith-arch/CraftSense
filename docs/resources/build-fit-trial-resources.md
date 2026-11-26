# CraftSense 试跑资源清单（QC + 细胞标注）

面向：**Build（材料 → 决策点技能）** 与 **Fit（数据 → 校准观测指标/阈值）**。  
两条线可分开试，也可串成「先 QC 再标注」。

最后整理：2026-11-25

---

## 0. 怎么用这份清单

| 步骤 | 做什么 | 从哪选 |
|------|--------|--------|
| 1 | 定主材料做 **Build** | §1 或 §2 的「材料」列 |
| 2 | 定案例/金标做 **Fit** | 同节「数据 / benchmark」列；本地已核验见 `datasets/` |
| 3 | 按 §3 试跑包开跑 | 先跑包 A，再跑包 B |

每条资源标了用途：**Build** / **Fit** / **两者**。

### 本地已入库（`datasets/`）

| 资源 | 状态 | 任务 |
|------|------|------|
| `datasets/verified/pbmc68k_reduced.h5ad` | **已核查** | QC（`n_counts`/`n_genes`/`percent_mito`）+ 标注（`bulk_labels`） |
| `datasets/fit_cases/pbmc68k_qc_fit_cases.csv` | 已生成 | Fit 线 A 案例表 |
| `datasets/fit_cases/pbmc68k_annotation_fit_cases.csv` | 已生成 | Fit 线 B 案例表 |
| `pbmc3k_raw` / `pbmc3k_processed` | **待下载**（本机 CDN 超时） | 见 `datasets/README.md` |

详情：`datasets/README.md`、`datasets/manifest.json`。

---

## 1. 线 A — 单细胞 QC / 过滤 / 双细胞（阈值友好）

决策点典型形态：看 UMI/基因数/mito 比例/双细胞分数 → 判保留/丢弃（或回炉放宽）。

### 1.1 材料（Build）

| 名称 | 类型 | 用途 | 说明 | 链接 |
|------|------|------|------|------|
| Single-cell Best Practices · Quality Control | 在线教程（持续更新） | **Build（首选）** | 联合 QC 协变量、宜宽松；双细胞推荐 scDblFinder 等 | https://www.sc-best-practices.org/preprocessing-visualization/quality-control/ |
| Single-cell Best Practices（全书入口） | 在线书 | Build 背景 | 预处理全流程；QC 章不够时可扩到相邻章 | https://www.sc-best-practices.org/ |
| Luecken & Theis 2019, *MSB* | 论文 + 案例仓 | **Build（对照旧尺子）** | counts / n_genes / mito 联合阈、宁松勿紧；作者已标 2019 过时 | 论文：https://link.springer.com/article/10.15252/msb.20188746 · PMC：https://pmc.ncbi.nlm.nih.gov/articles/PMC6582955/ · 仓：https://github.com/theislab/single-cell-tutorial/ |
| 10x Genomics · QC filter considerations | 厂商指南 | Build / Fit 叙事 | 强调阈随样本变、MAD/分位数、双细胞取阈主观 | https://www.10xgenomics.com/analysis-guides/common-considerations-for-quality-control-filters-for-single-cell-rna-seq-data |
| Seurat Guided Clustering Tutorial | 官方 vignette | Build（易出硬数字） | 文中常给 nFeature、mito% 等示例阈，易建图也易被真实数据打脸 | 搜索官方 “Seurat Guided Clustering Tutorial” |
| ddqc 论文 (Fleming et al.) | 论文 | Build（自适应阈叙事） | 反对一刀切固定阈；适合「倒推数据驱动先验」 | https://pmc.ncbi.nlm.nih.gov/articles/PMC9793662/ |
| Pythia · ScRNA-Seq QC FAQ | 博客 | 辅读 | 「先松后紧、看下游再回炉」；权威性弱于上表 | https://www.pythiabio.com/post/scrna-seq-analysis-faqs-and-tips-to-avoid-common-pitfalls-part-1-quality-control |

### 1.2 数据 / benchmark（Fit）

| 名称 | 类型 | 用途 | 说明 | 获取 |
|------|------|------|------|------|
| Best Practices / Scanpy / Seurat 教程自带示例矩阵 | 小公开数据 | **Fit（最快）** | 与教程材料同源，可自拟「该滤/不该滤」案例 | 随各教程仓库或 notebook |
| 公开 10x PBMC（或同类 demo） | 原始/处理后矩阵 | Fit | 配实验室或文献惯用阈作软金标 | 10x datasets 或教程链接 |
| Xi & Li 2021 双细胞方法比较 | 文献 + 评测设定 | Fit（工具/取阈） | 支撑「用哪套 doublet 分数、阈取哪」 | 检索 *benchmarking doublet detection scRNA-seq Xi Li* |
| 带作者 QC 参数的论文补充材料 | 组织特异 | Fit | 把作者写死的 mito%/UMI 阈当公开尺子，用你的数据对照 | 按组织挑 1–2 篇 Methods/Supplement |
| 自建案例表（5–20 条） | 人工整理 | Fit（无金标路径） | 字段随意：QC 摘要 → 专家倾向（留/丢/存疑）+ 理由 | 组内笔记即可 |

**线 A Fit 时拟合什么：** 观测指标（UMI、n_genes、mito%、doublet score…）与阈值（固定值 / MAD 倍数 / 分位数）；候选动作（留/丢）一般不动拓扑，除非材料缺分支。

---

## 2. 线 B — 细胞类型标注（金标友好）

决策点典型形态：看 marker / 参考映射置信度 / 粒度 → 判赋哪类标签、是否上卷 ontology、是否标 novel。

### 2.1 材料（Build）

| 名称 | 类型 | 用途 | 说明 | 链接 |
|------|------|------|------|------|
| Azimuth 文档 / 参考映射说明 | 文档 + 参考 | **Build（首选之一）** | 「映射到参考 → 看置信度 → 赋细/粗标签」决策链清楚 | Azimuth / Satija lab 官方文档（按组织选参考） |
| Single-cell Best Practices · 标注相关章节 | 在线书 | Build | 与全书一致的流程叙述（以站点目录为准） | https://www.sc-best-practices.org/ |
| CASSIA 方法文（及同类 LLM/自动标注文） | 论文 | Build 辅 | Methods 里常列金标集与评测协议，可抄决策结构 | Nature Communications 预印/正式版检索 CASSIA cell annotation |
| OnClass / 层级 ontology 标注文 | 论文 | Build（层级决策） | 粗标签 vs 细标签、non-leaf、LCAD 等，适合「粒度」决策点 | 检索 OnClass cell ontology annotation |
| 组织特异 atlas 论文 Methods（如 HLCA） | 论文 | Build | 专家如何定名、如何解决冲突——可挖未写全的先验 | 按器官选 1 篇主 atlas |

### 2.2 数据 / benchmark（Fit）

| 名称 | 类型 | 用途 | 说明 | 备注 |
|------|------|------|------|------|
| **Tabula Sapiens**（含 v2） | 多组织 atlas | **Fit（首选金标）** | 人工整理标签；体量大，**务必抽子集** | CELLxGENE / Tabula Sapiens 发布页 |
| **Azimuth** 组织参考及 PBMC 等常用集 | 参考 + 评测常用 | Fit | 多篇标注方法以此为金标或对照 | Azimuth 参考列表 |
| **CASSIA 五套经典金标集** | 评测集合 | Fit | 文中汇总：GTEx、Tabula Sapiens、HCL、MCA、Azimuth 等 | 见 CASSIA 论文 Methods |
| **HLCA** | 肺 atlas | Fit | 单器官、标签相对干净，适合跨数据集设定 | CELLxGENE / HLCA 发布 |
| **AIDA** 等队列标注集 | 队列 | Fit | 常与 Tabula/HLCA 一起出现在标注评测 | 随具体论文 |
| **MCA / HCL** | 小鼠/人景观 | Fit | 历史常用标注基准，标签体系需注意版本 | 随 CASSIA/历史文献 |
| CELLxGENE 精选带 `cell_type` 的公开集 | 门户 | Fit 取材 | 按组织过滤后导出小 h5ad | https://cellxgene.cziscience.com/ |

**线 B Fit 时拟合什么：** 观测指标（marker 一致性、映射 score、簇纯度…）与阈值（置信度 cutoff、是否接受细粒度）；金标 = 作者/参考标签。无金标时可用「marker 是否自洽 / 与近邻标签是否冲突」做对照自检。

---

## 3. 推荐试跑包（两者都要）

### 包 A — QC 阈值（先打通 Fit 规程）

| 项 | 选定 |
|----|------|
| Build 主材料 | [Best Practices · QC](https://www.sc-best-practices.org/preprocessing-visualization/quality-control/) |
| Build 对照材料（可选） | Luecken & Theis 2019 或 10x QC 指南 |
| Fit 数据 | 教程自带示例矩阵 **或** 公开 10x PBMC 小子集 |
| Fit 案例 | 8–15 条：含「高 mito 但可能是呼吸相关」「低 UMI 静息群」「疑似 doublet」等 |
| 成功标准示例 | 有倾向的案例在当前阈值下全部说得通；连续一轮无实质改动 |

### 包 B — 细胞标注（有金标）

| 项 | 选定 |
|----|------|
| Build 主材料 | Azimuth 文档（选定一个组织参考）+ Best Practices 标注相关节 |
| Fit 数据 | Tabula Sapiens **单组织子集**（如 lung 或 blood，先 <5 万细胞）**或** Azimuth PBMC 评测常用集 |
| Fit 案例 | 从金标中抽样：易混类型对（如 T 亚群）、低置信映射、粗标签 vs 细标签 |
| 成功标准示例 | 抽样金标案例在阈值下分支与金标一致（或 ontology 可接受的上卷）；冲突须进拟合日志 |

### 包 C — 串联（可选第二周）

1. 用包 A 的技能对同一矩阵做 QC 决策。  
2. 用包 B 的技能对保留细胞做标注决策。  
3. 记录：QC 过紧是否吃掉稀有类型（倒推「材料未写」的先验）。

---

## 4. 暂不优先（避免第一轮发散）

- 全库级 atlas 一次吃完（先子集）。  
- 纯 foundation model 排行榜、无「看什么/阈值」叙述的方法文。  
- scIB 整合榜（可作后续「策略选择」决策点，不是 QC/标注第一优先级）。  
- 仅有 accuracy 表、没有案例级可解释判断的汇总。

---

## 5. 下载与合规注意

- 遵守各数据集 license（Tabula Sapiens、CELLxGENE、10x demo 等）。  
- 拟合日志与案例中不要写入未授权的人类可识别信息。  
- 大文件不要提交进本仓库；试跑产物放工作区或领域技能目录本地。

---

## 6. 与本仓库的关系

- 本清单是 **试跑备忘**（`docs/resources/`），不是领域技能产物。  
- CraftSense 规程见 `craft-sense/SKILL.md` 或 `craft-sense/SKILL.zh.md`。  
- 试跑产生的决策点图、领域 `SKILL.md`、`references/fit-log.md` 属于**领域技能交付物**，不要写回 `craft-sense/`。
