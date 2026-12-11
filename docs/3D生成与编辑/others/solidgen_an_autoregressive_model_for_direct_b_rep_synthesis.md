---
title: >-
  [论文解读] SolidGen: 直接合成 B-rep 的自回归模型
description: >-
  [TMLR 2023][B-rep生成][Autodesk/TU Munich] 首个无需 CAD 操作序列监督、直接合成 B-rep 的生成模型：提出 indexed boundary representation 把 B-rep 表示为可学习的数值数组，用 Transformer + 两级指针网络逐步生成顶点、边、面；支持类别/图像/体素条件生成。Edge/face Top-1 达 99%+，Valid 87%+，是绕过 sketch-extrude 限制、直接生成可编辑 B-rep 的奠基工作。
tags:
  - "TMLR 2023"
  - "3D生成与编辑"
  - "B-rep生成"
  - "自回归"
  - "指针网络"
  - "indexed B-rep"
  - "直接合成"
  - "Autodesk"
  - "自由曲面"
---
# SolidGen: An Autoregressive Model for Direct B-rep Synthesis

**会议**: TMLR 2023 (Transactions on Machine Learning Research, 02/2023)
**arXiv**: 原文未提供编号（TMLR 2023）
**代码**: 论文摘要未明确给出
**领域**: B-rep 生成 / 自回归模型 / CAD
**关键词**: SolidGen, 直接 B-rep 合成, indexed B-rep, 两级指针网络, Transformer, 顶点-边-面, 自由曲面, 无操作序列监督

## 一句话总结
Autodesk 与 TU Munich 等提出 SolidGen——**首个无需 CAD 建模操作序列监督、直接合成 B-rep** 的生成模型：提出 indexed boundary representation 把 B-rep 表示为可学习的数值数组且能完整恢复几何与拓扑，用 Transformer + 两级指针网络逐步生成顶点、边、面；支持类别标签/图像/体素条件生成。顶点/边/面 Top-1 精度达 86%/99%/99%，生成有效率 87%+，是绕过 sketch-extrude 限制、直接生成可编辑 B-rep 的奠基工作。

## 背景与动机
现有序列 CAD 生成方法预测 sketch/extrude 操作序列，再用几何内核执行恢复 B-rep。虽能生成可编辑 CAD，但有根本局限：
- 限于 sketch+extrude，难扩展到其他操作或薄板体；
- 倒角/圆角（对结构性能与制造便利至关重要）作用于 B-rep 边，但边在预测实体建成前不可用；
- sketch-extrude 用 2D 平面曲线，难扩展到自由曲面。

直接合成 B-rep 有明显优势：
1. **数据更多**：无操作历史的 CAD 数据远多于有历史的（ABC 100 万 vs DeepCAD ~19 万）；
2. **支持自由曲面**：Bézier、NURBS、T-spline、Catmull-Clark 等几何拓扑相似，可直接建模；
3. **能解决特定问题**：如修补缺失/裁剪不良的面、修复偏置失败区域、创建模具分型面等——这些需要直接 B-rep 方法。

## 核心问题
如何在没有建模操作序列监督的情况下，用神经网络直接生成拓扑有效、几何精确的 B-rep？如何把 B-rep 表示为适合机器学习、又能完整恢复几何拓扑的形式？

## 方法详解

### 整体框架
SolidGen 用 Transformer + 两级指针网络，逐步增量式构建 B-rep：先生成顶点，再生成边，最后生成面（图 1 展示两个样本的边/面生成快照）。每一步都是自回归的，且用指针网络从已有元素中选择（如面由哪些边构成）。

### 关键设计
1. **indexed boundary representation（核心表示创新）**：把 B-rep 表示为数值数组，适合机器学习，同时能完整恢复几何与拓扑——这是能直接生成 B-rep 的关键。
2. **两级指针网络（two-level pointer networks）**：用于从已生成的顶点/边中选择来构造更高层元素（边由顶点构成、面由边构成），保证拓扑引用的正确性。
3. **无需操作序列监督**：直接从 B-rep 数据学习，摆脱对 sketch/extrude 历史的依赖——数据规模大幅扩展。
4. **条件生成**：支持类别标签、图像、体素条件（w/class、w/image、w/voxel），实现可控生成。
5. **自由曲面潜力**：直接 B-rep 表示为扩展到 Bézier/NURBS 等自由曲面打开大门（本文主要是平面/二次曲面基础）。

### 训练策略
在 PVar 与 DeepCAD 数据集上训练，评估 NLL 与 Top-1 精度； unconditional 生成与条件生成都做了实验。

## 实验关键数据

**NLL 与 Top-1 精度（越低/越高越好）**

| 数据集 | 模型 | NLL Total↓ | Top-1 Vert.↑ | Top-1 Edge↑ | Top-1 Face↑ | Top-1 Mean↑ |
|---|---|---|---|---|---|---|
| PVar | Uniform | 56.99 | 2.01 | 1.59 | 2.04 | 1.88 |
| PVar | **SolidGen** | **4.54** | 91.30 | 99.97 | 99.88 | 97.05 |
| PVar | w/class (all) | 1.32 | 92.43 | 99.97 | 99.89 | 97.43 |
| DeepCAD | Uniform | 61.51 | 1.48 | 1.10 | 1.42 | 1.33 |
| DeepCAD | **SolidGen** | **6.11** | 86.12 | 98.87 | 99.55 | 94.85 |
| DeepCAD | w/image (all) | 2.51 | 89.74 | 98.84 | 99.31 | 95.96 |
| DeepCAD | w/voxel (all) | 3.17 | 91.26 | 98.62 | 99.18 | 96.35 |

> 边/面 Top-1 达 99%+，说明指针网络能极准确地选择拓扑元素；条件（图像/类别）进一步降低 NLL。

**无条件生成质量（Valid/Novel/Unique，不同温度 p）**

| 模型 | Valid%↑ | Novel%↑ | Unique%↑ |
|---|---|---|---|
| SolidGen (p=0.7) | 86.70 | 82.46 | 83.91 |
| SolidGen (p=0.8) | 85.21 | 88.09 | 93.65 |
| SolidGen (p=0.9) | 83.10 | 92.38 | 97.49 |
| DeepCAD | 62.11 | 96.73 | 99.01 |

**条件生成**

| 条件 | Valid%↑ | Novel%↑ | Unique%↑ |
|---|---|---|---|
| Class (PVar) | 83.48 | 92.35 | 70.71 |
| Image (DeepCAD) | 71.45 | 94.61 | 75.08 |
| Voxel (DeepCAD) | 66.78 | 92.75 | 53.95 |

### 要点
- 边/面 Top-1 精度 99%+：两级指针网络对拓扑元素选择极其准确。
- 有效率 87% 高于 DeepCAD 的 62%——直接 B-rep 生成的拓扑有效性反而更好。
- 条件生成有效：类别/图像/体素条件都能有效降低 NLL 并支持可控生成。
- 数据规模优势：无需操作历史，可用 ABC 等 100 万级数据（vs 序列方法的 19 万）。

## 亮点 / 我学到了什么
- **"直接生成 B-rep"的范式开创**：绕过 sketch-extrude 的种种限制（倒角圆角、自由曲面、薄板体），直接建模 CAD 的原生表示——这是 B-rep 生成研究的起点。
- **indexed B-rep 表示是关键**：把图结构的 B-rep 转成可学习的数值数组，同时保证可完整恢复——"表示的设计"再次成为突破的前提。
- **指针网络处理拓扑引用**：面由边构成、边由顶点构成，本质是"从已有集合中引用元素"，指针网络天然适合——这个模式在 Pointer-CAD 中也有回响。
- **无监督序列 = 数据规模解放**：摆脱操作历史依赖，数据量从 19 万跃升到 100 万级——表示选择直接决定可用数据规模。

## 局限与展望
- 主要处理平面/二次曲面，自由曲面（B-Spline/NURBS）虽有潜力但未充分实现——BrepGen 后来补上这一环。
- 有效率 ~87%，仍有 13% 无效，B-rep 拓扑脆弱性依然存在。
- 自回归逐步生成，序列长、推理较慢。
- 生成的 B-rep 缺少参数化设计历史与设计意图（可编辑性弱于序列方法）——这正是 v1/v2 Pointer-CAD 和 FutureCAD 后续试图弥合的。

## 与相关工作的对比
- **vs DeepCAD（序列方法）**：SolidGen 无需操作历史、支持更大 数据、有效率 87% vs 62%，但缺参数化历史。
- **vs BrepGen（后续扩散方法）**：BrepGen 用 diffusion + 结构化潜在几何，首次支持自由曲面，可视为 SolidGen 路线的进阶。
- **vs CADFS/CADmium（代码/序列）**：那些重参数化可编辑性，SolidGen 重直接 B-rep 拓扑正确性——两条互补路线。
- **在后续对比中**：BrepGen 论文中 SolidGen 的 COV 71.03/MMD 1.08/JSD 1.31 作为强基线，被 BrepGen 超越。

## 与我的研究方向的关联
- **B-rep 直接生成 → 我的 FEA 链路**：我的家具结构分析从 B-rep 出发做 fTetWild 网格化，SolidGen 直接生成 B-rep 有效率 87%，且无需操作历史——对 DSO-V2 中无历史记录的家具模型生成更适配。
- **拓扑有效性是关键**：边/面 99% 的拓扑选择精度意味着生成的 B-rep 结构正确，这对网格化成功至关重要——拓扑错误是我链路中最常见的失败源。
- **倒角/圆角的结构意义**：论文特别强调倒角圆角对结构性能的重要性，这正是我家具应力集中分析关注的重点——直接 B-rep 方法能表达这些，序列方法不能。
- **indexed B-rep 表示**：对我理解 DSO-V2 家具 CAD 的底层数据表示、设计数据 pipeline 有参考价值。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个直接 B-rep 生成模型 + indexed B-rep 表示
- 实验充分度: ⭐⭐⭐⭐ 两数据集 + NLL/Top-1 + 生成质量 + 条件生成
- 写作质量: ⭐⭐⭐⭐ TMLR 标准，贡献点清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 直接 B-rep + 拓扑有效性 + 倒角圆角，直击我的 FEA 链路

## 相关论文
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../SIGGRAPH/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[CVPR 2019\] ABC: A Big CAD Model Dataset](../CVPR/abc_a_big_cad_model_dataset_for_geometric_deep_learning.md)
- [\[ICCV 2021\] DeepCAD: A Deep Generative Network for CAD Models](../ICCV/deepcad_a_deep_generative_network_for_computer_aided_design_models.md)
- [\[ECCV 2026\] Pointer-CAD v2: Dimension-Aware Parametric Precision](../ECCV/pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware.md)
