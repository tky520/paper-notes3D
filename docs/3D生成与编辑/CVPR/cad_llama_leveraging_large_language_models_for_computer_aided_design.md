---
title: >-
  [论文解读] CAD-Llama: Leveraging Large Language Models for CAD Parametric 3D Model Generation
description: >-
  [CVPR 2025][复旦][LLM+CAD] 用层次化标注 pipeline 和类代码格式（SPCC，结构化参数化 CAD 代码）把参数序列转成带层次语义描述的表示，通过自适应预训练+指令微调让 LLM 获得参数序列中的空间知识，从文本生成复杂参数化 CAD，超越以往自回归方法与 LLM 基线。
tags:
  - "CVPR 2025"
  - "3D生成与编辑"
  - "复旦大学"
  - "LLM+CAD"
  - "SPCC"
  - "参数化CAD"
  - "指令微调"
  - "层次化标注"
---
# CAD-Llama: Leveraging Large Language Models for Computer-Aided Design Parametric 3D Model Generation

**会议**: CVPR 2025
**arXiv**: [2505.04481](https://arxiv.org/abs/2505.04481)
**代码**: 见原文
**领域**: LLM / 参数化 CAD 生成
**关键词**: 大语言模型, 参数化CAD, SPCC, 结构化代码, 指令微调, 层次化语义, 文本到CAD

## 一句话总结
复旦大学提出 CAD-Llama——用层次化标注 pipeline 和类代码格式 SPCC（Structured Parametric CAD Code，含层次语义描述）把 CAD 参数序列转成 LLM 友好的表示，通过 SPCC 自适应预训练 + CAD 专用指令微调，让 LLM 获得参数序列中的空间知识，从文本生成更复杂、更精确的参数化 CAD，超越以往自回归方法和 LLM 基线。

## 研究背景与动机
**领域现状与现有痛点**：
LLM 在通用文本生成上成功，但用于参数化 CAD 建造序列生成仍未被充分探索——因为参数序列在预训练中从未出现，LLM 也没有直接的 3D 结构意识，原始参数序列与 LLM 熟悉的自然语言之间存在巨大鸿沟，直接生成困难。

**核心问题与本文思路**：
如何让预训练 LLM 获得参数化 CAD 序列所需的空间知识，并能从文本（抽象或详细）生成复杂的参数化 CAD 模型？


## 方法详解

### 整体框架
参数化 CAD 命令序列 →（层次化标注 + 类代码格式转换）→ SPCC → LLM 自适应预训练 → CAD 指令微调 → 从文本生成 SPCC → 解析为 CAD 模型。

### 关键设计
1. **SPCC（Structured Parametric CAD Code）核心贡献**：把参数化 CAD 命令序列转成"类代码"格式，融入层次化语义描述，弥补参数序列与自然语言之间的鸿沟，让 LLM 能理解。
2. **层次化标注 Pipeline**：为 CAD 模型生成层次化语义描述（从整体到局部），增强语义可读性。
3. **自适应预训练**：用 SPCC 对 LLM 做领域自适应预训练，注入空间知识。
4. **指令微调**：按 CAD 专用指南做指令微调，使模型遵循文本指令生成 CAD。
5. **复杂模型生成**：支持抽象与详细文本提示生成更复杂 CAD（图1展示齿轮、框架、孔洞等复杂结构）。

### 训练策略
SPCC 预训练 + CAD 指令微调两阶段，让通用 LLM 迁移到 CAD 参数生成任务。

## 实验关键数据

| 项目 | 说明 |
|---|---|
| 表示 | SPCC（结构化参数化 CAD 代码） |
| 训练 | 自适应预训练 + 指令微调 |
| 提示 | 抽象 + 详细文本 |
| 对比 | 超越自回归方法与 LLM 基线 |

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- SPCC 表示是让 LLM 理解参数序列的关键。
- 指令微调显著提升复杂 CAD 生成能力。

## 亮点与洞察
- **"把 CAD 参数翻译成 LLM 能懂的语言"**：SPCC 类代码格式 + 层次语义，是弥合 LLM 与 CAD 表示鸿沟的关键设计——比直接喂参数序列高明。
- **两阶段训练（预训练+指令微调）**：领域自适应 + 指令对齐，是 LLM 迁移到垂直领域的标准范式，这里做得完整。
- **复杂模型生成**：相比 DeepCAD 等简单 sketch-extrude，CAD-Llama 能生成齿轮、放样等更复杂结构。
- **层次化语义**：从整体到局部的描述，让抽象文本提示也能生成合理模型。

## 局限与展望
- SPCC 覆盖的操作范围仍受数据集限制。
- 参数精度与真实工程约束的对齐仍有提升空间。
- 复杂装配体生成未充分验证。

## 相关工作与启发
- **vs Text2CAD**：Text2CAD 用专用自回归网络+多层级标注，CAD-Llama 用微调 LLM+SPCC，路线不同。
- **vs CAD-Coder**：CAD-Coder 用 VLM 从图像生成 CadQuery 代码，CAD-Llama 用 LLM 从文本生成 SPCC。
- **vs DeepCAD**：DeepCAD 是从零训练的自编码器，CAD-Llama 借 LLM 先验，泛化更强。

## 与我的研究方向的关联
- LLM 微调生成复杂 CAD 的方向与我的 LLM4CAD 探索一致，SPCC 表示设计对"如何把结构参数编码给 LLM"有直接启发。
- 层次化语义描述（整体→局部）可用于我构建"从功能需求到家具结构"的生成接口。
- 复杂结构（齿轮、放样）生成能力，对生成带结构细节的家具零件有用。

## 评分
- 新颖性: ⭐⭐⭐⭐ SPCC 表示 + 两阶段 LLM 微调
- 实验充分度: ⭐⭐⭐⭐ 多基线对比，复杂模型展示
- 写作质量: ⭐⭐⭐⭐ CVPR 标准
- 价值: ⭐⭐⭐⭐ LLM+CAD 表示设计对我有启发

## 相关论文
- [\[NeurIPS 2024\] Text2CAD: Generating Sequential CAD Models from Text Prompts](../NeurIPS/text2cad_generating_sequential_cad_models_from_beginner_to_expert.md)
- [\[ICCV 2021\] DeepCAD: A Deep Generative Network for CAD Models](../ICCV/deepcad_a_deep_generative_network_for_computer_aided_design_models.md)
