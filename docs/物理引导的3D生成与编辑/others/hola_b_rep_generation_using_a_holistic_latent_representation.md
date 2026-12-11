---
title: >-
  [论文解读] HoLa: 基于整体潜在表示的 B-Rep 生成
description: >-
  [TOG 2025][B-Rep生成][整体表示] 针对 B-Rep 异质图元（面/边/顶点）统一表示缺失的难题，提出整体潜在表示(holistic latent)——把 B-Rep 编码为单一连续潜在向量，用神经求交模块统一学习几何与拓扑，避免 SolidGen 的逐步指针选择；成功率 82.68%(DeepCAD) vs BRepGen 47.74%，MMD/JSD 全面更优，还能从点云重建 B-Rep（几何/拓扑指标超 HPNet/SEDNet）。
tags:
  - "ACM TOG 2025"
  - "物理引导的3D生成与编辑"
  - "TOG 2025"
  - "B-Rep生成"
  - "整体潜在表示"
  - "神经求交"
  - "异质图元"
  - "HoLa"
  - "点云重建"
  - "统一表示"
---
# HoLa: B-Rep Generation using a Holistic Latent Representation

**会议**: ACM TOG 2025 (ACM Transactions on Graphics)
**arXiv**: 原文未提供编号（TOG 2025）
**代码**: 论文摘要未明确给出
**领域**: B-Rep 生成 / 统一表示 / CAD
**关键词**: HoLa, 整体潜在表示, holistic latent, 神经求交, 异质图元, B-Rep 生成, 点云重建, 统一几何拓扑

## 一句话总结
提出 HoLa——针对 B-Rep 异质图元（面/曲线/顶点）缺乏统一表示、导致生成模型需多步管线（SolidGen 逐步指针选择、BRepGen 拓扑与几何分离）的难题，把 B-Rep 编码为**单一连续整体潜在向量（holistic latent）**，用神经求交模块统一学习几何与拓扑；在 DeepCAD 上成功率 82.68%（BRepGen 47.74%、DeepCAD 50.82%），Val/LFD/Cov/MMD/JSD 全面更优；还可用于点云到 B-Rep 重建，几何/拓扑指标超越 HPNet/SEDNet + Point2CAD。

## 背景与动机
B-Rep 由异质图元（曲面、曲线、顶点）及其拓扑关系构成，缺统一表示制约了生成模型。现有方法：
- **同构图方法**（UV-Net、BRep-Net）：把曲面当节点，仅限面/体级任务，缺边环/顶点细节；
- **异质图方法**（AutoMate 等）：编码不同图元类型与跨类拓扑，能捕捉装配关系，但多样几何类型与拓扑连接给下游生成带来巨大挑战；
- **生成方法**：SolidGen 按顶点→曲线→面迭代生成，用指针网络选子集构成高阶图元（难训练）；BRepGen 先生成面（拓扑无关）再条件生成曲线，拓扑隐式编码且与几何学习分离——都缺统一表示。

HoLa 想用统一的整体潜在表示同时建模几何与拓扑，简化生成管线。

## 核心问题
如何为异质的 B-Rep 图元构建统一表示，把几何与拓扑一起学习？如何用这种表示做高质量 B-Rep 生成与点云重建，克服多步管线的训练困难？

## 方法详解

### 整体框架（图 1 概念）
HoLa 把 B-Rep 编码为整体潜在向量：顶点、曲线、曲面 latent vectors 被统一整合为 holistic latent vectors（对比以往模型的分离表示）。用神经求交模块（neural intersection module）统一学习几何与拓扑——相比 SolidGen 的"选子集构成高阶图元"，神经求交更易训练。

### 关键设计
1. **整体潜在表示（holistic latent，核心）**：把 B-Rep 的所有异质图元及其关系编码为单一连续潜在向量——统一表示几何与拓扑，避免分离学习的不一致。
2. **神经求交模块**：用学习的求交机制统一建模图元间的拓扑连接（如曲线相交成顶点），替代困难的子集选择（指针网络）——更易训练、更精确。
3. **统一几何-拓扑学习**：不像 BRepGen 那样先几何后拓扑，HoLa 在一个表示里联合学习——拓扑隐式编码于整体 latent。
4. **双重应用**：既做 B-Rep 无条件生成，也做点云到 B-Rep 重建——统一表示的通用性体现。

### 训练策略
在 DeepCAD/ABC 数据集上训练生成；点云重建在相关 benchmark 上评估。

## 实验关键数据

**无条件生成（DeepCAD / ABC）**

| 数据集 | 方法 | Val↑ | LFD↑ | Cov↑ | MMD↓ | JSD↓ | CC↑ | MC↑ |
|---|---|---|---|---|---|---|---|---|
| DeepCAD | DeepCAD | 50.82% | 1588 | 69.27% | 0.01249 | 0.01159 | 13.53 | 0.62 |
| DeepCAD | BRepGen | 47.74% | 1128 | 70.61% | 0.01119 | 0.00639 | 11.23 | 1.24 |
| DeepCAD | **Ours** | **82.68%** | 1408 | **78.87%** | **0.01069** | **0.00536** | **14.22** | **2.07** |
| ABC | BRepGen | 32.68% | 1570 | 67.35% | 0.01120 | 0.00982 | 13.14 | 1.77 |
| ABC | **Ours** | **60.46%** | 1964 | **73.83%** | **0.01098** | **0.00694** | **19.78** | **2.93** |

> 成功率 Val：DeepCAD 82.68% vs BRepGen 47.74%（+35 点），ABC 60.46% vs 32.68%（+28 点）——整体表示大幅提升有效性。

**点云到 B-Rep 重建（节选）**

| 方法 | Chamfer Vertex↓ | Chamfer Edge↓ | Chamfer Face↓ | Geo Vertex↑ | Geo Edge↑ | Topo FE↑ | Topo EV↑ | Val↑ |
|---|---|---|---|---|---|---|---|---|
| HPNet+P2C | 0.1676 | 0.0146 | 0.0031 | 0.72 | 0.78 | 0.75 | 0.64 | / |
| SEDNet+P2C | 0.1534 | 0.0082 | 0.0024 | 0.74 | 0.78 | 0.73 | 0.63 | / |
| Ours32 | **0.0091** | **0.0015** | **0.0007** | **0.95** | **0.95** | **0.93** | **0.93** | **98.62%** |

> HoLa 在点云重建的几何/拓扑指标上大幅超越 HPNet/SEDNet + Point2CAD。

**消融（Base vs 各改动）**：Base Val 相关几何指标 0.86/0.90/0.94；+w/o normal 恶化到 0.75/0.78/0.83，+w/ sparsify 恶化到 0.72/0.74/0.80——法线信息与数据预处理很关键。

### 要点
- 成功率质变：82.68% vs 47.74%，整体表示 + 神经求交显著提升有效率。
- 分布质量更优：MMD 0.01069、JSD 0.00536 全面最低。
- 点云重建 SOTA：Chamfer Vertex 0.0091 vs HPNet 0.1676，拓扑指标 0.93 vs 0.75。
- 统一表示通用于生成与重建两任务。

## 亮点 / 我学到了什么
- **"统一表示"胜过"分而治之"**：SolidGen 逐步生成、BRepGen 几何拓扑分离，HoLa 用单一 holistic latent 统一——表明对异质复杂数据，找到统一表示往往比设计复杂管线更有效。
- **神经求交模块替代指针选择**：把"选哪些曲线构成面"的离散选择问题，变成连续的神经求交——更易训练、更精确，是表示创新带来的算法简化。
- **有效性（Val）的巨大提升**：82.68% vs 47.74%，说明统一表示大幅减少无效 B-Rep——对工程可用性意义重大。
- **一表示两用（生成+重建）**：统一表示的通用性让同一套方法覆盖生成与点云重建——好表示的红利。

## 局限与展望
- 整体 latent 的可解释性弱于显式层次结构（如 BrepGen 的树）——编辑/控制可能不便。
- 对极复杂拓扑（大型装配）的整体编码能力未充分验证。
- LFD 指标（1408）略逊 BRepGen（1128），在某种分布距离上并非最优。
- 点云重建依赖法线等输入预处理（消融显示 w/o normal 明显下降）。

## 与相关工作的对比
- **vs SolidGen（逐步指针）**：HoLa 用神经求交替代子集选择，更易训练、成功率更高。
- **vs BRepGen（拓扑分离）**：HoLa 统一表示，Val 82.68% vs 47.74%、JSD 0.00536 vs 0.00639。
- **vs DeepCAD（序列）**：Val 82.68% vs 50.82%，直接 B-Rep 生成有效性更高。
- **vs HPNet/SEDNet+P2C（点云重建）**：几何/拓扑指标全面大幅领先。

## 与我的研究方向的关联
- **高有效率 B-Rep → 可网格化**：Val 82.68% 意味着 8 成以上生成结果是可直接用于 CAD/网格化的有效实体——对我的 fTetWild 网格化链路至关重要，减少无效样本。
- **统一表示对接我的数据结构设计**：我处理 DSO-V2 家具 CAD 时，也在寻找统一的几何-结构表示——HoLa 的 holistic latent 提供"用一个连续向量统一异质结构"的思路。
- **点云→B-Rep 重建**：我有 8 视角家具数据，若需从点云/多视图重建可仿真 CAD，HoLa 的重建能力（拓扑 0.93）直接相关。
- **法线信息的重要性**：消融显示法线对重建质量关键——与我统一 8 视角时关注法线一致性呼应。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个整体潜在表示统一 B-Rep 几何与拓扑 + 神经求交
- 实验充分度: ⭐⭐⭐⭐⭐ 生成 + 重建 + 消融 + 多基线，指标全面
- 写作质量: ⭐⭐⭐⭐ TOG 标准
- 对我的价值: ⭐⭐⭐⭐⭐ 高有效率 B-Rep + 点云重建 + 统一表示，直击我的可网格化与数据表示需求

## 相关论文
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[TMLR 2023\] SolidGen: Direct B-rep Synthesis](solidgen_an_autoregressive_model_for_direct_b_rep_synthesis.md)
- [\[SIGGRAPH 2026\] B-repLer: Language-guided Editing of CAD Models](../SIGGRAPH/b_repler_language_guided_editing_of_cad_models.md)
- [\[CVPR 2019\] ABC: A Big CAD Model Dataset](../CVPR/abc_a_big_cad_model_dataset_for_geometric_deep_learning.md)
