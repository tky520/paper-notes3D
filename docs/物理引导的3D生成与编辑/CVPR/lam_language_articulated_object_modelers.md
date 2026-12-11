---
title: >-
  [论文解读] LAM: 语言驱动的关节物体建模器
description: >-
  [CVPR 2026][Agent系统][USC] 用 LLM+VLM 多模块协作把"文本→关节物体生成"统一为代码生成任务：无需视觉先验或预建资产，Link Designer 推理部件层次，Geometry/Articulation Coders 写-编译-调试代码，Checkers 多轮自纠错。五类成功率 77.1%、通用类 68.2%，大幅超过 Articulate Anything(40.3/48.9)，MMD 0.0149、CLIP/BLIP/GPT-5 全面领先。
tags:
  - "CVPR 2026"
  - "物理引导的3D生成与编辑"
  - "关节物体"
  - "Agent系统"
  - "代码生成"
  - "LLM+VLM协作"
  - "自纠错"
  - "USC"
---
# LAM: Language Articulated Object Modelers

**会议**: CVPR 2026 (Open Access)
**arXiv**: 原文未提供编号（CVPR 2026 Open Access 版本）
**代码**: [gaoypeng.github.io/LAM](https://gaoypeng.github.io/LAM)
**领域**: 关节物体生成 / Agent 系统 / 代码生成
**关键词**: articulated object, 关节物体, LLM agent, VLM, 代码生成, 自纠错, Link Designer, 层次结构

## 一句话总结
南加州大学团队提出 LAM——一个用 LLM 与 VLM 多模块协作、从纯文本生成关节物体（articulated objects，如钟、键盘、摩天轮、折叠桌、剪刀、机械臂）的系统：它不依赖任何视觉先验或预建 3D 资产，而是把生成统一为"代码生成"任务，几何与关节从头协同设计；Link Designer 先推理部件的层次结构，Geometry/Articulation Coders 负责写码、编译、调试，Checkers 用多视图图像做多轮自纠错。五类物体成功率 77.1%、通用类 68.2%（Articulate Anything 仅 40.3/48.9），MMD 0.0149、GPT-5 评分 77.0%，全面 SOTA。

## 背景与动机
关节物体（由多个可相对运动的部件 link 组成，如门、抽屉、折叠家具、机器人）在机器人、嵌入式 AI、游戏、VR/AR 中无处不在，是构建可交互虚拟环境的关键。但现有生成方法要么依赖视觉先验（从已有 3D 资产或图像反推），要么只能生成静态物体，难以从纯文本"从零"构造出几何正确、关节关系合理的复杂关节物体。

代码生成为此提供了新思路：CAD 脚本（如 CadQuery、FreeCAD 宏）天然能表达部件及其层级关系，且代码是一种**结构化、可解释、可编译验证**的媒介。但直接让单个 LLM 一次性写出正确的关节物体代码很难——部件层次、几何、关节运动学需要不同专业能力。

## 核心问题
如何在没有视觉先验、没有预建 3D 资产的情况下，从一段文本生成几何与关节都正确的复杂关节物体？如何组织多个 LLM/VLM 模块协作，让"部件层次推理→几何/关节代码→编译调试→纠错"形成闭环，而不是依赖单次生成？

## 方法详解

### 整体框架
多 Agent 协作的代码生成流水线：输入文本 → **Link Designer**（推理部件 link 的层次结构）→ **Geometry Coder + Articulation Coder**（分别写几何与关节代码，编译、调试）→ **Geometry Checker + Articulation Checker**（用多视图/图像序列检查并自纠错，多轮迭代）→ 输出可渲染、可运动的关节物体。代码作为各 link 之间的结构化、可解释桥梁，保证它们之间的正确关系。

### 关键设计
1. **统一为代码生成任务**：几何与关节从零协同设计（co-designed from scratch），不依赖视觉先验或预建资产。代码是连接各 link 的结构化媒介。
2. **Link Designer（层次结构推理）**：先把物体拆解为部件的层次结构（哪些是父 link、哪些是子 link、如何层级组织），这是关节物体正确性的基础。
3. **Geometry & Articulation Coders（分工写码）**：专门的 coder 分别负责几何代码和关节代码，写完后编译、调试，能捕获语法/运行错误。
4. **Geometry & Articulation Checkers（多轮自纠错）**：用多视图图像、图像序列等视觉反馈检查生成结果，驱动多轮迭代修正；几何 checker 支持 2D/3D 混合检查。
5. **多模型协作**：不同模块可选用不同最强模型（如 Link Designer 用 GPT-4o、Geometry Coder 用 Gemini-2.5-pro、Articulation Coder 用 o3），发挥各自优势。

### 训练/推理策略
提供 zero-shot 与 finetuned 两种设置；带 `*` 的 LAM* 为完整系统（多模块最优配置 + 多轮检查）。

## 实验关键数据

| 方法 | 五类成功率(%) | 通用类成功率(%) |
|---|---|---|
| Real2Code | 13.5 | - |
| URDFormer | - | 14.6 |
| Articulate Anything | 40.3 | 48.9 |
| LAM* | **77.1** | **68.2** |
| LAM (zero-shot) | 36.8 | 44.3 |
| LAM (finetuned) | 51.6 | 49.6 |

**视觉质量（CLIP/BLIP/GPT-5 评分）**

| 方法 | CLIP↑ | BLIP↑ | GPT-5↑ |
|---|---|---|---|
| CAGE | 27.65 | 53.92 | 53.9% |
| SINGAPO | 30.43 | 56.21 | 58.8% |
| Articulate Anything | 28.23 | 56.99 | 65.3% |
| LAM* | **31.94** | **63.76** | **77.0%** |
| LAM (zero-shot) | 27.63 | 55.92 | 66.1% |
| LAM (finetuned) | 29.55 | 58.38 | 69.3% |

**分布质量（MMD↓ / COV↑ / 1-NNA↓）**

| 方法 | MMD↓ | COV↑ | 1-NNA↓ |
|---|---|---|---|
| CAGE | 0.0193 | 0.6064 | 0.5319 |
| ArtFormer | 0.0292 | 0.5213 | 0.5266 |
| ArtFormer-PR | 0.0214 | 0.6400 | 0.3950 |
| LAM* | **0.0149** | **0.6871** | **0.3599** |

**Checker 消融（成功率）**

| Geometry Checker | Articulation Checker | Max Iter | Acc↑ |
|---|---|---|---|
| ✗ | ✗ | - | 50.6% |
| ✓ | ✗ | - | 61.4% |
| ✗ | ✓ | 1 | 56.6% |
| ✓ | ✓ | 1 | 66.3% |
| ✓ | ✓ | 3 | **75.9%** |

**Checker 类型消融**

| Geometry Checker 类型 | Multi-View | Images Sequence | Acc↑ |
|---|---|---|---|
| 2D | ✗ | ✗ | 60.2% |
| 2D | ✓ | ✗ | 65.1% |
| 2D | ✓ | ✓ | 71.1% |
| 3D | ✓ | ✓ | 62.7% |
| **2D & 3D** | ✓ | ✓ | **75.9%** |

**不同模型组合（Acc↑）**

| Link Designer | Geometry Coder | Articulation Coder | Acc↑ |
|---|---|---|---|
| GPT-4o | GPT-4o | GPT-4o | 53.8% |
| o3 | Gemini-2.5-pro | GPT-4o | 66.3% |
| GPT-4o | Gemini-2.5-pro | o3 | 75.9% |
| GPT-4o | Claude-4.1-Opus | o3 | **80.7%** |

### 要点
- 成功率：五类 77.1% / 通用 68.2%，约为 Articulate Anything 的 2 倍，接近翻倍提升。
- 自纠错收益显著：无 Checker 50.6% → 双 Checker 3 轮 75.9%（+25.3 点）。
- 视觉反馈很关键：加入多视图 + 图像序列后 2D Checker 从 60.2% → 71.1%；2D&3D 混合最佳 75.9%。
- 模型分工有价值：最优组合（GPT-4o + Claude-4.1-Opus + o3）达 80.7%，比全用 GPT-4o(53.8%) 高 27 点。

## 亮点 / 我学到了什么
- **"代码即结构化桥梁"**：代码不仅可编译验证，还能显式表达部件 link 之间的层次与关节关系——这比隐式 latent 更适合需要精确结构的关节物体。
- **多 Agent 分工 + 最强模型路由**：Link Designer/Geometry Coder/Articulation Coder 各司其职，且可为不同子任务选不同模型（80.7% vs 全 GPT-4o 53.8%）——"让每个模块用最擅长的模型"是 agentic 系统的核心杠杆。
- **编译-调试-视觉检查闭环**：从"写一次"变成"写→编译→渲染→多视图检查→修正"的多轮循环，自纠错带来 +25 点成功率——验证比生成更重要。
- **2D+3D 混合视觉反馈最优**：纯 3D checker 反而不如 2D 多视图 + 2D&3D 混合，说明多角度 2D 渲染对检查关节关系更直观有效。

## 局限与展望
- 依赖多个商业大模型 API（GPT/Claude/Gemini/o3），成本与延迟较高，且结果受模型版本影响（组合不同差异达 27 点）。
- 成功率 77.1% 意味着仍有约 1/4 失败，复杂关节（多自由度、嵌套层级）仍是挑战。
- 生成的关节是"运动学合理"还是"物理可制造"未充分验证；未涉及装配公差、材料强度等工程约束。
- zero-shot(36.8%) 与完整系统(77.1%) 差距大，说明系统能力主要来自模块协作而非单模型基座。

## 与相关工作的对比
- **vs Articulate Anything**：成功率 77.1/68.2 vs 40.3/48.9，视觉质量 GPT-5 77.0% vs 65.3%，全面领先——LAM 用代码 + agent 协作替代其视觉先验路径。
- **vs CAGE / SINGAPO（优化类）**：MMD 0.0149 vs ~0.019-0.030，COV 0.6871 更高，分布覆盖与保真度都更好。
- **vs URDFormer / Real2Code**：那些依赖真实数据/视觉输入，LAM 纯文本从零生成，成功率大幅提升。
- **vs CAD-Coder / CAD-Assistant（代码类 CAD agent）**：同为代码生成范式，但 LAM 聚焦关节物体的层次结构与运动学，并有专门的视觉自纠错闭环。

## 与我的研究方向的关联
- **关节物体与家具结构高度重合**：折叠桌、旋转椅、抽屉柜等都是关节/可动家具，LAM 的 Link Designer（部件层次）思路可用于我 DSO-v2 家具数据集中的可装配、可活动结构生成。
- **代码生成 + 自纠错 → 结构可制造性闭环**：我可以借鉴其"写码→编译→检查→修正"闭环，把检查器换成 FEA 结果（强度/刚度是否达标），做"生成→仿真→反馈修正"的家具结构设计 agent。
- **多模型路由对 agentic CAD 有启发**：我在设计 DPO 数据 pipeline 时，可用不同模型分别负责几何、参数、结构校验，而非单一模型包办。
- **2D+3D 混合检查思路**：可迁移到我的 8 视角家具数据一致性检查——结合多视图渲染与网格几何双重验证。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个无视觉先验、纯代码生成的关节物体 agent 系统
- 实验充分度: ⭐⭐⭐⭐⭐ 成功率/视觉质量/分布质量 + 多组消融 + 模型组合对比
- 写作质量: ⭐⭐⭐⭐ CVPR 标准，系统图与消融表完整
- 对我的价值: ⭐⭐⭐⭐ 可动家具 + 生成-仿真闭环 + 多模型路由，与我的 agentic CAD 方向契合

## 相关论文
- [\[CVPR 2026\] ArtiCAD: Articulated CAD Assembly Design via Multi-Agent Code Generation](../others/articad_articulated_cad_assembly_design_via_multi_agent_code_generation.md)
- [\[ICLR 2025\] Articulate Anything: Automatic Modeling of Articulated Objects](../ICLR/articulate_anything_automatic_modeling_of_articulated_objects_via_a.md)
- [\[ICCV 2025\] CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers](../ICCV/cad_assistant_tool_augmented_vllms_as_generic_cad_task_solvers.md)
- [\[AAAI 2026\] NURBGen: High-Fidelity Text-to-CAD via LLM-Driven NURBS Modeling](../AAAI/nurbgen_high_fidelity_text_to_cad_generation_through_llm_driven_nurbs.md)
