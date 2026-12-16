---
title: >-
  [论文解读] FreeCAD: A Multimodal Framework for 3D CAD Model Generation from Free-Form Prompts
description: >-
  [ACM MM 2025][多模态CAD生成][吉林大学] 支持自由形式输入（文本+图像）的 CAD 生成框架：LLM 文本翻译器统一多样化表述、多视图表示融合模块（MVRF）捕捉跨视图交互、配套 RealCAD 多模态数据集，支持文本到CAD/图像到CAD/自动补全多任务。
tags:
  - "ACM MM 2025"
  - "3D生成与编辑"
  - "多模态CAD"
  - "自由形式输入"
  - "文本翻译器"
  - "多视图融合"
  - "吉林大学"
---
# FreeCAD: A Multimodal Framework for 3D CAD Model Generation from Free-Form Prompts

**会议**: ACM MM 2025
**arXiv**: 见原文（DOI:10.1145/3746027.3755550）
**代码**: 见项目页
**领域**: 多模态 CAD 生成
**关键词**: 自由形式输入, 文本到CAD, 图像到CAD, 自动补全, 多视图融合, LLM翻译器

## 一句话总结
吉林大学提出 FreeCAD——支持自由形式输入（文本描述和/或图像）的友好型 CAD 生成框架，用 LLM 文本翻译器把多样化请求统一为标准表达、用多视图表示融合（MVRF）模块捕捉跨视图交互，并构建含文本/图像/CAD 三模态的 RealCAD 数据集，支持文本到 CAD、图像到 CAD、条件自动补全等多任务。

## 研究背景与动机
**领域现状与现有痛点**：
已有 CAD 生成方法通常要求用户输入特定格式（文本描述或图像），限制了在多样场景的应用。真实设计中用户对同一对象有多种表述方式（"圆柱顶+六边形底座"/"六棱柱上放圆柱"等），且常同时有图像和文字。需要更灵活、能统一处理自由形式输入的框架。

**核心问题与本文思路**：
如何让 CAD 生成接受自由形式的文本/图像输入，并处理同一对象的多样化表述、多视图信息，生成细粒度 CAD 模型？


## 方法详解

### 整体框架
自由输入（文本/图像）→ LLM 文本翻译器（统一表达）+ 多视图表示融合 MVRF（处理图像）→ 专用解码器 → CAD 建造序列 → 3D CAD 模型。

### 关键设计
1. **LLM 文本翻译器**：把用户对同一对象的多样化请求转成统一表达，提高 CAD 生成成功率。
2. **多视图表示融合（MVRF）**：捕捉多视图间的丰富交互信息，生成更细粒度的 CAD 模型。
3. **多任务支持**：文本到 CAD（Any Text to CAD）、图像到 CAD（Any View to CAD）、条件自动补全（Conditional Auto Completion，用 [MASK] 补全命令序列）。
4. **RealCAD 数据集**：自建含文本、图像、CAD 三模态的数据集支撑训练。

### 训练策略
在 RealCAD 多模态数据上端到端训练翻译器、MVRF 与解码器。

## 实验关键数据

| 任务 | 说明 |
|---|---|
| 文本到 CAD | 自由文本→CAD |
| 图像到 CAD | 单/多视图→CAD |
| 条件补全 | [MASK] 命令序列补全 |

在多项生成指标上验证有效性（原文定量对比 SOTA）。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 文本翻译器显著提升多样化表述下的生成成功率。
- MVRF 提升细粒度几何生成质量。

## 亮点与洞察
- **"自由形式输入"的用户友好导向**：不再要求用户按固定格式输入，更贴近真实设计习惯。
- **LLM 做文本归一化**：把"同一对象多种表述"统一，是提升鲁棒性的实用 trick。
- **多视图融合**：跨视图交互信息有助于细粒度几何推断，比单视图更准。
- **条件自动补全**：支持 partial 命令序列补全（[MASK]），是交互式 CAD 编辑的实用功能。

## 局限与展望
- 自由输入的歧义性仍可能导致生成偏差。
- 多视图获取成本高于单视图。
- 复杂装配生成受限。

## 相关工作与启发
- **vs Text2CAD**：FreeCAD 支持图像+文本自由输入+补全，Text2CAD 专注多层级文本标注。
- **vs CAD-GPT**：都做多模态→CAD，CAD-GPT 强调空间推理机制，FreeCAD 强调文本翻译+多视图融合。

## 与我的研究方向的关联

FreeCAD 支持「自由形式输入（文本+图像）→CAD」，用 LLM 文本翻译器统一多样化请求、多视图表示融合捕捉跨视图交互，并构建三模态 RealCAD 数据集。对 CAD 生成，它代表「多模态统一输入」这条实用化路线——用户不必懂专业 CAD 语言也能生成；理解它的文本规范化与多视图融合，对我设计友好的 CAD 生成交互很有帮助。

## 评分
- 新颖性: ⭐⭐⭐ 自由输入+翻译器+多视图融合的组合
- 实验充分度: ⭐⭐⭐⭐ 多任务评估
- 写作质量: ⭐⭐⭐⭐ 结构清晰
- 价值: ⭐⭐⭐⭐ 多模态自由输入对设计生成接口有借鉴

## 相关论文
- [\[NeurIPS 2024\] Text2CAD: Generating Sequential CAD Models from Text Prompts](../NeurIPS/text2cad_generating_sequential_cad_models_from_beginner_to_expert.md)
- [\[AAAI 2025\] CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning](../AAAI/cad_gpt_synthesising_cad_construction_sequence_with_spatial_reasoning.md)
