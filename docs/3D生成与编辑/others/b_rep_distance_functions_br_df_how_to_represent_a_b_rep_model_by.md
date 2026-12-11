---
title: >-
  [论文解读] BR-DF: 用体积距离函数表示 B-Rep 模型
description: >-
  [arXiv 2025][体积表示][SFU/Autodesk] 提出 B-Rep 距离函数(BR-DF)全新表示：SDF 编码表面几何，逐面 UDF 编码顶点/边/面及连接；扩展 Marching Cubes 恒定地把 BR-DF 转为水密 faceted B-Rep（100% 成功率，从不失败）；用 3D U-Net 多分支潜在扩散联合生成 SDF+UDF，生成质量对标 SOTA 且达成前所未有的 100% B-Rep 生成成功率。
tags:
  - "arXiv 2025"
  - "3D生成与编辑"
  - "B-Rep表示"
  - "距离函数"
  - "SDF"
  - "UDF"
  - "Marching Cubes"
  - "3D U-Net扩散"
  - "100%成功率"
---
# B-Rep Distance Functions (BR-DF): How to Represent a B-Rep Model by Volumetric Distance Functions?

**会议**: arXiv 2025
**arXiv**: 原文未提供编号（arXiv 2025）
**代码**: 论文摘要未明确给出
**领域**: B-Rep 表示 / 扩散生成 / CAD
**关键词**: BR-DF, SDF, 逐面 UDF, Marching Cubes, 体积距离函数, 水密性, 3D U-Net 扩散, 100%成功率

## 一句话总结
Simon Fraser University、Autodesk 与 Wayve 提出 BR-DF——一种全新的 B-Rep 几何表示：用**有符号距离函数（SDF）**编码 CAD 模型的表面网格几何，用**逐面无符号距离函数（UDF）**编码 B-Rep 的顶点、边、面及拓扑信息；扩展的 Marching Cubes 算法能**恒定地**（never fails）把 BR-DF 直接转换成水密 faceted B-Rep；利用其体积特性，用 3D U-Net 多分支潜在扩散联合生成 SDF 与逐面 UDF。在 DeepCAD/ABC 上生成质量对标 SOTA，同时达成前所未有的 **100% B-Rep 生成成功率**。

## 背景与动机
体积距离函数（SDF + Marching Cubes）是几何处理的基础，在深度学习时代仍是 3D 重建/生成的核心。CAD 实体建模要求水密性，SDF 天然保证水密表示——是表示 CAD B-Rep 的有吸引力选择。

但现有 B-Rep 生成方法（自回归、树结构扩散）的成功率远非 100%（常在 40-70%），拓扑有效性是主要瓶颈。BR-DF 想利用 SDF 的"天然水密"特性 + UDF 编码拓扑，实现"从不失败"的 B-Rep 生成。

## 核心问题
如何用体积距离函数完整表示 B-Rep 的几何（面）与拓扑（顶点/边/面连接）？如何让生成模型可靠地产生 100% 有效的 B-Rep？

## 方法详解

### BR-DF 表示
- **SDF**：编码 CAD 模型的表面网格几何（零等值面 = 表面）；
- **逐面 UDF**：对 F 个面，零等值面上每个点关联 F 维 face UDF 标量场：
  - B-Rep 面由 UDF 最小值确定；
  - 当至少两个面共享同一最小 UDF → 形成边；
  - 至少三个面共享最小 UDF → 形成顶点。
- **转换算法**：扩展 Marching Cubes，先从 SDF 重建表面网格，再基于表面网格 + UDF 恢复所有 B-Rep 顶点、边、面及拓扑——得到**分段（faceted）B-Rep**（可再用标准 mesh-to-BRep 工具转为精确 B-Rep）。

### 关键设计
1. **SDF + 逐面 UDF 完整编码几何+拓扑（核心）**：SDF 保几何与水密，UDF 保拓扑——两者结合完整表示 B-Rep。
2. **转换"从不失败"（100% 成功）**：扩展 Marching Cubes 的转换过程恒定成功——这是体积表示的巨大优势，彻底解决拓扑有效性瓶颈。
3. **体积表示的生成便利**：作为体积网格上的标量函数集合，可直接用 3D U-Net 扩散生成——无需处理不规则图结构。
4. **多分支潜在扩散**：3D U-Net backbone 联合生成 SDF 与逐面 UDF。

### 训练/推理
在 DeepCAD/ABC 数据上训练；推理时生成 BR-DF → 扩展 Marching Cubes 转 faceted B-Rep → （可选）转精确 B-Rep。

## 实验关键数据

**生成质量**

| 方法 | COV%↑ | MMD↓ | JSD↓ | Novel%↑ | Unique%↑ | Valid%↑ |
|---|---|---|---|---|---|---|
| DeepCAD | 65.5 | 1.29 | 1.67 | 87.4 | 89.3 | 46.1 |
| SolidGen | 71.0 | 1.08 | 1.31 | 99.1 | 96.2 | 60.3 |
| BRepGen | 73.9 | 1.04 | 1.28 | 99.8 | 99.7 | 62.9 |
| **Ours (BR-DF)** | 73.7 | 1.09 | 1.40 | 99.9 | 99.1 | **100** |
| BRepGen_ABC | 57.9 | 1.35 | 3.69 | 99.7 | 99.4 | 48.2 |
| Ours_ABC | 56.8 | 1.35 | 3.80 | 99.9 | 99.5 | **100** |

**重建任务（CD/IR/STR）**

| 方法 | CD↓ | IR↓ | STR↑ |
|---|---|---|---|
| DeepCAD | 7.6e-4 | 3.21% | 95.21% |
| Ours | 6.6e-4 | **0.00%** | **100%** |

**bbox 消融**：Pred(COV 73.7/Valid 100) vs w/o bbox(COV 66.1) vs GT bbox(COV 75.8)——bbox 条件对生成质量重要。

### 要点
- **100% 有效率**：无论 DeepCAD/ABC，生成成功率恒定 100%——前所未有的可靠性。
- 生成质量对标 SOTA：COV 73.7、MMD 1.09 与 BRepGen 相当（略低），但有效性碾压。
- 重建 IR 0%、STR 100%，CD 更低——体积表示的重建极可靠。
- bbox 条件影响明显（COV 73.7 vs 66.1）。

## 亮点 / 我学到了什么
- **"用体积表示换拓扑可靠性"**：把不规则 B-Rep 转成规则体积网格上的标量场，换来"转换从不失败"——用表示的规整性换取生成的可靠性，是极务实的权衡。
- **SDF 天然水密 = 工程可用性的免费保障**：SDF 的零等值面天然闭合，彻底解决 B-Rep 生成中最头疼的有效性/水密性问题——选对表示，难题自动消解。
- **UDF 编码拓扑的巧思**：用逐面 UDF 的最小值共享关系定义面/边/顶点（2 个共享=边，3 个共享=顶点）——把拓扑关系转化为标量场的比较，非常优雅。
- **100% 成功率的意义**：对工程应用，可靠性比质量的小幅提升更重要——100% 有效意味着生成的每个结果都可用。

## 局限与展望
- 输出是 **faceted B-Rep**（分段三角网格），需标准工具转为精确 B-Rep（CAD 内核兼容的 NURBS）——增加后处理步骤。
- 体积网格分辨率限制几何精度（高分辨率代价大）。
- COV/MMD 略逊 BRepGen，质量并非绝对最优——可靠性与质量的权衡。
- 逐面 UDF 随面数 F 增长，大规模模型的内存/计算开销大。

## 与相关工作的对比
- **vs BRepGen/SolidGen/DeepCAD**：BR-DF 有效性 100% 碾压（62.9/60.3/46.1），质量相当。
- **vs HoLa（整体表示）**：HoLa Val 82.68%（DeepCAD），BR-DF 100%——体积表示在可靠性上更彻底。
- **vs BrepGPT**：BrepGPT COV 79.32 更高但 Valid 83.9%，BR-DF 反之——质量 vs 可靠性的取舍。

## 与我的研究方向的关联
- **100% 水密 → 直接可网格化**：我的 fTetWild 网格化链路最怕非水密/无效模型，BR-DF 保证 100% 水密 faceted B-Rep——若能接入我的 pipeline，将彻底消除"生成模型无效导致网格化失败"的问题。
- **体积表示 ↔ FEA 的天然亲和**：FEA 本身基于体网格，BR-DF 的体积 SDF 表示与体网格生成（如从 SDF 直接生成四面体网格）天然契合——可能打通"体积生成→体网格→FEA"的直接链路。
- **faceted → 精确 B-Rep 的转换**：提醒我关注"体积表示 → CAD 内核可用表示"的转换工具（fTetWild 也涉及类似转换）——这是连接生成与工程仿真的关键环节。
- **可靠性优先的工程思维**：100% 有效率的追求，与我做结构分析时"先保证模型可用再优化质量"的思路一致。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ BR-DF 表示 + 从不失败的 Marching Cubes 转换 + 100% 成功率
- 实验充分度: ⭐⭐⭐⭐ 生成 + 重建 + 消融 + 多数据集（质量指标略简）
- 写作质量: ⭐⭐⭐⭐ arXiv 论文，表示阐述清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 100% 水密 + 体积表示 + FEA 亲和，直击我的可网格化链路

## 相关论文
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../SIGGRAPH/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[TMLR 2023\] SolidGen: Direct B-rep Synthesis](solidgen_an_autoregressive_model_for_direct_b_rep_synthesis.md)
- [\[TOG 2025\] HoLa: B-Rep Generation using Holistic Latent Representation](../SIGGRAPH/hola_b_rep_generation_using_a_holistic_latent_representation.md)
- [\[TOG 2025\] BrepGPT: Autoregressive B-rep Generation with Voronoi Half-Patch](brepgpt_autoregressive_b_rep_generation_with_voronoi_half_patch.md)
