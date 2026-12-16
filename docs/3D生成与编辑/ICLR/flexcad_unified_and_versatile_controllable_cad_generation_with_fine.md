---
title: >-
  [论文解读] FlexCAD: Unified and Versatile Controllable CAD Generation with Fine-Tuned LLMs
description: >-
  [ICLR 2025][可控CAD生成][浙大+MSRA] 用微调 LLM 实现跨所有 CAD 构建层级（sketch-extrusion/extrusion/sketch/face/loop/curve）的统一可控生成：把 CAD 表示为结构化文本，提出层级感知 mask 策略——mask 掉想修改的层级字段让 LLM 预测，一个模型支持多粒度编辑，生成质量与可控性兼顾。
tags:
  - "ICLR 2025"
  - "3D生成与编辑"
  - "可控生成"
  - "微调LLM"
  - "层级感知mask"
  - "浙江大学"
  - "微软研究院"
  - "可编辑CAD"
---
# FlexCAD: Unified and Versatile Controllable CAD Generation with Fine-Tuned Large Language Models

**会议**: ICLR 2025
**arXiv**: [2411.05823](https://arxiv.org/abs/2411.05823)
**代码**: [microsoft/FlexCAD](https://github.com/microsoft/FlexCAD)
**领域**: 可控 CAD 生成 / LLM
**关键词**: 可控生成, 层级感知mask, 微调LLM, 结构化文本, 多粒度编辑, sketch-extrude

## 一句话总结
浙江大学与微软研究院提出 FlexCAD——用微调 LLM 实现跨所有 CAD 构建层级（sketch-extrusion、extrusion、sketch、face、loop、curve）的统一可控生成：把 CAD 表示为结构化文本（每层抽象为 token 序列），提出层级感知 mask 策略（训练时 mask 某层级字段让 LLM 预测），一个模型即可按用户意图在任意粒度编辑 CAD，生成质量与可控性均优。

## 研究背景与动机
**领域现状与现有痛点**：
可控 CAD 生成（按用户意图生成）是实际应用关键，但已有工作可控性有限、且不同控制类型需不同模型。SkexGen、Hnc-cad 用解耦 codebook 提供有限控制——每个 codebook 编码一个层级，无法选特定 sketch 修改，也处理不了 face/loop 等细粒度层级。需要一个统一模型支持所有构建层级的可控生成。

**核心问题与本文思路**：
如何用单一模型实现 CAD 所有构建层级（从粗粒度 sketch-extrusion 到细粒度 curve）的统一可控生成与编辑？


## 方法详解

### 整体框架
CAD 模型 → 结构化文本（层级 token 序列）→ 层级感知 mask + LLM 微调 → 统一可控生成：用户把想修改的部分替换为 mask token，FlexCAD 预测填充生成新 CAD。

### 关键设计
1. **结构化文本表示**：把 CAD 每个构建层级抽象为文本 token 序列，整体表示为结构化文本，便于 LLM 理解。
2. **层级感知 Mask 策略（核心贡献）**：训练时用 mask token 遮盖 CAD 文本中的一个"层级感知字段"（该字段由一串 token 组成，可灵活设定以代表不同层级——sketch-extrusion/extrusion/sketch/face/loop/curve），让 LLM 预测被 mask 的字段。
3. **统一多任务**：不同可控生成任务通过 mask 不同字段统一到同一框架，一个模型搞定所有粒度。
4. **推理时的编辑**：用户意图转为带 mask 的 CAD 文本（mask 掉想改的部分），输入 FlexCAD 生成新模型。

### 训练策略
在结构化 CAD 文本上用层级感知 mask 微调 LLM，学会按任意层级填充预测。

## 实验关键数据

| 层级 | 可控粒度 |
|---|---|
| sketch-extrusion | 粗（整体草图-拉伸） |
| extrusion / sketch | 中 |
| face / loop / curve | 细（面/环/曲线） |

在公开数据集上，生成质量与可控性均优于 SkexGen、Hnc-cad 等。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 层级感知 mask 让一个模型覆盖所有粒度，无需为每个控制类型训单独模型。
- 结构化文本表示让 LLM 能理解 CAD 层级结构。

## 亮点与洞察
- **Mask 即控制**：把"可控生成"统一为"mask 预测"——想改哪里就 mask 哪里，优雅地用一个模型覆盖所有编辑粒度，是极简而强大的设计。
- **层级感知字段的灵活设定**：同一套机制，通过改变 mask 字段范围适配不同层级，思想类似 BERT 的 MLM 但用到 CAD 结构化数据上。
- **LLM 作为统一生成引擎**：微调 LLM 处理结构化 CAD 文本，继承其序列建模与先验能力。
- **细粒度控制（face/loop/curve）**：突破了以往 codebook 方法只能粗粒度控制的限制。

## 局限与展望
- 结构化文本表示对复杂拓扑/自由曲面的表达有限。
- mask 预测需要准确的层级标注。
- 生成精度与工程约束对齐仍有空间。

## 相关工作与启发
- **vs SkexGen/Hnc-cad**：那些用解耦 codebook 提供有限控制且需不同模型，FlexCAD 用统一 mask 覆盖全层级。
- **vs CAD-Llama**：CAD-Llama 用 SPCC + 指令微调做文本生成，FlexCAD 用层级 mask 做可控编辑，都微调 LLM 但目标不同。
- **vs DeepCAD**：DeepCAD 无控制（随机生成），FlexCAD 全粒度可控。

## 与我的研究方向的关联
- "mask 即编辑"的统一可控范式，对我家具设计的局部修改（改某个尺寸/某个面）很有价值——可精确控制结构优化时改哪些参数。
- 细粒度控制（face/loop/curve）对结构关键部位（应力集中区）的定向优化有启发。
- LLM + 结构化表示的路线与我的 LLM4CAD 探索一致。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 层级感知mask统一全粒度可控生成
- 实验充分度: ⭐⭐⭐⭐ 多层级可控性+生成质量评估
- 写作质量: ⭐⭐⭐⭐ ICLR 标准，图示例清晰
- 价值: ⭐⭐⭐⭐⭐ "mask即编辑"对局部结构优化强启发

## 相关论文
- [\[CVPR 2025\] CAD-Llama: Leveraging LLMs for Parametric CAD Generation](../CVPR/cad_llama_leveraging_large_language_models_for_computer_aided_design.md)
- [\[ICCV 2021\] DeepCAD: A Deep Generative Network for CAD Models](../ICCV/deepcad_a_deep_generative_network_for_computer_aided_design_models.md)
