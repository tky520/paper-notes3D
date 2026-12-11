---
title: >-
  [论文解读] AutoBrep: 统一拓扑与几何的自回归 B-Rep 生成
description: >-
  [SIGGRAPH Asia 2025][统一token化][Autodesk] 用单一自回归 Transformer 按面邻接图的广度优先逆序逐步生成 B-Rep：统一 token 化方案把几何图元编码为潜在几何 token、拓扑关系编码为特殊引用 token，几何与拓扑统一为离散序列用 next-token prediction 生成；COV 71.49、JSD 0.97、Valid 70.8%、推理 0.46s 全面超 BRepGen/HoLa/DTGBrepGen，且原生支持 B-Rep 自动补全（保证条件面几何精确保留）。
tags:
  - "SIGGRAPH Asia 2025"
  - "物理引导的3D生成与编辑"
  - "B-Rep生成"
  - "统一token化"
  - "自回归"
  - "Autodesk"
  - "广度优先"
  - "自动补全"
  - "FSQ"
---
# AutoBrep: Autoregressive B-Rep Generation with Unified Topology and Geometry

**会议**: SIGGRAPH Asia 2025 (SA Conference Papers '25)
**arXiv**: 原文未提供编号（DOI 10.1145/3757377.3763814）
**代码**: [github.com/AutodeskAllLab/AutoBrep](https://github.com/AutodeskAllLab/AutoBrep)
**领域**: B-Rep 生成 / 统一 token 化 / 自回归
**关键词**: AutoBrep, 统一 token 化, 自回归 B-Rep, 广度优先逆序, 拓扑引用 token, FSQ, B-Rep 自动补全, Autodesk

## 一句话总结
Autodesk 提出 AutoBrep——用**单一自回归 Transformer** 按 B-Rep 面邻接图的广度优先逆序（breadth-first reversal）逐步生成几何与拓扑：核心是统一 token 化方案，把几何图元（曲面/曲线）编码为潜在几何 token、结构关系编码为特殊拓扑引用 token，几何与拓扑统一为离散 token 序列用 next-token prediction 生成；COV 71.49%、JSD 0.97、Valid 70.8%、推理仅 0.46s，全面超越 BRepGen/HoLa/DTGBrepGen，且统一 token 化原生支持 B-Rep 自动补全（保证输出精确保留条件面几何）。

## 背景与动机
B-Rep 是 CAD 定义实体模型的标准数据结构。尽管近期有进展，端到端直接生成几何精确、拓扑水密的 B-Rep 仍具挑战。现有方法（SolidGen 逐步指针、BRepGen 树扩散、DTGBrepGen 解耦）多用多阶段/多组件架构，复杂且难以统一。

AutoBrep 想用一个统一 token 化 + 单一自回归 Transformer，像 GPT 生成文本一样生成 B-Rep——简化架构并支持自动补全等编辑能力。

## 核心问题
如何把几何与拓扑统一编码为离散 token 序列，用单一自回归模型生成高质量 B-Rep？如何让序列顺序自然反映 B-Rep 结构并支持自动补全？

## 方法详解

### 整体框架
单一自回归 Transformer，按 B-Rep 面邻接图的**广度优先逆序**逐步生成——推理时逐步生成相邻面、边及其拓扑结构。

### 关键设计
1. **统一 token 化（核心）**：
   - 几何图元（曲面/曲线）→ 潜在几何 token（latent geometry tokens）；
   - 结构关系 → 特殊拓扑引用 token（topological reference tokens）；
   - 几何与拓扑统一为离散序列，可用 next-token prediction 生成。
2. **广度优先逆序序列**：序列顺序自然遵循面邻接图的 BFS 逆序——逐步生成相邻面/边，结构清晰、利于补全。
3. **FSQ 量化（Finite Scalar Quantization）**：几何 codebook 用 FSQ，RMSE 0.075、usage 100%（优于 VQ/VQ-restart）——更精确、无 codebook collapse。
4. **自动补全（原生支持）**：统一 token 化使模型天然支持 B-Rep autocompletion，保证输出几何精确保留条件面——用户可控 CAD 生成。
5. **高效推理**：0.46s（快于 BRepGen 1.25s、HoLa 1.68s）。

### 训练/推理
在 B-Rep 数据上做统一 token 化 + 自回归 next-token 训练；推理时按 BFS 逆序生成。

## 实验关键数据

**B-Rep 生成质量（COV↑/MMD↓/JSD↓/Valid↑/Time↓）**

| 方法 | COV%↑ | MMD↓ | JSD↓ | Novel%↑ | Unique%↑ | Valid%↑ | Time↓ |
|---|---|---|---|---|---|---|---|
| DTGBrepGen* | 59.39 | 1.60 | 1.47 | - | - | 64.3 | 0.69 |
| BRepGen | 67.41 | 1.91 | 3.50 | 99.7 | 94.5 | 46.6 | 1.25 |
| HoLa | 67.80 | 1.62 | 2.86 | 99.8 | 95.3 | 54.8 | 1.68 |
| AutoBrep coord | 66.28 | 1.53 | 1.61 | 99.9 | 95.8 | 63.6 | 0.49 |
| AutoBrep global | 68.09 | 1.58 | 1.03 | 99.7 | 94.5 | 65.3 | 0.48 |
| **AutoBrep** | **71.49** | **1.45** | **0.97** | 99.8 | 93.7 | **70.8** | **0.46** |

**量化方案对比（Face/Edge Codebook）**

| 方法 | Face RMSE↓ | Face Usage↑ | Edge RMSE↓ | Edge Usage↑ |
|---|---|---|---|---|
| VQ | 0.473 | 99.9% | 0.339 | 98.5% |
| VQ-restart | 0.338 | 100% | 0.286 | 99.3% |
| **FSQ** | **0.075** | **100%** | **0.154** | **100%** |

> FSQ 的 RMSE 远低于 VQ（0.075 vs 0.473），量化更精确。

### 要点
- COV 71.49、JSD 0.97、Valid 70.8%，全面超越所有基线。
- 推理 0.46s，最快。
- FSQ 量化精度质变（RMSE 0.075 vs VQ 0.473）。
- 原生支持自动补全——统一 token 化的独特优势。

## 亮点 / 我学到了什么
- **统一 token 化 =  GPT 式生成 B-Rep**：把几何与拓扑统一为 token 序列，让成熟的 Transformer next-token 范式直接用于 B-Rep——"找到对的表示，就能复用最强架构"。
- **BFS 逆序序列的巧思**：序列顺序自然反映面邻接结构，既利于生成也天然支持"从部分面补全其余"——序列设计承载了结构信息。
- **FSQ 优于 VQ**：有限标量量化更简单、更精确、无 codebook collapse——量化方法的选择对重建质量影响巨大。
- **单一模型 + 自动补全**：不像多阶段方法难以编辑，统一模型原生支持条件补全——简洁架构带来编辑能力。

## 局限与展望
- Valid 70.8% 仍有提升空间（低于 BR-DF 100%、BrepARG 87.6%）。
- 自回归序列较长，极复杂模型推理仍受限（虽 0.46s 平均快）。
- FSQ 量化仍可能有细微几何损失（虽 RMSE 很低）。
- 局部几何控制的精确性（尺寸/公差）未充分验证。

## 与相关工作的对比
- **vs BRepGen（树扩散）**：COV 71.49 vs 67.41、JSD 0.97 vs 3.50、Valid 70.8 vs 46.6，且快 3 倍。
- **vs HoLa（整体潜在）**：全指标领先。
- **vs DTGBrepGen（解耦）**：COV/MMD/JSD/Valid 全面领先。
- **vs BrepGPT（同为自回归+VQ-VAE）**：AutoBrep 用 FSQ + BFS 序列 + 统一 token，支持自动补全。

## 与我的研究方向的关联
- **B-Rep 自动补全 → 家具局部设计**：AutoBrep 的补全能力（从部分面补全其余）可用于家具"给定桌面、自动生成支撑结构"——对接我的家具结构设计与迭代优化场景。
- **统一 token 表示 → 家具数据结构**：把几何+拓扑统一为 token 序列，对我处理 DSO-V2 家具 CAD 数据有借鉴——统一表示简化 pipeline。
- **FSQ 量化方案**：我若用 VQ-VAE 类方法编码家具几何，FSQ 优于 VQ 的实证（RMSE 0.075 vs 0.473）值得采用。
- **Valid 率与可网格化**：70.8% 有效率提醒我在接入 FEA 前仍需筛选；但推理快（0.46s）利于大规模候选生成再筛选。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 统一 token 化 + BFS 逆序自回归 B-Rep 生成 + 原生补全
- 实验充分度: ⭐⭐⭐⭐⭐ 多基线 + 量化消融 + 效率对比 + 补全展示
- 写作质量: ⭐⭐⭐⭐ SIGGRAPH Asia 标准
- 对我的价值: ⭐⭐⭐⭐⭐ 自动补全 + 统一表示 + FSQ，直击我的家具设计与数据表示需求

## 相关论文
- [\[TOG 2025\] BrepGPT: Autoregressive B-rep Generation with Voronoi Half-Patch](../others/brepgpt_autoregressive_b_rep_generation_with_voronoi_half_patch.md)
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../others/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[TOG 2025\] HoLa: B-Rep Generation using Holistic Latent Representation](../others/hola_b_rep_generation_using_a_holistic_latent_representation.md)
- [\[SIGGRAPH 2025\] BrepDiff: Single-Stage B-rep Diffusion Model](brepdiff_single_stage_b_rep_diffusion_model.md)
