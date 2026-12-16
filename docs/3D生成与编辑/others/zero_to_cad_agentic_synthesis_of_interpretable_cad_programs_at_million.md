---
title: >-
  [论文解读] Zero-to-CAD: Agentic Synthesis of Interpretable CAD Programs at Million-Scale Without Real Data
description: >-
  [arXiv 2026][Agentic数据合成][Autodesk] 把 CAD 程序合成建模为 agentic 搜索问题——LLM 在带工具/文档的反馈式 CAD 环境中迭代生成-执行-验证代码，合成约100万条可执行、可读、可编辑的 CAD 建造序列（覆盖布尔/倒角/圆角/放样/扫掠等丰富操作），并释出10万精选子集，微调 VLM 从多视图图像重建 CAD 程序超越 GPT-5.2。
tags:
  - "arXiv 2025"
  - "3D生成与编辑"
  - "arXiv 2026"
  - "Agentic合成"
  - "Autodesk"
  - "CAD数据集"
  - "LLM Agent"
  - "可执行序列"
  - "百万规模"
---
# Zero-to-CAD: Agentic Synthesis of Interpretable CAD Programs at Million-Scale Without Real Data

**会议**: arXiv 2026
**arXiv**: [2604.24479](https://arxiv.org/abs/2604.24479)
**代码**: 见原文
**领域**: CAD 数据合成 / LLM Agent
**关键词**: Agentic合成, CAD建造序列, 可执行程序, 数据瓶颈, 多视图重建, VLM微调

## 一句话总结
Autodesk 提出 Zero-to-CAD——把 CAD 建造序列合成建模为 agentic 搜索问题：LLM 在带工具和文档查询的反馈式 CAD 环境中迭代"生成-执行-验证"代码，产出约 100 万条可执行、可读、可编辑、覆盖布尔/倒角/圆角/放样/扫掠等丰富操作的 CAD 序列，释出 10 万精选子集，用其微调的 VLM 从多视图重建 CAD 程序超越包括 GPT-5.2 在内的强基线。

## 研究背景与动机
**领域现状与现有痛点**：
CAD 模型由建造历史定义——编码设计意图的参数化配方。但现有大规模 3D 数据集（ABC、Objaverse）只有 B-rep 或 mesh，剥离了关键程序化信息；少数带序列的数据集（DeepCAD 178K、Fusion 360 Gallery 8.6K）操作范围有限（主要 sketch+extrude），缺倒角/圆角/布尔等真实设计词汇。专业设计数据又受专有格式和内核兼容性限制。**领域缺乏大规模、多样、可执行的设计历史数据源。**

**核心问题与本文思路**：
如何在没有真实建造历史数据的情况下，大规模合成可执行、可读、可编辑且操作多样的 CAD 建造序列？


## 方法详解

### 整体框架
把合成建模为 agentic 搜索：LLM + CAD 环境（工具、文档查询）→ 迭代生成候选序列 → 执行 → 验证 → 反馈修正。

### 关键设计
1. **Agentic 反馈循环**：LLM 提出候选建造序列，在环境中执行，用 API 感知检查和 prompt 变体拓宽零件多样性，保证几何有效性与操作多样性。
2. **丰富操作词汇**：覆盖布尔、倒角、圆角、放样、扫掠、抽壳等，超越 sketch-extrude 工作流。
3. **规模与质量**：合成约 100 万条可执行序列，精选 10 万条几何多样性高的子集。
4. **下游验证**：用合成数据微调 VLM，从多视图图像重建可编辑 CAD 程序，超越 GPT-5.2 等基线——证明合成数据可有效引导序列生成能力。

### 数据集对比（原文 Table 1）

| 数据集 | 年份 | 规模 | 可重放 | 可读 | 操作 |
|---|---|---|---|---|---|
| DeepCAD | 2021 | 178K | 是 | 是 | sketch, extrude |
| Fusion 360 Gallery | 2021 | 8.6K | 是 | 是 | sketch, extrude |
| CAD-Recode | 2025 | ~1M | 是 | 否 | sketch, extrude |
| **Zero-to-CAD** | 2026 | ~1M | 是 | **是** | 布尔/倒角/圆角/放样/扫掠等 |

### 训练策略
合成数据无需真实建造历史，直接微调 VLM 做多视图→CAD 程序重建。

## 实验关键数据
- 约 **100 万** 条可执行 CAD 序列，精选 **10 万** 子集。
- 下游 VLM 微调在从多视图重建 CAD 程序上超越 GPT-5.2 等强基线。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- Agentic 反馈显著提升几何有效性与操作多样性。
- 合成数据能"bootstrapping"序列生成能力，无需真实历史。

## 亮点与洞察
- **Agentic 数据合成范式**：LLM + 执行环境 + 验证反馈，是突破"高质量标注数据稀缺"的强力手段——这套范式可直接迁移到我的结构仿真数据生成。
- **"无需真实数据"**——用合成数据 bootstrap 生成能力，超越闭源大模型，说明数据质量+多样性比"真实"更重要。
- **可读+可执行+多样三者兼得**：填补了现有数据集只能占其一的空白。
- **可执行性验证闭环**：生成→执行→验证保证数据质量，是合成数据的关键设计。

## 局限与展望
- 合成数据分布与真实人类设计仍有差距。
- 依赖 CAD 内核可执行性，泛化到不同内核需适配。
- 复杂装配、自由曲面覆盖仍有限。

## 相关工作与启发
- **vs DeepCAD/Fusion 360 Gallery**：真实人类数据但规模小、操作有限；Zero-to-CAD 合成、大规模、操作丰富。
- **vs CAD-Recode**：同为~1M 合成代码，但 CAD-Recode 不可读、限 sketch-extrude，Zero-to-CAD 可读且操作多样。

## 与我的研究方向的关联

Zero-to-CAD 用 agentic 搜索让 LLM 在反馈式 CAD 环境里迭代「生成-执行-验证」代码，产出约 100 万条可执行、可编辑、覆盖布尔/倒角/放样等丰富操作的 CAD 序列。对 CAD 生成，它把数据瓶颈变成「agent 自合成」——不必依赖真实 CAD 历史数据；理解它的执行反馈与序列覆盖，对我做大规模、可编辑 CAD 程序生成很有借鉴。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ Agentic 百万级合成，数据贡献突出
- 实验充分度: ⭐⭐⭐⭐ 数据集对比+下游VLM超越GPT-5.2
- 写作质量: ⭐⭐⭐⭐ 清晰，表格对比到位
- 价值: ⭐⭐⭐⭐⭐ Agentic合成范式强烈契合我的数据pipeline

## 相关论文
- [\[ICCV 2021\] DeepCAD: A Deep Generative Network for CAD Models](../ICCV/deepcad_a_deep_generative_network_for_computer_aided_design_models.md)
- [\[ASME 2025\] CAD-Coder: An Open-Source VLM for CAD Code Generation](cad_coder_an_open_source_vision_language_model_for_computer_aided.md)
