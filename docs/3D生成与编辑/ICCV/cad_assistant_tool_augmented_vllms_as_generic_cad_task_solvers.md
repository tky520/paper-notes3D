---
title: >-
  [论文解读] CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers
description: >-
  [ICCV 2025][CAD Agent][卢森堡大学] 通用 CAD 智能体：以视觉语言大模型为规划器 + CAD 专用工具增强，在多模态输入（文本/草图/手绘命令/3D扫描）上生成 FreeCAD Python 代码并在解释器中迭代执行、根据几何状态反馈调整动作，在多个基准超越 VLLM 基线和专用监督方法。
tags:
  - "ICCV 2025"
  - "3D生成与编辑"
  - "CAD Agent"
  - "工具增强VLLM"
  - "FreeCAD"
  - "通用CAD任务"
  - "卢森堡大学"
---
# CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers

**会议**: ICCV 2025
**arXiv**: 见原文（DOI:10.1109/ICCV51701.2025.00684）
**代码**: [dimitrismallis/CAD-Assistant](https://github.com/dimitrismallis/CAD-Assistant)
**领域**: CAD Agent / 多模态 LLM
**关键词**: CAD智能体, 工具增强, VLLM规划器, FreeCAD代码, 多模态输入, 迭代执行

## 一句话总结
卢森堡大学提出 CAD-Assistant——以视觉语言大模型（VLLM）为规划器、CAD 专用工具为增强的通用 CAD 智能体，处理文本/草图/手绘命令/3D 扫描等多模态查询，生成 FreeCAD Python 代码在解释器迭代执行，并根据几何状态反馈调整后续动作，在多个基准超越 VLLM 基线和专用方法。

## 研究背景与动机
**领域现状与现有痛点**：
CAD 自动化研究多聚焦固定工作流（逆向工程、生成、参数化、编辑等），但能处理**通用任务**的 CAD 智能体仍未探索。VLLM 有广泛的制造/设计预训练知识，但在计算设计与制造工作流中受限于几何推理和数学能力弱——难以从 CAD 序列语义理解渲染外观、识别空间排布。需要工具增强来弥补 VLLM 的几何推理短板。

**核心问题与本文思路**：
如何构建一个通用 CAD 智能体，让 VLLM 通过与 CAD 工具/环境交互，可靠处理多样化多模态 CAD 任务？


## 方法详解

### 整体框架
多模态查询 → VLLM 规划器 → 生成动作（FreeCAD Python 代码）→ 在装 FreeCAD 的 Python 解释器执行 → 评估对几何的影响 → 根据演化状态调整后续动作（迭代循环）。

### 关键设计
1. **VLLM 作为规划器 + 工具增强范式**：VLLM 负责规划与生成，CAD 专用工具负责精确执行与几何计算。
2. **CAD 专用工具集**：草图图像参数化器、渲染模块、2D 截面生成器及其他专用例程。
3. **状态反馈闭环**：评估生成 CAD 命令对几何的影响，据此调整后续动作——弥补 VLLM 几何推理短板的关键。
4. **多模态输入**：文本查询、草图、绘制命令、3D 扫描均可处理，支持手绘转 3D、自动约束、CAD 问答、逆向工程等通用任务。

### 训练策略
无需专用训练，以预训练 VLLM + 工具调用 prompt 驱动（推理时用工具反馈迭代）。

## 实验关键数据

| 任务类型 | 示例 |
|---|---|
| 手绘图参数化 | 手绘草图→CAD 草图 |
| 视觉编辑 | 修改 CAD 模型 |
| 自动约束 | 给草图加约束 |
| CAD 问答 | "表面有几个孔？" |
| 3D 逆向工程 | 扫描→截面重建 |

在多个 CAD 基准上超越 VLLM 基线和监督式专用方法。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 工具增强显著弥补 VLLM 几何推理短板。
- 状态反馈闭环让多步 CAD 任务可靠执行。

## 亮点与洞察
- **"VLLM 规划 + 工具执行"的 Agent 范式**：让通用大模型做擅长的规划，把精确几何运算交给专用工具——这是 LLM 处理 CAD 这类精确领域任务的正确架构。
- **状态反馈闭环**：根据几何演化调整动作，实现自我纠错，是通用 CAD agent 的关键。
- **通用任务覆盖**：一个框架处理参数化/编辑/约束/问答/逆向工程多任务，超越专用模型。
- **FreeCAD 代码作为动作空间**：用开源 FreeCAD Python API 作为执行接口，实用且可扩展。

## 局限与展望
- 依赖 FreeCAD 工具集覆盖度，超出工具能力的任务受限。
- 迭代执行效率较低（多轮工具调用）。
- 复杂装配与高精度工程约束仍有挑战。

## 相关工作与启发
- **vs 专用 CAD 模型（CAD-Coder/Text2CAD）**：那些是任务专用生成模型，CAD-Assistant 是通用 agent，覆盖多任务。
- **vs Zero-to-CAD**：Zero-to-CAD 用 agentic 做数据合成，CAD-Assistant 用 agentic 做任务求解，范式相同目标不同。

## 与我的研究方向的关联

CAD-Assistant 以视觉语言大模型为规划器、CAD 工具为增强，处理文本/草图/扫描等多模态查询、生成 FreeCAD Python 代码并迭代执行，按几何反馈调整动作。对 CAD 生成与编辑，它代表「LLM 作为通用 CAD 任务求解器」的方向——生成和编辑都归约为代码生成+执行验证；理解它的工具增强与反馈闭环，对我做交互式 CAD 生成/编辑很有借鉴。

## 评分
- 新颖性: ⭐⭐⭐⭐ 通用 CAD agent + 工具增强的早期系统
- 实验充分度: ⭐⭐⭐⭐ 多基准+多任务+定性展示
- 写作质量: ⭐⭐⭐⭐ ICCV 标准
- 价值: ⭐⭐⭐⭐⭐ Agent架构对我的FEA闭环强启发

## 相关论文
- [\[ICCV 2025\] CAD-Recode: Reverse Engineering CAD Code from Point Clouds](cad_recode_reverse_engineering_cad_code_from_point_clouds.md)
- [\[arXiv 2026\] Zero-to-CAD: Agentic Synthesis of CAD Programs](../others/zero_to_cad_agentic_synthesis_of_interpretable_cad_programs_at_million.md)
