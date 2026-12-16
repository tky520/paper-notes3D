---
title: >-
  [论文解读] CAD-Coder: Text-to-CAD Generation with Chain-of-Thought and Geometric Reward
description: >-
  [NeurIPS 2025][GRPO+几何奖励][北航] 把 text-to-CAD 重构为生成 CadQuery 脚本（可直接几何验证、词汇丰富、易与LLM结合），两阶段：SFT + GRPO强化学习（CAD专用奖励=Chamfer几何奖励+格式奖励），引入CoT规划，构建110K文本-CadQuery-3D三元组+1.5K CoT样本，推动文本到CAD SOTA。
tags:
  - "NeurIPS 2025"
  - "3D生成与编辑"
  - "GRPO"
  - "几何奖励"
  - "CadQuery"
  - "思维链"
  - "强化学习"
  - "北京航空航天大学"
---
# CAD-Coder: Text-to-CAD Generation with Chain-of-Thought and Geometric Reward

**会议**: NeurIPS 2025
**arXiv**: [2505.19713](https://arxiv.org/abs/2505.19713)
**代码**: 见原文
**领域**: Text-to-CAD / 强化学习
**关键词**: CadQuery, GRPO, 几何奖励, Chamfer Distance, 思维链CoT, text-to-CAD, 北航

## 一句话总结
北航团队把 text-to-CAD 重构为生成 CadQuery 脚本（Python 参数化 CAD 语言，可直接几何验证、词汇丰富、易与 LLM 结合），用两阶段管线——监督微调（SFT）+ GRPO 强化学习（CAD 专用奖励 = Chamfer 几何奖励 + 格式奖励）——并引入思维链规划，配套 110K 文本-CadQuery-3D 三元组 + 1.5K CoT 样本数据，推进 text-to-CAD SOTA。

## 研究背景与动机
**领域现状与现有痛点**：
把 CAD 表示为预定义命令序列、把 text-to-CAD 当机器翻译自回归预测 token 的做法有局限：命令序列的有效性难验证、操作种类有限（多限 sketch+extrude）、难解释难编辑。作者改用 CadQuery（Python 参数化 CAD 脚本）作目标表示：可执行的几何验证、丰富建模词汇、语义化函数式构造更易读、且能借 LLM 的代码生成能力。但难点在于 CadQuery 要求"语法正确 + 几何合理"双重约束，纯 SFT 无法保证几何正确。

**核心问题与本文思路**：
如何让 LLM 可靠生成既语法正确又几何精确、复杂多样的 CadQuery CAD 模型？


## 方法详解

### 整体框架
文本 →（两阶段）SFT + GRPO-RL（几何+格式奖励）+ CoT 规划 → CadQuery 脚本 → 执行 → 3D CAD 模型。

### 关键设计
1. **CadQuery 作为代理表示**：相比命令序列，可几何验证、词汇丰富、可解释可编辑、契合 LLM 代码能力。
2. **两阶段学习**：
   - **SFT**：在配对 text-CadQuery 数据上监督微调，学语法模式。
   - **GRPO 强化学习**：用 CAD 专用奖励——**几何奖励（Chamfer Distance）+ 格式奖励**——优化几何保真度与代码有效性。
3. **思维链（CoT）规划**：引入 CoT 让模型先规划再生成，提升推理与代码质量。
4. **大规模数据**：自动 pipeline 构建 110K 文本-CadQuery-3D 三元组 + 1.5K CoT 样本。

### 训练策略
SFT 打底 → GRPO 用可验证的几何/格式奖励强化，CoT 增强推理。

## 实验关键数据

| 项目 | 数值 |
|---|---|
| 数据集 | 110K 文本-CadQuery-3D 三元组 |
| CoT 样本 | 1.5K |
| 奖励 | Chamfer 几何奖励 + 格式奖励 |
| RL 算法 | GRPO |

大量实验显示生成多样、有效、复杂 CAD，达 SOTA。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- GRPO + 可验证几何奖励是提升几何保真的关键。
- CoT 规划提升复杂模型的推理与生成质量。

## 亮点与洞察
- **可验证奖励驱动的 RL**：Chamfer Distance 是可执行计算的客观奖励——这与我用 FEA 结构强度作奖励做 DPO/RL 的思路**完全同构**。
- **CadQuery 代码作为表示**：兼顾可验证性 + LLM 代码先验，比专用 token 更优。
- **GRPO 用于 CAD**：把大模型 RL（GRPO）引入 CAD 生成，是前沿范式。
- **CoT 提升几何推理**：让 LLM 先想清楚再写 CAD 代码，改善复杂结构生成。

## 局限与展望
- 奖励基于 Chamfer，可能与工程语义/可制造性不完全一致。
- CoT 数据规模较小（1.5K）。
- 复杂装配、自由曲面仍挑战。

## 相关工作与启发
- **vs CADFusion**：CADFusion 用视觉反馈交替训练，CAD-Coder 用 GRPO + Chamfer/格式奖励 + CoT，都属 RL/反馈范式但信号不同。
- **vs CAD-Coder(MIT/ASME)**：同名不同工作，MIT 版是开源 VLM 微调，这版（北航）强调 GRPO+几何奖励+CoT。
- **vs DPO 类**：都依赖可验证偏好/奖励信号。

## 与我的研究方向的关联

这篇 CAD-Coder 把文本→CAD 重构为生成 CadQuery 脚本（可直接几何验证），用 SFT + GRPO（Chamfer 几何奖励 + 格式奖励）+ 思维链。对 CAD 生成，「生成可执行代码 + 几何奖励 RL」是我重点关注的方向——它把评价标准从「像不像文本」转向「几何对不对、能不能跑」；理解它的奖励设计，对我做可验证的 CAD 生成很关键。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ GRPO+几何奖励+CoT 用于 text-to-CAD
- 实验充分度: ⭐⭐⭐⭐ 大数据+SOTA对比
- 写作质量: ⭐⭐⭐⭐ NeurIPS 标准
- 价值: ⭐⭐⭐⭐⭐ 可验证奖励RL与我的结构DPO直接同构

## 相关论文
- [\[ICML 2025\] CADFusion: Text-to-CAD via Visual Feedback](../ICML/text_to_cad_generation_through_infusing_visual_feedback_in_large.md)
- [\[AAAI 2026\] ReCAD: RL Enhanced Parametric CAD Generation with VLMs](../AAAI/recad_reinforcement_learning_enhanced_parametric_cad_model_generation.md)
