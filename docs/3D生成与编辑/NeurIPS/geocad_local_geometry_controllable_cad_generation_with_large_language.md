---
title: >-
  [论文解读] GeoCAD: Local Geometry-Controllable CAD Generation with Large Language Models
description: >-
  [NeurIPS 2025][局部几何可控生成][浙大] GeoCAD 让用户按几何指令（如"等腰直角三角形""切掉一角的矩形"）修改 CAD 的局部区域：用互补标注策略（顶点法+VLLM 法标注约221K局部部件几何指令），训练时随机 mask 局部部件、用几何指令+剩余部分让 LLM 预测，实现只改目标局部、其余不变的可控生成。
tags:
  - "NeurIPS 2025"
  - "3D生成与编辑"
  - "局部几何可控"
  - "浙江大学"
  - "互补标注"
  - "局部mask"
  - "几何指令"
  - "可编辑CAD"
---
# GeoCAD: Local Geometry-Controllable CAD Generation with Large Language Models

**会议**: NeurIPS 2025
**arXiv**: 见原文
**代码**: [Zhanwei-Z/GeoCAD](https://github.com/Zhanwei-Z/GeoCAD)
**领域**: 局部可控 CAD 生成 / LLM
**关键词**: 局部几何可控, 互补标注, 局部mask, 几何指令, sketch-extrude, 浙大

## 一句话总结
浙江大学提出 GeoCAD——让用户按明确的几何指令（如"等腰直角三角形""切掉一角的矩形"）修改 CAD 模型的局部部件：用互补标注策略（顶点法标注简单部件 + VLLM 法标注复杂部件）为约 221K 个局部部件生成几何指令，训练时随机 mask 局部部件并用其几何指令+剩余部分让 LLM 预测，实现只改目标局部、其余保持不变的可控生成。

## 研究背景与动机
**领域现状与现有痛点**：
局部几何可控 CAD 生成（自动修改 CAD 局部部件，使其遵循用户几何指令）能提升设计效率。局部部件（local loop）的小错误可能导致系统性大问题，设计师常需反复修改局部。已有方法要么不能遵循文本指令，要么无法聚焦局部。需要既可控（遵循几何指令）又能聚焦局部的方法。

**核心问题与本文思路**：
如何为 CAD 局部部件生成几何指令数据，并让 LLM 学会按指令只修改指定局部、保持其余不变？


## 方法详解

### 整体框架
输入：原始 CAD + 指定待改局部 + 几何指令 → GeoCAD（LLM）→ 修改后的 CAD（仅目标局部变化）。

### 关键设计
1. **互补标注策略（核心贡献之一）**：为局部部件生成几何指令——
   - **顶点-based 标注**：用于简单部件（可用顶点规则描述的几何）。
   - **VLLM-based 标注**：用于复杂部件（用视觉语言模型描述）。
   - 共标注约 **221K** 个不同局部部件。
2. **局部 mask 训练**：给定 CAD 模型，随机 mask 一个局部部件，用其几何指令 + 剩余部分作输入，让 LLM 预测被 mask 的部件。
3. **推理时灵活控制**：用户指定任意局部部件 + 几何指令（预定义几何类型），模型生成遵循指令的新部件，其余不变。

### 训练策略
在局部 mask + 几何指令条件下训练 LLM 预测局部部件。

## 实验关键数据

| 项目 | 数值/说明 |
|---|---|
| 标注局部部件 | 约 **221K** |
| 几何指令类型 | 不规则四边形/直角梯形/等腰梯形/菱形/圆/半圆/圆角矩形/L形/月牙形等 |
| 评估 | 生成质量、有效性、文本-CAD 一致性 |

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 互补标注覆盖简单到复杂部件。
- 局部 mask 保证"只改目标、其余不变"。

## 亮点与洞察
- **互补标注的巧妙分工**：简单几何用规则（顶点法，精确）、复杂几何用 VLLM（灵活）——"规则+学习"结合是解决标注问题的实用范式。
- **局部 mask = 局部编辑**：与 FlexCAD 的层级 mask 思路一致，但聚焦"局部 loop + 几何指令"，更贴近实际修改场景。
- **明确的几何指令**：用几何类型名（等腰直角三角形等）作指令，比自由文本更精确可控。
- **大规模局部标注（221K）**：为局部编辑提供了数据基础。

## 局限与展望
- 几何指令限于预定义类型，自由几何描述受限。
- 局部 mask 依赖准确的部件分割。
- 复杂装配/多局部同时编辑未充分验证。

## 相关工作与启发
- **vs FlexCAD**：FlexCAD mask 任意层级（含 face/loop/curve）但指令偏结构；GeoCAD 专注局部 loop + 明确几何类型指令。
- **vs CAD-Editor**：CAD-Editor 用自由文本指令 + locate-then-infill，GeoCAD 用预定义几何指令 + 局部 mask。
- 三者共同构成"局部可控编辑"方法谱系。

## 与我的研究方向的关联

GeoCAD 让用户按明确几何指令（如「等腰直角三角形」「切掉一角的矩形」）修改 CAD 的局部部件，随机 mask 局部部件 + 几何指令 + 剩余部分训练 LLM 预测，实现「只改目标、其余不变」。对 CAD 编辑，这正是核心诉求；理解它的局部 mask 训练与几何指令标注（22 万部件），对我做可控的局部 CAD 编辑很有借鉴。

## 评分
- 新颖性: ⭐⭐⭐⭐ 局部几何可控 + 互补标注策略
- 实验充分度: ⭐⭐⭐⭐ 大规模标注+多指标
- 写作质量: ⭐⭐⭐⭐ NeurIPS 标准
- 价值: ⭐⭐⭐⭐ 局部几何控制对定向结构优化有用

## 相关论文
- [\[ICLR 2025\] FlexCAD: Unified and Versatile Controllable CAD Generation](../ICLR/flexcad_unified_and_versatile_controllable_cad_generation_with_fine.md)
- [\[ICML 2025\] CAD-Editor: A Locate-then-Infill Framework for Text-Based CAD Editing](../ICML/cad_editor_a_locate_then_infill_framework_with_automated_training_data.md)
