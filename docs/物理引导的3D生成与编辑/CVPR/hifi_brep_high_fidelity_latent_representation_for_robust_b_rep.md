---
title: >-
  [论文解读] HiFi-BRep: 面向鲁棒 B-rep 生成的高保真潜在表示
description: >-
  [CVPR 2026][高保真表示][浙大CAD&CG] 针对 B-rep 生成的"表示脆弱性"（padding 噪声/特征污染）与"生成脆弱性"（级联误差、不可微有效性导致训练推理失配），提出 HiFi-BRep：拓扑感知编码器用可学习 query 消除 padding + 拓扑引导注意力防污染，单阶段解码器并行联合预测几何与拓扑并把流形约束作为可微目标（而非后处理）；DeepCAD Valid 72.2%/可编译率 90.38% 领先，推理 3.83s（BRepGen 8.09s），消融验证有效性达 95.2%。
tags:
  - "CVPR 2026"
  - "物理引导的3D生成与编辑"
  - "B-rep生成"
  - "高保真潜在"
  - "可微有效性约束"
  - "单阶段解码"
  - "拓扑感知编码"
  - "浙大CAD&CG"
  - "鲁棒性"
---
# HiFi-BRep: High-Fidelity Latent Representation for Robust B-Rep Generation

**会议**: CVPR 2026 (Open Access)
**arXiv**: 原文未提供编号（CVPR 2026 Open Access 版本）
**代码**: [github.com/1nnoh/HiFi-BRep](https://github.com/1nnoh/HiFi-BRep)
**领域**: B-rep 生成 / 高保真表示 / 鲁棒性
**关键词**: HiFi-BRep, 高保真潜在, 拓扑感知编码, 可学习 query, 拓扑引导注意力, 单阶段并行解码, 可微流形约束

## 一句话总结
浙江大学 CAD&CG 国家重点实验室等提出 HiFi-BRep——针对现有 B-rep 生成的两类脆弱性：表示脆弱性（padding 噪声污染潜在空间）与生成脆弱性（级联误差传播 + 不可微有效性导致训练/推理失配），提出拓扑感知编码器（可学习 query 消除 padding、拓扑引导注意力防止特征污染）构建高保真潜在，并用单阶段解码器并行联合预测几何与拓扑、把核心流形约束嵌入为可微学习目标（而非推迟到后处理）；DeepCAD 上 Valid 72.2%、可编译率 90.38% 领先 SOTA，推理 3.83s（BRepGen 8.09s），消融验证完整模型有效性达 95.2%。

## 背景与动机
B-rep 生成是 CAD 基础任务，但直接合成高保真且结构有效的 B-rep 仍是重大挑战。现有深度生成方法有两类根本脆弱性：
1. **表示脆弱性（representation brittleness）**：早期方法用 padding 处理可变数量图元，引入统计噪声、不稳定训练、扩展性差；近期方法虽引入拓扑先验，但编码策略对生成任务非最优（如跨多跳传播信息）；
2. **生成脆弱性（generation brittleness）**：级联方法顺序误差传播 + 不可微的有效性强制导致训练推理失配——B-rep 连续-离散混合与严格有效性规则，微小错误就级联使整个模型无效。

HiFi-BRep 想同时解决这两类脆弱性，实现鲁棒的高保真 B-rep 生成。

## 核心问题
如何构建无噪声、无污染的高保真 B-rep 潜在表示？如何单阶段并行生成几何与拓扑、把有效性约束做成可微目标以避免级联误差与训练推理失配？

## 方法详解

### 整体框架（图 1）
输入数据（类别标签/点云/图像等条件）→ 条件编码器 → 潜在扩散 → HiFi 潜在 z → HiFi 解码器并行解码面/边-面拓扑/边 → 输出模型。

### 关键设计
1. **拓扑感知编码器（解决表示脆弱性）**：
   - 用**可学习 query** 消除 padding（不再填充噪声）；
   - 用**拓扑引导注意力**防止特征污染（避免多跳传播的信息混杂）；
   - 构建高保真潜在表示。
2. **单阶段并行解码（解决生成脆弱性）**：
   - 并行联合预测几何与拓扑（面、边-面拓扑、边），而非级联；
   - 把核心**流形约束嵌入为可微学习目标**——避免不可微有效性导致训练推理失配。
3. **几何-拓扑互导**：统一表示让几何与拓扑相互引导，同时避免级联误差。
4. **多条件支持**：无条件 + 类别标签/点云/图像条件生成。
5. **高效推理**：3.83s（vs BRepGen 8.09s），后处理仅 0.53s。

### 训练/推理
在 DeepCAD/ABC 上训练；推理时潜在扩散 → 单阶段解码 → 输出（少量后处理）。

## 实验关键数据

**生成质量（COV↑/MMD-CD↓/JSD↓/Compilability↑/Valid↑）**

| 数据集 | 方法 | COV↑ | MMD-CD↓ | JSD↓ | Novel↑ | Compilability%↑ | Valid%↑ |
|---|---|---|---|---|---|---|---|
| DeepCAD | DeepCAD | 76.67 | 1.09 | 0.77 | 93.80 | 88.46 | 68.20 |
| DeepCAD | BRepGen | 47.03 | 1.51 | 3.12 | 99.72 | 20.91 | 20.76 |
| DeepCAD | BRepDiff | 45.03 | 1.32 | 2.39 | 99.27 | 63.69 | 63.69 |
| DeepCAD | DTGBrepGen | 73.50 | 1.06 | 0.98 | 99.79 | 92.48 | 43.20 |
| DeepCAD | **HiFi-BRep** | 70.40 | **1.05** | 1.72 | 99.81 | 90.38 | **72.20** |
| ABC | DTGBrepGen | 70.63 | 1.30 | 1.55 | 99.73 | 50.55 | 24.88 |
| ABC | **HiFi-BRep** | 57.93 | 1.45 | 1.81 | 99.73 | 35.61 | **32.66** |

**消融（Full vs 去组件）**

| 变体 | Face Acc%↑ | Edge Acc%↑ | Adj Acc%↑ | Valid%↑ |
|---|---|---|---|---|
| **HiFi-BRep (full)** | **100.0** | **99.5** | **97.5** | **95.2** |
| w/o Topo-Mask (encoder) | 99.3 | 98.7 | 92.7 | 89.5 |
| w/o two-peak | 99.3 | 98.5 | 90.4 | 87.2 |
| w/o one-stage decoding (geom→adj) | 98.6 | 98.2 | 73.2 | 69.3 |

> 去掉单阶段解码后 Valid 从 95.2% 崩到 69.3%——单阶段并行 + 可微约束是关键。

**效率（总时间/后处理，秒）**

| 方法 | BRepGen | BrepDiff | DTGBrepGen | HiFi-BRep |
|---|---|---|---|---|
| Total/Post | 8.09/0.32 | 26.28/23.07 | 23.55/12.83 | **3.83/0.53** |

### 要点
- Valid 72.2%（DeepCAD）/32.66%（ABC）领先，消融完整版 Valid 95.2%。
- 可编译率 90.38%，几何-拓扑一致性强。
- 推理最快：3.83s（后处理仅 0.53s），BRepGen 8.09s。
- 单阶段解码消融最关键（Valid 95.2→69.3）。

## 亮点 / 我学到了什么
- **"脆弱性"的系统诊断**：把现有方法问题归纳为表示脆弱性 + 生成脆弱性——清晰的诊断指导了针对性的解决方案，比笼统改进更有说服力。
- **可学习 query 消除 padding**：用 query 替代填充，从源头消除噪声——"不要填充，直接学"的原则很实用。
- **可微有效性约束是关键创新**：把流形约束做成可微目标（而非后处理修补），解决训练推理失配——让"有效性"进入训练信号，而不是事后补救。
- **单阶段并行解码**：几何与拓扑并行预测、相互引导，避免级联误差——消融证明这是有效性的最大来源。

## 局限与展望
- COV 70.40 略低于 DeepCAD 76.67/DTGBrepGen 73.50——分布覆盖非最优。
- JSD 1.72 高于 DTGBrepGen 0.98——分布拟合有提升空间。
- ABC 数据集上表现下降（Valid 32.66%、COV 57.93%），泛化有挑战。
- 高保真表示的代价是某些分布指标略逊。

## 与相关工作的对比
- **vs DTGBrepGen**：Valid 72.2 vs 43.2、推理快 6 倍，但 COV 略低。
- **vs BRepGen/BrepDiff**：Valid 与可编译率大幅领先，速度快。
- **vs BR-DF（100% 有效）**：HiFi-BRep Valid 72.2%，但输出原生高保真 B-rep（BR-DF 是 faceted）。
- **vs HoLa（整体表示）**：同为整体潜在，HiFi-BRep 强调可微约束与鲁棒性。

## 与我的研究方向的关联
- **可微有效性约束 → 结构可行性训练**：我把"FEA 结构可行性"作为可微/可优化目标融入生成（而非后处理），与 HiFi-BRep 把流形约束嵌入训练的思路一致——这是解决"生成→仿真"失配的关键方法。
- **可编译率 90.38% → 可网格化**：高可编译率意味着生成的 B-rep 大多能被 CAD 内核执行——对我的 fTetWild 网格化链路是重要前提。
- **高保真表示 → 家具几何精度**：家具结构对几何精度敏感（应力集中），HiFi-BRep 的高保真潜在 + 可微约束有助于生成精确家具模型。
- **推理 3.83s → 迭代设计**：较快推理支持设计迭代；条件生成（点云/图像）可用于"从参考家具生成结构"。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 拓扑感知高保真编码 + 单阶段并行解码 + 可微流形约束
- 实验充分度: ⭐⭐⭐⭐⭐ 质量 + 消融 + 效率 + 多条件
- 写作质量: ⭐⭐⭐⭐ CVPR 标准，脆弱性诊断清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 可微有效性约束 + 可网格化率 + 高保真，直击我的生成-仿真链路

## 相关论文
- [\[arXiv 2025\] DTGBrepGen: Decoupling Topology and Geometry](../others/dtgbrepgen_a_novel_b_rep_generative_model_through_decoupling_topology.md)
- [\[TOG 2025\] HoLa: B-Rep Generation using Holistic Latent Representation](../others/hola_b_rep_generation_using_a_holistic_latent_representation.md)
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../others/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[arXiv 2025\] BR-DF: B-Rep Distance Functions](../others/b_rep_distance_functions_br_df_how_to_represent_a_b_rep_model_by.md)
