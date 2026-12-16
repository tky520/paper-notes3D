---
title: >-
  [论文解读] CAD-Editor: A Locate-then-Infill Framework for Text-Based CAD Editing
description: >-
  [ICML 2025][文本驱动CAD编辑][微软] 首个文本驱动 CAD 编辑框架：用自动化数据合成 pipeline（设计变体模型生成原始/编辑对 + LVLM 总结差异为编辑指令）解决三元组数据稀缺，用 locate-then-infill 两阶段（定位待改区域→填充编辑）以 LLM 为骨干完成编辑，定量定性均优。
tags:
  - "ICML 2025"
  - "3D生成与编辑"
  - "文本编辑CAD"
  - "微软"
  - "Locate-then-Infill"
  - "数据合成"
  - "LVLM"
  - "局部编辑"
---
# CAD-Editor: A Locate-then-Infill Framework with Automated Training Data Synthesis for Text-Based CAD Editing

**会议**: ICML 2025
**arXiv**: [2502.03997](https://arxiv.org/abs/2502.03997)
**代码**: [microsoft/CAD-Editor](https://github.com/microsoft/CAD-Editor)
**领域**: 文本驱动 CAD 编辑
**关键词**: 文本驱动编辑, locate-then-infill, 数据合成, LVLM, sketch-extrude, 局部编辑

## 一句话总结
微软提出 CAD-Editor——首个文本驱动 CAD 编辑框架：用自动化数据合成 pipeline（设计变体模型生成原始/编辑 CAD 对 + 大型视觉语言模型把差异总结为编辑指令）解决"原始-指令-编辑"三元组数据稀缺问题，并用 locate-then-infill 两阶段框架（先定位待改区域、再填充编辑）以 LLM 为骨干，定量定性均达 SOTA。

## 研究背景与动机
**领域现状与现有痛点**：
CAD 创建是迭代过程，自然语言是最直观的编辑媒介（新手表达需求、专家给精确指令）。文本驱动 CAD 编辑（按文本指令修改已有 CAD）能革新设计流程，但鲜有研究：设计变体生成缺乏文本控制，文本到 CAD 生成又不以现有模型为输入（无法利用原设计的上下文与约束）。核心挑战：训练需要"原始 CAD + 编辑指令 + 编辑后 CAD"三元组，数据不存在且手工采集难扩展；且编辑是复合问题（需先找改哪里、再决定怎么改）。

**核心问题与本文思路**：
如何获取文本编辑所需的三元组训练数据？如何把复合的编辑任务分解为可靠的两阶段流程？


## 方法详解

### 整体框架
自动化数据合成 pipeline + locate-then-infill 编辑框架。

### 关键设计
1. **自动化数据合成（核心贡献之一）**：用设计变体模型生成原始/编辑 CAD 对，再用大型视觉语言模型（LVLM）把两者差异总结成自然语言编辑指令，自动构造三元组数据。
2. **Locate-then-Infill 两阶段（核心贡献之二）**：
   - **Locate**：定位需要修改的区域（哪些 sketch-extrude 操作）。
   - **Infilling**：在定位区域填充合适的编辑。
3. **LLM 为骨干**：两个子任务都用 LLM，利用其自然语言理解与 CAD 知识。
4. **编辑在 SE 操作上进行**：实际编辑作用于 sketch-and-extrude 操作，保持可编辑性与可复用性。

### 训练策略
用合成的三元组数据训练 locate 和 infill 两个子任务。

## 实验关键数据

| 编辑类型 | 示例 |
|---|---|
| 删除 | "Remove the cylinder" |
| 添加 | "Add smaller prisms on the top" |
| 形状变换 | "Transform rectangular panel into circular" |
| 尺寸调整 | "Increase the height" |
| 打孔 | "Drill four smaller holes through corners" |

定量与定性均达 SOTA（原文实验）。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 自动数据合成解决了三元组稀缺瓶颈。
- locate-then-infill 分解让复合编辑任务更可靠。

## 亮点与洞察
- **自动合成三元组数据**：用"变体生成 + LVLM 总结差异"造数据，是解决监督数据稀缺的通用套路——可迁移到结构编辑数据生成。
- **Locate-then-Infill 分解**：把复合编辑拆成定位+填充，与 FlexCAD 的 mask 思路呼应但更显式——"先找位置再编辑"符合人类编辑习惯。
- **编辑在参数化 SE 操作上**：保持可编辑性，区别于直接改网格。
- **LLM 兼任两子任务**：统一骨干，简化架构。

## 局限与展望
- 编辑类型受设计变体模型覆盖范围限制。
- LVLM 总结的指令可能有歧义/噪声。
- 复杂多步编辑、装配编辑未充分验证。

## 相关工作与启发
- **vs FlexCAD**：FlexCAD 用 mask 做可控生成（需用户指定区域），CAD-Editor 用文本指令自动定位+编辑。
- **vs Text2CAD/CAD-Llama**：那些是文本→CAD 生成（从头），CAD-Editor 是文本→编辑已有 CAD。
- **vs 设计变体生成**：变体生成无文本控制，CAD-Editor 有精确文本控制。

## 与我的研究方向的关联
- 文本驱动的局部 CAD 编辑，对我的家具结构"按需求改尺寸/改形状"很实用——例如"把桌腿加粗""在座面打四个孔"。
- 自动合成三元组数据（变体 + LVLM 总结）可迁移到我生成"结构编辑前后 + 性能变化"数据。
- locate-then-infill 的分步思路，对结构优化中"定位应力集中部位→局部加强"有直接映射。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个文本驱动 CAD 编辑框架
- 实验充分度: ⭐⭐⭐⭐ 多编辑类型+定量定性
- 写作质量: ⭐⭐⭐⭐ ICML 标准
- 价值: ⭐⭐⭐⭐⭐ 局部编辑对结构优化强映射

## 相关论文
- [\[ICLR 2025\] FlexCAD: Unified and Versatile Controllable CAD Generation](../ICLR/flexcad_unified_and_versatile_controllable_cad_generation_with_fine.md)
- [\[ICML 2025\] CADFusion: Text-to-CAD via Visual Feedback](text_to_cad_generation_through_infusing_visual_feedback_in_large.md)
