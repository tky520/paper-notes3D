---
title: >-
  [论文解读] BrepGPT: 基于 Voronoi 半面片的 B-rep 自回归生成
description: >-
  [TOG 2025][单阶段自回归][中科院自动化所/KAUST] 针对 B-rep 级联多阶段网络的误差累积与低效，提出单阶段自回归框架 BrepGPT：核心创新 Voronoi Half-Patch(VHP) 把 B-rep 分解为统一局部单元（几何分配给最近半边并采样下一点），单一格式统一几何属性与拓扑关系；双 VQ-VAE 编码顶点拓扑与 VHP 为紧凑 token，decoder-only Transformer 自回归预测。DeepCAD COV 79.32/MMD 0.960/JSD 0.840 全面 SOTA，支持类别/点云/文本/图像条件及补全插值。
tags:
  - "arXiv 2025"
  - "3D生成与编辑"
  - "TOG 2025"
  - "B-rep生成"
  - "Voronoi Half-Patch"
  - "单阶段自回归"
  - "VQ-VAE"
  - "中科院自动化所"
  - "KAUST"
  - "统一表示"
---
# BrepGPT: Autoregressive B-rep Generation with Voronoi Half-Patch

**会议**: ACM TOG 2025 (ACM Trans. Graph. 44, 6, Article 226)
**arXiv**: [2511.22171](https://arxiv.org/abs/2511.22171)（DOI 10.1145/3763323）
**代码**: 论文摘要未明确给出
**领域**: B-rep 生成 / 自回归 / 统一表示
**关键词**: BrepGPT, Voronoi Half-Patch, VHP, 单阶段自回归, 双 VQ-VAE, decoder-only Transformer, 中科院自动化所, KAUST

## 一句话总结
中科院自动化所与 KAUST 提出 BrepGPT——针对 B-rep 几何与拓扑紧耦合导致现有方法依赖级联多阶段网络（误差累积、计算低效）的问题，提出**单阶段自回归框架**：核心创新 Voronoi Half-Patch（VHP）表示，把 B-rep 分解为统一局部单元（把几何分配给最近的半边并采样其下一点），在单一格式中统一几何属性与拓扑关系（无需多结构层级的不同编码）；用双 VQ-VAE 把顶点拓扑与 VHP 编码为紧凑的顶点级 token，decoder-only Transformer 自回归预测并解码为完整 B-rep。DeepCAD 上 COV 79.32%、MMD 0.960、JSD 0.840 全面 SOTA，且支持类别/点云/文本/图像条件生成及补全、插值。

## 背景与动机
B-rep 是现代 CAD 的事实标准，但几何与拓扑元素的 intricate coupling 迫使现有生成方法依赖级联多阶段网络：SolidGen 按顶点→曲线→面逐步生成，BRepGen 先面后曲线再拓扑树——多阶段导致误差累积与计算低效。层级表示需要为不同结构级别设计多种不同编码，复杂且脆弱。

BrepGPT 想用单一统一的局部单元格式，把几何与拓扑放在一起，用单阶段自回归（GPT 式）生成，避免级联的误差累积。

## 核心问题
如何为 B-rep 设计统一局部单元表示，把几何属性与拓扑关系编码进单一格式？如何在此基础上用单阶段自回归 Transformer 高效生成高质量 B-rep？

## 方法详解

### 整体框架
1. **VHP 分解**：用 Voronoi Half-Patch 把 B-rep 分解为统一局部单元——把每个面的几何分配给参数空间中距离最近的半边（half-edge），并采样其下一个点；不同颜色表示参数空间中几何上最接近各自边界曲线的区域。
2. **双 VQ-VAE 编码**：一个 VQ-VAE 编码顶点拓扑，另一个编码 VHP，都转成顶点级的离散 token——更紧凑的序列编码。
3. **自回归生成**：decoder-only Transformer 自回归预测这些 token，再映射到顶点级特征并解码为完整 B-rep。

### 关键设计
1. **Voronoi Half-Patch（核心创新）**：把几何归属到最近半边 + 采样下一点，形成统一局部单元——不像层级表示需多编码，VHP 在单一格式统一几何与拓扑。
2. **双 VQ-VAE 紧凑编码**：顶点拓扑 + VHP 分别量化为 token，比坐标序列更紧凑，利于 GPT 式自回归。
3. **decoder-only Transformer**：GPT 架构，单阶段自回归预测，避免级联多阶段。
4. **统一格式的优势**：单一格式使几何属性与拓扑关系联合建模，减少误差累积。
5. **多条件与多应用**：支持类别标签、点云、文本描述、图像的条件生成，以及 B-rep 自动补全与插值。

### 训练策略
VQ-VAE 学习离散表示（codebook size 1024–8192，多 quantizer 提升重建到 99.99%）；Transformer 在 token 序列上自回归训练。

## 实验关键数据

**无条件生成（DeepCAD / ABC）**

| 数据集 | 方法 | COV↑% | MMD↓ | JSD↓ | Novel↑% | Unique↑% | Valid↑% |
|---|---|---|---|---|---|---|---|
| DeepCAD | DeepCAD | 65.46 | 1.294 | 1.670 | 89.8 | 89.1 | 72.6 |
| DeepCAD | BRepGen | 73.87 | 1.046 | 1.286 | 99.7 | 99.2 | 61.7 |
| DeepCAD | DTGBrepGen | 74.29 | 1.083 | 1.284 | 99.8 | 98.9 | 90.5 |
| DeepCAD | **BrepGPT** | **79.32** | **0.960** | **0.840** | 97.9 | 98.4 | 83.9 |
| ABC | BRepGen | 69.91 | 1.185 | 0.945 | 99.6 | 99.0 | 42.9 |
| ABC | **BrepGPT** | **73.19** | **1.130** | **0.933** | 98.2 | 98.5 | 59.0 |

**复杂模型（#vertices≥12/24）**：BrepGPT 在 COV/MMD/JSD 上仍领先，如 DeepCAD≥12 时 COV 75.87、MMD 1.160。

**VQ-VAE 重建（SAGE encoder，codebook 4096，4 quantizer）**：重建精度 99.99%（多 quantizer 从 1 个的 95.88% 提升到 4 个的 99.99%）。

**token 顺序消融（Vertex-based / Coordinate-first / Topology-first）**：Vertex-based COV 79.32/MMD 0.960/Valid 83.90，三种顺序差异不大。

### 要点
- COV 79.32%（DeepCAD）、MMD 0.960、JSD 0.840，全面超越 BRepGen/DTGBrepGen/DeepCAD。
- 单阶段自回归避免级联误差，复杂模型（多顶点）上优势保持。
- 多 quantizer 使 VQ-VAE 重建从 95.88% 提升到 99.99%——紧凑表示几乎无损。
- 支持多模态条件（类别/点云/文本/图像）+ 补全/插值，通用性强。

## 亮点 / 我学到了什么
- **"统一局部单元"消除层级复杂度**：VHP 用一个格式表达几何+拓扑，避免了为不同结构层设计不同编码——找到正确的"原子单元"是简化整个系统的关键。
- **单阶段 > 级联**：GPT 式自回归一次生成，避免 SolidGen/BRepGen 的多阶段误差累积——架构越简单，误差传播越少。
- **VQ-VAE 实现紧凑无损编码**：双 VQ-VAE + 多 quantizer 把 B-rep 压成 token 且重建 99.99%——"离散化 + GPT"的成功范式（类似 CAD-Tokenizer 的思路迁移到 B-rep）。
- **Voronoi 分配几何的巧思**：用"距离最近的半边"来组织几何，是一种自然的局部化策略——把全局复杂关系化为局部归属。

## 局限与展望
- 有效率 83.9%（DeepCAD）/59.0%（ABC），ABC 上仍偏低。
- Novel/Unique（97.9/98.4）略低于 BRepGen（99.7/99.2），多样性稍逊。
- VQ-VAE 量化可能损失极精细几何（虽有 99.99% 重建率）。
- VHP 对自由曲面/复杂拓扑的扩展性未充分验证。

## 与相关工作的对比
- **vs SolidGen（逐步指针）**：BrepGPT 单阶段自回归，避免逐步生成的误差累积。
- **vs BRepGen（扩散+树）**：COV 79.32 vs 73.87、JSD 0.840 vs 1.286，统一表示 + 单阶段更优。
- **vs DTGBrepGen（拓扑几何解耦）**：COV/MMD/JSD 全面领先，但 Valid 83.9% 略低于 DTGBrepGen 90.5%。
- **vs CAD-Tokenizer（同为 VQ-VAE token 化）**：CAD-Tokenizer 用于命令序列，BrepGPT 用于 B-rep VHP——同一范式不同表示。

## 与我的研究方向的关联
- **高 COV + 低 JSD → 家具 B-rep 生成质量**：BrepGPT 在分布覆盖与拟合上全面领先，可用于我生成多样化家具 B-rep——COV 79.32% 意味着生成的家具形状覆盖更全。
- **紧凑 token 表示 → 数据 pipeline**：VHP + VQ-VAE 的紧凑编码对我处理 DSO-V2 家具 B-rep 数据有借鉴——更紧凑的表示利于大规模训练与存储。
- **单阶段避免误差累积**：我的家具"生成→网格→FEA"链路也应尽量避免多阶段误差累积——BrepGPT 的单阶段哲学有启发。
- **Valid 率与可网格化**：83.9% 有效率仍需筛选，提醒我在家具生成后必须做有效性/水密性检查才能进 FEA。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ Voronoi Half-Patch 统一表示 + 单阶段自回归 B-rep 生成
- 实验充分度: ⭐⭐⭐⭐⭐ 多数据集 + 复杂模型 + VQ-VAE 消融 + token 顺序消融 + 多条件
- 写作质量: ⭐⭐⭐⭐ TOG 标准，VHP 概念清晰
- 对我的价值: ⭐⭐⭐⭐ 高覆盖 B-rep + 紧凑表示 + 单阶段，契合我的家具生成与数据 pipeline

## 相关论文
- [\[TOG 2025\] HoLa: B-Rep Generation using Holistic Latent Representation](../SIGGRAPH/hola_b_rep_generation_using_a_holistic_latent_representation.md)
- [\[arXiv 2025\] DTGBrepGen: Decoupling Topology and Geometry](dtgbrepgen_a_novel_b_rep_generative_model_through_decoupling_topology.md)
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../SIGGRAPH/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[ICLR 2026\] CAD-Tokenizer: Modality-Specific Tokenization](../ICLR/cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)
