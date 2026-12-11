---
title: >-
  [论文解读] DTGBrepGen: 拓扑与几何解耦的 B-rep 生成模型
description: >-
  [arXiv 2025][拓扑-几何解耦][中科大] 针对 B-rep 拓扑几何相互依赖难建模，提出解耦框架：两阶段先独立建模边-面/边-顶点邻接生成有效拓扑（严格拓扑约束），再用 Transformer 扩散按顺序生成顶点→边→面几何（B-spline 表示，直接学控制点）；DeepCAD COV 74.52/MMD 1.07/Valid 79.80% 超 BRepGen，家具子集（桌/椅/床/沙发）全面领先，Valid 88-92%。
tags:
  - "arXiv 2025"
  - "3D生成与编辑"
  - "B-rep生成"
  - "拓扑几何解耦"
  - "B-spline"
  - "中科大"
  - "家具生成"
  - "两阶段拓扑"
  - "Transformer扩散"
---
# DTGBrepGen: A Novel B-rep Generative Model through Decoupling Topology and Geometry

**会议**: arXiv 2025 (arXiv:2503.13110v1)
**arXiv**: [2503.13110](https://arxiv.org/abs/2503.13110)
**代码**: [github.com/jinli99/DTGBrepGen](https://github.com/jinli99/DTGBrepGen)
**领域**: B-rep 生成 / 拓扑-几何解耦 / CAD
**关键词**: DTGBrepGen, 拓扑几何解耦, 两阶段拓扑生成, B-spline, Transformer 扩散, 家具生成, 中科大, 有效性

## 一句话总结
中国科学技术大学提出 DTGBrepGen——针对 B-rep 拓扑与几何复杂相互依赖、现有方法重几何轻拓扑导致结构有效性差的问题，提出**拓扑-几何解耦框架**：先用两阶段过程（独立建模边-面邻接、边-顶点邻接）生成严格有效的拓扑结构，再用 Transformer 扩散按顺序生成顶点→边→面几何（曲线/曲面用 B-spline 表示，直接学控制点分布，更精确）；在 DeepCAD/ABC/家具数据集上，拓扑有效性与几何精度全面超越 BRepGen 等方法，家具子集（桌/椅/床/沙发）COV/MMD/JSD 全面领先，有效率 88–92%。

## 背景与动机
B-rep 用参数化曲面（面）、曲线（边）、顶点定义几何与拓扑，是 CAD 主流格式。自动生成有效高质量 B-rep 很难，因为拓扑与几何复杂依赖。现有方法（命令序列、SolidGen、BRepGen）多优先几何表示、对拓扑约束关注不足，难以同时保证结构有效性与几何精度：
- SolidGen 限简单棱柱，不支持复杂曲面；
- BRepGen 难以从生成的几何属性可靠重建拓扑。

DTGBrepGen 想解耦拓扑与几何，分别用最适合的方法处理，同时保证有效性与精度。

## 核心问题
如何生成严格拓扑有效（每条边连两顶点、每面的边成闭合环）且几何精确的 B-rep？如何解耦拓扑与几何，避免相互干扰？

## 方法详解

### 整体框架（两大部分）
1. **拓扑生成（两阶段，Transformer encoder-decoder）**：
   - 第一阶段：生成边-面邻接关系（edge-face adjacencies）；
   - 第二阶段：建立边-顶点连接（edge-vertex connections）。
   - 严格遵循拓扑约束（每条边连两个顶点、面上边成闭合环）。
2. **几何生成（Transformer 扩散）**：在已定拓扑上，按顺序生成顶点坐标 → 边几何 → 面几何，曲线/曲面用 **B-spline** 表示，直接学习控制点分布（比离散点采样更精确）。

### 关键设计
1. **拓扑-几何解耦（核心）**：先生成有效拓扑骨架，再填充几何——避免同时建模两者的困难，拓扑有效性由专门阶段保证。
2. **两阶段拓扑生成**：把拓扑拆成边-面、边-顶点两个独立的邻接建模，降低约束满足难度。
3. **B-spline 几何表示**：不像 UV-Net/BRepGen 用离散点采样，而用 B-spline 控制点——更精确、数学上更严格，能表达复杂曲面。
4. **顺序几何生成**：顶点→边→面，配合扩散模型逐步生成。
5. **家具数据集验证**：在真实家具子集（桌/椅/床/沙发等）上验证，与我的研究高度相关。

### 训练策略
拓扑生成用 Transformer encoder-decoder；几何生成用 Transformer 扩散；在 DeepCAD/ABC/家具数据上训练。

## 实验关键数据

**B-rep 生成质量**

| 数据集 | 方法 | COV↑ | MMD↓ | JSD↓ | Novel↑ | Unique↑ | Valid↑ |
|---|---|---|---|---|---|---|---|
| DeepCAD | DeepCAD | 70.81 | 1.31 | 1.79 | 93.80 | 89.79 | 58.10 |
| DeepCAD | BRepGen | 72.38 | 1.13 | 1.29 | 99.72 | 99.18 | 68.23 |
| DeepCAD | **Ours** | **74.52** | **1.07** | **1.02** | **99.79** | 98.94 | **79.80** |
| ABC | BRepGen | 64.29 | 1.53 | 1.86 | 99.68 | 99.05 | 47.11 |
| ABC | **Ours** | **71.13** | **1.33** | **1.59** | 99.73 | 99.12 | **62.08** |

**家具子集（COV↑/MMD↓/JSD↓，DTGBrepGen vs BRepGen）**

| 类别 | BRepGen COV | Ours COV | BRepGen MMD | Ours MMD | BRepGen JSD | Ours JSD |
|---|---|---|---|---|---|---|
| Table | 65.08 | **70.20** | 0.97 | **0.63** | 4.30 | **2.69** |
| Chair | 61.24 | **69.48** | 0.91 | **0.67** | 3.50 | **2.36** |
| Bed | 59.30 | **71.11** | 0.75 | **0.58** | 3.66 | **2.47** |
| Sofa | 67.82 | **73.46** | 0.45 | **0.42** | 1.86 | **1.75** |

**家具细类 COV（节选）**：Bathtub 49.82 vs 28.50、Cabinet 69.16 vs 34.57、Chair 80.17 vs 72.45——家具细类全面大幅领先。

**有效率（DeepCAD/ABC/Furniture）**：92.10% / 89.20% / 88.10%（另一组 90.24/84.61/82.59%）——家具上有效率 82-88%。

### 要点
- 有效率显著提升：DeepCAD 79.80% vs BRepGen 68.23%，ABC 62.08% vs 47.11%。
- 家具子集全面领先：桌/椅/床/沙发 COV/MMD/JSD 全优，Cabinet 69.16 vs 34.57（翻倍）。
- B-spline 表示带来几何精度提升（MMD/JSD 更低）。
- 家具有效率 88%，工程可用性较好。

## 亮点 / 我学到了什么
- **"解耦"处理强耦合问题**：拓扑与几何相互依赖难联合建模，DTGBrepGen 拆开分别用最适合的方法（拓扑用约束生成、几何用扩散+B-spline）——分治策略的经典应用。
- **先拓扑后几何保证有效性**：先确定严格有效的拓扑骨架，再填几何——有效性由第一阶段保证，避免事后修补。
- **B-spline 优于离散点采样**：直接学控制点，几何更精确、表达更复杂曲面——表示精度决定生成质量。
- **家具实验的针对性**：专门在桌/椅/床/沙发上验证，说明方法对工程常见类别有效——与我的研究直接呼应。

## 局限与展望
- 拓扑与几何仍有先后顺序依赖，拓扑错误会传导到几何。
- 有效率 ~80-92%，仍有提升空间（低于 BR-DF 的 100%）。
- B-spline 控制点学习的收敛性与稳定性未充分讨论。
- 复杂拓扑（多面嵌套、高阶相交）的两阶段生成能力未验证。

## 与相关工作的对比
- **vs BRepGen**：全指标领先，家具子集优势尤其明显（Cabinet COV 69.16 vs 34.57）。
- **vs SolidGen**：支持复杂曲面（B-spline），不局限棱柱。
- **vs BR-DF（100% 有效）**：DTGBrepGen Valid 79.80%（低），但输出精确 B-spline B-Rep（BR-DF 是 faceted），几何质量更原生。
- **vs BrepGPT/HoLa**：同为提升有效性，DTGBrepGen 靠解耦 + B-spline，家具专项验证更充分。

## 与我的研究方向的关联
- **家具生成直接相关（最高优先级）**：DTGBrepGen 专门在桌/椅/床/沙发等家具上验证，且全面超越基线——这与我的 DSO-v2 家具结构优化研究对象完全一致，方法可直接借鉴到我的家具生成 pipeline。
- **B-spline 精确几何 → 可仿真**：B-spline 控制点表示的精确曲面，对家具的应力集中（圆角）与网格化质量更有利——比 faceted/mesh 表示更适合我的 FEA 链路。
- **有效率 88% → 需筛选**：家具有效率 88% 意味着约 1/8 生成无效，我在接入 FEA 前仍需做有效性/水密性筛选。
- **拓扑-几何解耦 ↔ 我的结构-参数解耦**：我在家具结构优化中也是"先定结构拓扑，再优化尺寸参数"——DTGBrepGen 的解耦思路与我的 DSO-v2 工作流高度一致。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 拓扑几何解耦 + 两阶段拓扑 + B-spline 几何的 B-rep 生成
- 实验充分度: ⭐⭐⭐⭐⭐ 三数据集 + 家具专项 + 细类对比 + 有效率
- 写作质量: ⭐⭐⭐⭐ arXiv 论文，方法阐述清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 家具专项 + B-spline 精确几何 + 解耦思路，直击我的 DSO-v2 家具研究

## 相关论文
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../SIGGRAPH/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[TMLR 2023\] SolidGen: Direct B-rep Synthesis](solidgen_an_autoregressive_model_for_direct_b_rep_synthesis.md)
- [\[TOG 2025\] BrepGPT: Autoregressive B-rep Generation with Voronoi Half-Patch](brepgpt_autoregressive_b_rep_generation_with_voronoi_half_patch.md)
- [\[arXiv 2025\] BR-DF: B-Rep Distance Functions](b_rep_distance_functions_br_df_how_to_represent_a_b_rep_model_by.md)
