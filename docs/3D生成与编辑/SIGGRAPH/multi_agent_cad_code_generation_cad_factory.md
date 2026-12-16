---
title: >-
  [论文解读] CAD-Factory: 面向语言驱动 CAD 建模的多智能体程序生成
description: >-
  [SIGGRAPH 2026][多智能体][北理工/NTU] 把 CAD 建模从"扁平文本生成"重构为"结构化程序合成"：提出解耦结构拓扑与参数实例化的层次化 CAD 程序表示，采用 manager-programmer-reviewer（规划-编码-审查）多智能体架构；支持直接建模、语言引导编辑、无条件/多样探索。ACC_ast 82.81、F1 76.06、MCD 2.90，全面碾压 GPT-4/Claude-4/Text2CAD/CADFusion。
tags:
  - "SIGGRAPH 2026"
  - "3D生成与编辑"
  - "多智能体"
  - "结构化程序合成"
  - "CAD-Factory"
  - "层次化表示"
  - "规划-编码-审查"
  - "北理工"
  - "NTU"
---
# Multi-Agent CAD Code Generation (CAD-Factory)

**会议**: SIGGRAPH 2026
**arXiv**: 原文未提供编号（SIGGRAPH 2026 Conference Papers）
**代码**: DOI 10.1145/3799902.3811067（代码未明确给出）
**领域**: CAD 生成 / 多智能体 / 程序合成
**关键词**: CAD-Factory, 多智能体, 结构化程序合成, 层次化表示, manager-programmer-reviewer, 结构拓扑, 参数实例化

## 一句话总结
北京理工大学与南洋理工大学提出 CAD-Factory——把现有 LLM-based CAD 方法"把建模当扁平文本生成"的做法，重构为**结构化程序合成**：核心贡献是一个新的问题建模 + 可学习的层次化 CAD 程序表示（把结构拓扑与参数实例化解耦），并采用 manager-programmer-reviewer 多智能体架构（规划 agent 推断程序层次、编码 agent 初始化符号与数值参数、评估模块强制结构有效性与几何可行性）；支持直接程序合成、语言引导编辑、无条件/多样设计探索。ACC_ast 82.81、F1 76.06、MCD 2.90、JSD 1.18，全面超越通用 LLM（GPT-4/Claude-4）与任务专用方法（Text2CAD/CADFusion）。

## 研究背景与动机
**领域现状与现有痛点**：
LLM 让自然语言自动建模成为可能，但现有方法常把 CAD 建模当作**扁平的文本生成**，忽略了 CAD 程序固有的层次结构与几何约束。CAD 程序本质是层次化的（part → sketch → face → loop → curve，参数附着其上），且有严格的几何/拓扑约束。扁平生成难以捕捉这种结构，导致合法性差、约束不一致。

同时，多智能体（多个专职 agent 协作）在复杂任务上展现出优势。CAD-Factory 想把二者结合：用结构化表示 + 多智能体协作，实现结构感知的推理与约束一致的生成。

**核心问题与本文思路**：
如何把 CAD 生成建模为结构化程序合成，显式捕捉 CAD 程序的层次结构与参数语义？如何用多智能体架构实现结构感知推理、约束一致生成，并支持建模/编辑/探索多种应用？


## 方法详解

### 整体框架
CAD-Factory 是语言驱动的 CAD 生成系统（图 1），将自然语言翻译为可解释、可编辑的参数化 CAD 程序。核心两块：
1. **层次化 CAD 程序表示**：解耦结构拓扑（程序层次骨架）与参数实例化（符号/数值参数）；
2. **manager-programmer-reviewer 多智能体架构**：规划 agent 推断程序层次 → 编码 agent 初始化符号与数值参数 → 评估模块强制结构有效性与几何可行性。

### 关键设计
1. **结构化程序合成建模（核心）**：不再把 CAD 当扁平文本，而是建模为有层次、有约束的结构化程序。
2. **层次化表示 token 体系**：定义专门的 token 类别——特殊 token（`<|SOC|>`/`<|EOC|>`/`<|part|>`）、坐标 token（`<|coord|>`/`<|euler|>`/`<|trans|>`）、草图 token（`<|sketch|>`/`<|face|>`/`<|loop|>`/`<|line|>`/`<|arc|>`/`<|circle|>`）、拉伸 token（`<|extrusion|>`/`<|operation|>`/`<|New|>`/`<|Join|>`/`<|Cut|>`/`<|Inter|>`）——显式编码层次结构。
3. **多智能体分工**：manager（规划层次）、programmer（编码参数）、reviewer（评估有效性/可行性）——结构感知推理 + 约束一致生成。图 1 展示了 Planning/Coding/Evaluation/Rendering 的任务专用 agent 协作。
4. **多应用扩展**：直接程序合成（modeling）、语言引导编辑（editing）、多样/无条件设计探索（exploration）——同一系统自然延伸。

### 损失函数 / 训练策略策略
多智能体协作推理：规划→编码→评估的流水线，评估模块提供反馈保证结构与几何有效性。

## 实验关键数据

**主结果（两个 benchmark，节选）**

Benchmark 1:

| 方法 | ACC_ast↑ | F1↑ | MCD↓ | MMD↓ | JSD↓ |
|---|---|---|---|---|---|
| GPT-4 | 47.40 | 31.69 | 25.66 | 3.44 | 16.70 |
| Gemini-1.5 | 47.15 | 36.19 | 37.75 | 4.93 | 17.94 |
| DeepSeek-V3 | 39.89 | 35.94 | 21.85 | 4.18 | 11.57 |
| Claude-4 | 54.36 | 33.79 | 19.03 | 3.51 | 11.03 |
| 3D-Premise | 45.31 | 36.92 | 25.41 | 3.65 | 8.75 |
| CADVerify | 44.49 | 37.08 | 21.95 | 3.22 | 9.77 |
| Text2CAD | 75.18 | 51.96 | 22.99 | 2.95 | 9.56 |
| CADFusion | 56.24 | 48.72 | 12.35 | 3.19 | 8.30 |
| **CAD-Factory** | **82.81** | **76.06** | **2.90** | **1.22** | **1.18** |

Benchmark 2（节选）：

| 方法 | ACC_ast↑ | F1↑ | MCD↓ |
|---|---|---|---|
| GPT-4 | 45.85 | 36.48 | 22.75 |
| Claude-4 | 46.44 | 36.16 | 19.64 |
| 3D-PreMise | 46.77 | 41.84 | 20.01 |
| Text2CAD | 58.13 | 36.30 | 24.76 |
| CADFusion | 45.35 | 38.17 | 22.59 |
| **CAD-Factory** | （显著领先） | - | - |

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- ACC_ast 82.81，比最强基线 Text2CAD(75.18) 高 7.6 点，比 GPT-4(47.40) 高 35 点。
- F1 76.06，几乎是 Text2CAD(51.96) 的 1.5 倍、GPT-4(31.69) 的 2.4 倍。
- MCD 2.90、JSD 1.18，几何/分布指标全面最优且数值极低——生成质量与分布覆盖俱佳。
- 多智能体 + 结构化表示，让任务专用小系统全面碾压通用大模型（GPT-4/Claude-4/DeepSeek-V3）。

## 亮点与洞察
- **"把问题重新建模"胜过堆模型**：CAD-Factory 的核心不是更大模型，而是把"扁平文本生成"重新定义为"结构化程序合成"——问题建模的正确性往往决定上限。
- **解耦结构拓扑与参数实例化**：这是层次化表示的关键——先定骨架（哪些 part/sketch/loop）再填参数，既利于结构推理也利于参数控制，与我关注的"结构-参数分离"思路一致。
- **manager-programmer-reviewer 分工明确**：规划/编码/审查各司其职，尤其 reviewer 强制有效性与可行性，把"生成后校验"变成"生成中约束"——多智能体的价值在于职责分离而非简单堆叠。
- **一套系统支持建模/编辑/探索**：结构化表示的通用性让同一框架自然扩展到多种应用，这是好表示带来的红利。

## 局限与展望
- 多智能体架构推理成本与延迟较高，步骤多。
- 依赖 LLM 的规划能力，层次推断错误会传导到后续编码。
- F1 极高但需确认在更复杂/真实工业模型上的泛化（benchmark 偏向合成数据）。
- 编辑与探索应用的实验深度不如主建模任务充分。

## 相关工作与启发
- **vs GPT-4/Claude-4/DeepSeek-V3（通用 LLM）**：ACC_ast 82.81 vs 47-54，结构化表示 + 多智能体远胜通用模型。
- **vs Text2CAD（任务专用）**：F1 76.06 vs 51.96，MCD 2.90 vs 22.99——结构化程序合成全面领先扁平序列。
- **vs CADFusion**：F1 76.06 vs 48.72，JSD 1.18 vs 8.30。
- **vs LAM/CAD-Assistant（agent 类）**：同为多智能体，CAD-Factory 更强调层次化表示与结构-参数解耦。

## 与我的研究方向的关联

- **多智能体 = 复杂 CAD 生成的可扩展架构**：CAD-Factory 的「规划—编码—审查」分工，为生成带丰富操作（布尔、倒角、阵列）的可编辑 CAD 提供了范式——单一模型很难同时兼顾设计规划、代码正确性与几何有效性，多 Agent 各司其职更易扩展。
- **reviewer → CAD 有效性校验**：它的审查模块可用 CAD 内核的可执行性 / 几何有效性检查来强化，做「生成中校验」的可编辑 CAD 生成，比生成后再修补更高效；这正是提升生成可用率的关键。
- **层次化 token 表示**：用层次 token 表达 CAD 命令的部件结构，比扁平序列更能保留设计语义，对长序列 CAD 生成的稳定性有借鉴。
- **结构-参数解耦**：其表示把「结构骨架」与「参数」分开，对参数化 CAD 的可控编辑很有价值——固定拓扑、只改参数的编辑模式正需要这种解耦。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 结构化程序合成建模 + 层次化表示 + 多智能体架构
- 实验充分度: ⭐⭐⭐⭐⭐ 两 benchmark + 多类基线 + 全指标领先
- 写作质量: ⭐⭐⭐⭐ SIGGRAPH 标准，系统架构图清晰
- 价值: ⭐⭐⭐⭐⭐ 结构-参数解耦 + reviewer 校验 + 多智能体，直击我的结构优化核心

## 相关论文
- [\[CVPR 2026\] LAM: Language Articulated Object Modelers](../CVPR/lam_language_articulated_object_modelers.md)
- [\[ICLR 2026\] CAD-Tokenizer: Modality-Specific Tokenization](../ICLR/cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)
- [\[ICCV 2025\] CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers](../ICCV/cad_assistant_tool_augmented_vllms_as_generic_cad_task_solvers.md)
- [\[AAAI 2025\] CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning](../AAAI/cad_gpt_synthesising_cad_construction_sequence_with_spatial_reasoning.md)
