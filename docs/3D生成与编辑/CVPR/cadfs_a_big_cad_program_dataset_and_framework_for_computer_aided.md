---
title: >-
  [论文解读] CADFS: A Big CAD Program Dataset and Framework for CAD with LLMs
description: >-
  [CVPR 2026][数据集+框架][Applied AI/KAUST] 以数据为中心的框架让大型 VLM 生成复杂 CAD 设计历史：引入 FeatureScript 表示 + 45万真实 CAD 模型数据集（15 种建模操作），用新 pipeline 重建干净可执行 FeatureScript 程序并提供多模态标注，微调 VLM 在文本条件生成与图像重建上达 SOTA，消融证明各组件均显著提升性能。
tags:
  - "CVPR 2026"
  - "3D生成与编辑"
  - "FeatureScript"
  - "数据集"
  - "设计历史"
  - "多操作"
  - "KAUST"
  - "VLM微调"
---
# CADFS: A Big CAD Program Dataset and Framework for Computer-Aided Design with Large Language Models

**会议**: CVPR 2026
**arXiv**: [2605.01925](https://arxiv.org/abs/2605.01925)
**代码**: [voyleg.github.io/cadfs](https://voyleg.github.io/cadfs)
**领域**: CAD 数据集 / 设计历史生成
**关键词**: FeatureScript, 设计历史, 45万数据集, 15种操作, VLM微调, 多模态标注, KAUST

## 一句话总结
Applied AI Institute 与 KAUST 等提出 CADFS——以数据为中心的框架让大型 VLM 生成复杂 CAD 设计历史：引入 FeatureScript 表示 + 45 万真实 CAD 模型数据集（覆盖 15 种建模操作），用新 pipeline 重建干净、可执行的 FeatureScript 程序并提供多模态标注，微调 VLM 在文本条件 CAD 生成与图像重建上达 SOTA，消融证明 FeatureScript 表示、扩展操作集、表示对齐文本描述各组件均显著提升性能。

## 研究背景与动机
**领域现状与现有痛点**：
生成 CAD 模型作为设计历史（参数化操作序列）比直接生成 B-Rep 更具可编辑性与实用性。但现有大规模设计历史数据集都只含 sketch + extrude 两种基本操作，训练出的模型难生成需要倒角、圆角、旋转、放样等丰富操作的零件。瓶颈在于表示：简化的 token 序列表示中新操作只能引用之前的操作，而倒角/圆角/放样等操作作用于/引用演化几何的特定元素（如新拉伸出的边），无法表达。

**核心问题与本文思路**：
如何突破 sketch-extrude 限制，构建支持丰富操作的大规模 CAD 设计历史数据集与生成框架？


## 方法详解

### 整体框架
数据为中心：FeatureScript 表示 + 45 万 CAD 重建 pipeline + 多模态标注 → 微调 VLM → 复杂 CAD 设计历史生成。

### 关键设计
1. **FeatureScript 表示（核心）**：用 FeatureScript（一种 CAD 脚本语言）表达设计历史，支持 15 种建模操作（含 fillet/chamfer/loft/revolve 等），能引用几何特定元素，突破 token 序列局限。
2. **45 万真实 CAD 数据集**：通过新 pipeline 重建干净、可执行的 FeatureScript 程序，覆盖 15 种操作。
3. **多模态标注**：为 CAD 模型提供多模态（文本等）标注。
4. **表示对齐的文本描述**：让文本描述与 FeatureScript 表示对齐，提升 text-conditioned 生成。
5. **VLM 微调**：在该表示上微调 VLM 做文本条件生成与图像重建。

### 训练策略
在 45 万带标注 FeatureScript 数据上微调 VLM。

## 实验关键数据

| 项目 | 数值/说明 |
|---|---|
| 数据集规模 | **45 万**真实 CAD 模型 |
| 建模操作 | **15 种** |
| 表示 | FeatureScript（可执行） |
| 任务 | 文本条件生成 + 图像重建 |
| 消融 | 表示/操作集/文本描述各组件均显著提升 |

在文本条件 CAD 生成与图像重建上达 SOTA，生成更准确、多样、特征丰富。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- FeatureScript 表示是支持丰富操作的关键。
- 数据规模与操作多样性共同提升生成复杂度与真实性。

## 亮点与洞察
- **"以数据为中心"突破瓶颈**：不是改模型，而是改表示（FeatureScript）+ 扩数据（45万×15操作）——数据质量/表示往往比模型更关键。
- **FeatureScript 引用几何元素**：能表达倒角/圆角/放样等作用于特定边/面的操作，这是 sim相 token 序列做不到的——表示决定表达力。
- **重建干净可执行程序**：从真实 CAD 重建可执行 FeatureScript 的 pipeline 是数据贡献的核心。
- **消融证明各组件价值**：表示、操作集、对齐文本描述都显著——严谨。

## 局限与展望
- FeatureScript 特定于某些 CAD 内核，跨内核迁移需适配。
- 重建 pipeline 对复杂模型的鲁棒性。
- 装配体生成未充分覆盖。

## 相关工作与启发
- **vs DeepCAD/Text2CAD**：那些只用 sketch-extrude，CADFS 支持 15 种操作，复杂度大幅提升。
- **vs Zero-to-CAD**：Zero-to-CAD 用 agentic 合成代码数据，CADFS 从真实 CAD 重建 FeatureScript 程序。
- **vs CAD-Coder(CadQuery)**：都用脚本语言，CADFS 用 FeatureScript + 45万数据 + 15操作。

## 与我的研究方向的关联

CADFS 直接解决 CAD 生成的数据瓶颈：45 万真实 CAD 模型 + 15 种建模操作的干净可执行 FeatureScript 程序与多模态标注。对「让 LLM 生成复杂、可执行 CAD 设计历史」这条线，它提供了从数据到框架的一整套基础设施——我若要把 CAD 生成从简单 sketch-extrude 扩展到含倒角、阵列等复杂操作，CADFS 的数据规模与标注质量是重要参照。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个大规模多操作 FeatureScript CAD 数据集
- 实验充分度: ⭐⭐⭐⭐⭐ 45万数据+多任务+消融
- 写作质量: ⭐⭐⭐⭐ CVPR 标准
- 价值: ⭐⭐⭐⭐ 多操作生成对家具工程合理性有用

## 相关论文
- [\[arXiv 2026\] Zero-to-CAD: Agentic Synthesis of CAD Programs](../others/zero_to_cad_agentic_synthesis_of_interpretable_cad_programs_at_million.md)
- [\[ICCV 2021\] DeepCAD: A Deep Generative Network for CAD Models](../ICCV/deepcad_a_deep_generative_network_for_computer_aided_design_models.md)
