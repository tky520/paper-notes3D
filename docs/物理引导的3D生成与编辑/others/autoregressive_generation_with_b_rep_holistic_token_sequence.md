---
title: >-
  [论文解读] BrepARG: 基于 B-Rep 整体 Token 序列表示的自回归生成
description: >-
  [arXiv 2026][整体token序列][西工大/NUS] 首个把 B-rep 几何与拓扑编码为整体 token 序列、用自回归架构生成的方法 BrepARG：3 类 token（几何 token+VQ-VAE、位置 token+均匀标量量化、面索引 token 表拓扑），层级化构建序列后用 decoder-only Transformer next-token 预测；DeepCAD COV 75.45/MMD 0.89/Valid 87.60% 全面 SOTA，推理仅 1.5s（BRepGen 8.4s），验证整体 token 序列表示的可行性。
tags:
  - "arXiv 2026"
  - "物理引导的3D生成与编辑"
  - "B-rep生成"
  - "整体token序列"
  - "自回归"
  - "VQ-VAE"
  - "西工大"
  - "面索引token"
  - "高效推理"
---
# AutoRegressive Generation with B-rep Holistic Token Sequence Representation (BrepARG)

**会议**: arXiv 2026 (arXiv:2601.16771v2)
**arXiv**: [2601.16771](https://arxiv.org/abs/2601.16771)
**代码**: [github.com/123qiang06/BrepARG](https://github.com/123qiang06/BrepARG)
**领域**: B-rep 生成 / 整体 token 表示 / 自回归
**关键词**: BrepARG, 整体 token 序列, 自回归 B-rep, 几何 token, 位置 token, 面索引 token, VQ-VAE, 均匀标量量化

## 一句话总结
西北工业大学与 NUS 提出 BrepARG——**首个**把 B-rep 几何与拓扑编码为**整体 token 序列**、用自回归架构生成的方法：3 类 token（几何 token 由 VQ-VAE 编码 UV 采样、位置 token 由均匀标量量化编码包围盒、面索引 token 显式表拓扑），层级化构建序列（几何块→块排序→整体序列）后用 decoder-only Transformer + causal masking 做 next-token prediction；DeepCAD 上 COV 75.45%、MMD 0.89、Valid 87.60% 全面 SOTA，推理仅 1.5s（BRepGen 8.4s），验证了整体 token 序列表示 B-rep 的可行性。

## 背景与动机
现有 B-rep 表示与生成方法依赖图表示，把几何与拓扑通过解耦计算管道分离，无法显示用序列生成框架（如性能卓越的 Transformer）。现有方法的不足：
- 分阶段学习（分别建模几何与拓扑）或多组件架构 → 表示碎片化、模型复杂；
- 图形式约束了需要序列输入的高效 Transformer 架构；
- 多阶段限制模型捕捉 B-rep 固有的异质性与相互依赖。

BrepARG 想把 B-rep 的完整几何与拓扑编码为**单一 token 序列**，直接自回归建模——像 GPT 生成文本一样生成 B-rep。

## 核心问题
如何把异质的 B-rep（参数化面/边/顶点 + 层级拓扑依赖）完整编码为单一 token 序列？如何用自回归 Transformer 在此序列上生成高质量 B-rep？

## 方法详解

### 整体框架（图 1）
B-rep → 整体 token 化 + 序列构建 → 自回归模型 next-token 预测 → 预测 token 序列 → detokenize → 生成 B-rep。

### 关键设计
1. **3 类 token（整体 token 化）**：
   - **Geometry token**：面/边 UV 采样后，用 VQ-VAE 编码的 latent 经最近邻映射到 codebook 索引；
   - **Position token**：3D 位置（包围盒）用新设计的均匀标量量化算法编码；
   - **Face index token**：显式表示拓扑（共享面索引）。
2. **层级化序列构建**：先用 3 类 token 构建几何块（geometry blocks，即面和边），再对几何块排序，最后组装成整个 B-rep 的整体序列表示。
3. **自回归模型**：decoder-only Transformer + causal masking，学习整体 token 序列的分布（next-token prediction）。
4. **序列顺序消融**：对比 RAND/ZYX/DEG-A/SS/BFS 等排序，"Ours"排序最优（Valid 87.60%）——序列顺序影响生成质量。
5. **高效推理**：1.5s（vs BRepGen 8.4s、DTGBrepGen 3.6s），训练 1.2 天（vs BRepGen 7.5 天）。

### 训练/推理
VQ-VAE 学几何 token；均匀标量量化编码位置；Transformer 自回归训练；推理时生成 token 序列 → detokenize。

## 实验关键数据

**B-rep 生成质量（DeepCAD）**

| 方法 | COV↑ | MMD↓ | JSD↓ | Novel↑ | Unique↑ | Valid↑ |
|---|---|---|---|---|---|---|
| DeepCAD | 70.81 | 1.31 | 1.79 | 93.80 | 89.79 | 58.10 |
| BRepGen | 72.38 | 1.13 | 1.29 | 99.72 | 99.18 | 68.23 |
| DTGBrepGen | 74.52 | 1.07 | 1.02 | 99.79 | 98.94 | 79.80 |
| BRepDiff | 69.73 | 0.93 | 1.34 | 99.76 | 99.40 | 62.83 |
| **BrepARG** | **75.45** | **0.89** | 1.02 | **99.82** | **99.80** | **87.60** |

**ABC 数据集**：BrepARG COV 70.10/MMD 1.405/Valid 67.54%，超 DTGBrepGen（66.07/1.456/57.59）。

**效率对比**

| 方法 | 训练时间 | 训练 GPU | 推理时间 | 推理 GPU |
|---|---|---|---|---|
| BRepGen | 7.5 天 | H20×4 | 8.4s | 4090×1 |
| DTGBrepGen | 3.0 天 | H20×4 | 3.6s | 4090×1 |
| BRepDiff | 1.8 天 | H20×4 | 8.3s | 4090×1 |
| **BrepARG** | **1.2 天** | H20×4 | **1.5s** | 4090×1 |

**序列顺序消融**：Ours 排序 Valid 87.60% > BFS 85.94% > ZYX 83.12% > RAND 67.92%——序列顺序显著影响有效性。

**温度 p 消融**：p=0.9 时 COV 75.45/Valid 87.60（平衡）；p 降低 Valid 升到 90.25% 但 COV 降到 63.50。

### 要点
- 全面 SOTA：COV 75.45、MMD 0.89、Valid 87.60%，超 DTGBrepGen/BRepGen/BRepDiff。
- 效率极高：推理 1.5s（最快）、训练 1.2 天（最短）。
- Novel/Unique 99.82/99.80，多样性与新颖性最高。
- 序列顺序设计关键（87.60% vs RAND 67.92%）。

## 亮点 / 我学到了什么
- **"整体 token 序列"的可行性验证**：首次证明 B-rep 这种异质结构可以用单一 token 序列 + 自回归生成——打开了 GPT 范式用于 CAD 的大门，是表示统一的重要突破。
- **3 类 token 的职责分离**：几何（VQ-VAE）、位置（标量量化）、拓扑（面索引）各有专门编码——统一序列内部的模块化设计。
- **序列顺序也是设计维度**：不同排序导致 Valid 从 67.92% 到 87.60%——序列表示中"顺序"承载结构信息，需精心设计。
- **高效性来自架构简洁**：整体序列 + decoder-only Transformer，训练/推理都最快——简洁架构的效率红利。

## 局限与展望
- Valid 87.60% 仍未达 100%（BR-DF），复杂拓扑仍会失败。
- VQ-VAE 量化可能损失精细几何（codebook size 影响 Valid）。
- 面索引 token 对极复杂拓扑（多面共享）的表达能力未充分验证。
- 整体序列长度随模型复杂度增长，极大型 B-rep 的扩展性待验证。

## 与相关工作的对比
- **vs DTGBrepGen（解耦）**：COV/MMD/Valid 全面超越，且训练推理更快。
- **vs BRepGen**：COV 75.45 vs 72.38、Valid 87.60 vs 68.23、推理快 5.6 倍。
- **vs AutoBrep（同为统一 token 自回归）**：BrepARG 用 3 类 token + 均匀量化，AutoBrep 用 FSQ——不同量化与序列构建策略。
- **vs BrepGPT（VHP + VQ-VAE）**：BrepARG 强调"整体 token 序列"，BrepGPT 用 Voronoi Half-Patch 单元。

## 与我的研究方向的关联
- **高 Valid + 快推理 → 家具大规模候选生成**：Valid 87.60% + 推理 1.5s，适合我大规模生成家具候选再做 FEA 筛选——快速产出多样候选，用结构仿真打分选优。
- **整体 token 序列 → 家具数据统一表示**：3 类 token 的模块化编码（几何/位置/拓扑）对我设计 DSO-V2 家具数据表示有借鉴——统一序列便于 Transformer 处理。
- **序列顺序 → 结构先验**：序列顺序影响 Valid（87.60% vs 67.92%），提醒我在编码家具结构时，部件顺序应反映结构依赖（如先主体后附件）。
- **推理效率 → 本地部署**：1.5s 推理 + 1.2 天训练，适合我本地逐步调试验证的工作方式。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个整体 token 序列表示 + 自回归 B-rep 生成
- 实验充分度: ⭐⭐⭐⭐⭐ 多数据集 + 序列顺序消融 + 温度消融 + 效率对比
- 写作质量: ⭐⭐⭐⭐ arXiv 论文，表示设计清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 高 Valid + 快推理 + 统一表示，契合我的家具候选生成与数据 pipeline

## 相关论文
- [\[SIGGRAPH Asia 2025\] AutoBrep: Autoregressive B-Rep Generation](../SIGGRAPH/autobrep_autoregressive_b_rep_generation_with_unified_topology_and.md)
- [\[TOG 2025\] BrepGPT: Autoregressive B-rep Generation with Voronoi Half-Patch](brepgpt_autoregressive_b_rep_generation_with_voronoi_half_patch.md)
- [\[arXiv 2025\] DTGBrepGen: Decoupling Topology and Geometry](dtgbrepgen_a_novel_b_rep_generative_model_through_decoupling_topology.md)
- [\[ICLR 2026\] CAD-Tokenizer: Modality-Specific Tokenization](../ICLR/cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)
