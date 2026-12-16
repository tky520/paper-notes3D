---
title: >-
  [论文解读] Fusion 360 Gallery: A Dataset and Environment for Programmatic CAD Construction
description: >-
  [TOG 2021][数据集+环境][程序化CAD] Autodesk 发布仅有 sketch/extrude 两种操作的简洁 CAD 语言、8,625 条真实人类设计序列数据集，以及把 CAD 建造过程建模为马尔可夫决策过程的 Fusion 360 Gym，为程序化 CAD 的机器学习研究提供完整基础设施。
tags:
  - "ACM TOG 2021"
  - "3D生成与编辑"
  - "TOG 2021"
  - "数据集"
  - "程序化CAD"
  - "草图拉伸"
  - "马尔可夫决策过程"
  - "CAD重建"
  - "Autodesk"
---
# Fusion 360 Gallery: A Dataset and Environment for Programmatic CAD Construction from Human Design Sequences

**会议**: ACM TOG 2021（40卷4期，Article 54）
**arXiv**: [2103.02442](https://arxiv.org/abs/2103.02442)
**代码**: [Autodesk/fusion360gallery](https://github.com/Autodesk/fusion360gallery)
**领域**: 程序化 CAD / 数据集与强化学习环境
**关键词**: 程序化CAD, sketch-extrude, 建造序列, MDP, 神经引导搜索, CAD重建

## 一句话总结
Autodesk 团队发布 Fusion 360 Gallery——一个仅用 sketch 和 extrude 两种操作的简洁 CAD 语言、8,625 条真实人类设计序列数据集，以及把 CAD 程序建造过程建模为马尔可夫决策过程（MDP）的交互式环境 Fusion 360 Gym，并用神经引导搜索在 CAD 重建任务上验证，为程序化 CAD 的机器学习研究奠定基础设施。

## 研究背景与动机
**领域现状与现有痛点**：
参数化 CAD 是设计制造品的标准范式：3D 形状被表示为 CAD 软件支持的"程序"，这对记录设计意图、保持可编辑性、兼容下游仿真与制造至关重要。尽管参数化 CAD 普及且研究兴趣增长，但**没有简洁程序化形式的真实 CAD 模型数据集**。作者认为：拥有真实世界的人类设计序列、并能执行它们，是推动该领域机器学习的关键。

**核心问题与本文思路**：
如何提供一套 (1) 简洁可学习、(2) 来自真实人类设计、(3) 可执行可交互的 CAD 程序数据与环境，使强化学习/程序合成方法能直接用于 CAD 重建与生成？


## 方法详解

### 整体框架
三大部分：简洁 CAD 语言 + 数据集 + Gym 环境。

### 关键设计
1. **简洁 CAD 语言**：仅用 sketch（草图）和 extrude（拉伸）两种建模操作，内置布尔运算，足以表达丰富的真实设计，同时保持程序简洁可学习。
2. **数据集**：8,625 条人类真实设计序列，用上述语言表达为建造序列，来自 Fusion 360 的真实建模过程。
3. **Fusion 360 Gym**：把 CAD 程序的顺序建造过程建模为**马尔可夫决策过程（MDP）**——每步选择一个建模操作/参数，状态是当前几何，从而可用 RL/程序合成方法。
4. **CAD 重建任务**：定义为"从目标几何恢复 CAD 程序"，用神经引导搜索（neurally guided search）的程序合成方法求解，作为数据集与环境的用例。

### 训练/使用策略
在 Gym 环境中用神经引导搜索做 CAD 重建，搜索空间是 sketch/extrude 操作序列。

## 实验关键数据

| 项目 | 数值 |
|---|---|
| 数据集规模 | **8,625** 条人类设计序列 |
| 建模操作 | sketch + extrude（含布尔） |
| 任务 | CAD 重建（从几何恢复程序） |
| 方法 | 神经引导搜索的程序合成 |

### 消融实验要点
- 相比通用程序合成，CAD 领域特定的简洁语言 + MDP 建模使搜索更高效。
- 真实人类序列保证了分布合理性，避免合成数据的领域偏差。

## 亮点与洞察
- **MDP 视角**：把 CAD 建造建模为马尔可夫决策过程，为 RL 介入 CAD 生成打开大门——这是与 DeepCAD（自编码器）截然不同的技术路线。
- **简洁语言的威力**：只用 sketch+extrude 就能表达大量真实设计，"限制表达空间以换取可学习性"是很好的设计哲学。
- **数据集+环境+任务三件套**：不只给数据，还给出可执行环境和基准任务，是 RL 研究的理想基础设施。
- **设计意图的价值**：参数化 CAD 文件包含下游仿真/制造所需的关键信息——这点对我做 CAD→FEA 链路尤其重要。

## 局限与展望
- 仅有 sketch/extrude 两种操作，无法表达倒角、圆角、扫掠等复杂特征。
- 数据集规模（8,625）相对 ABC（百万级）小。
- 重建任务的搜索效率仍有提升空间。

## 相关工作与启发
- **vs ABC 数据集**：ABC 规模大、几何真值精确但无建造序列；Fusion 360 Gallery 有真实建造序列且可执行，但规模小、操作有限。
- **vs DeepCAD**：DeepCAD 用 Transformer 自编码器做生成，Fusion 360 Gallery 用 MDP + 神经引导搜索做重建，路线互补。
- 两者都证明"带建造序列的 CAD 数据集"是该方向的稀缺资源。

## 与我的研究方向的关联

Fusion 360 Gallery 是我做程序化 CAD 生成的核心数据之一——8,625 条真实人类 sketch-extrude 设计序列，加上把建造过程建模成 MDP 的 Gym 环境，让「用 RL / 搜索做 CAD 生成」有了标准试验场。它的简洁 CAD 语言（两种操作）是很多命令序列生成方法（DeepCAD 等）的简化起点；理解其动作定义与反馈机制，对我设计可编辑 CAD 生成的交互与奖励很有帮助。

## 评分
- 新颖性: ⭐⭐⭐⭐ 首个带真实建造序列+可执行环境的 CAD 数据集
- 实验充分度: ⭐⭐⭐⭐ CAD 重建任务验证，含神经引导搜索对比
- 写作质量: ⭐⭐⭐⭐ TOG 级别，结构严谨
- 价值: ⭐⭐⭐⭐ MDP 框架对结构约束设计搜索有启发

## 相关论文
- [\[ICCV 2021\] DeepCAD: A Deep Generative Network for CAD Models](../ICCV/deepcad_a_deep_generative_network_for_computer_aided_design_models.md)
- [\[CVPR 2019\] ABC: A Big CAD Model Dataset for Geometric Deep Learning](../CVPR/abc_a_big_cad_model_dataset_for_geometric_deep_learning.md)
