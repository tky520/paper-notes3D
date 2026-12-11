---
title: >-
  [论文解读] FutureCAD: LLM 程序生成 + 文本化 B-Rep 图元 grounding 的高保真 CAD 生成
description: >-
  [ICML 2026][参数-BRep融合][复旦大学] 针对参数化建模与 B-Rep 合成"范式割裂"（倒角圆角需选 B-Rep 图元但设计历史里没有）提出 FutureCAD：生成可执行 CadQuery 脚本 + 文本查询机制让 LLM 用自然语言指定几何选择，BReGround transformer 将其 grounding 到目标图元；配真实 CAD 数据集 + SFT 打底 RL 提泛化。Median CD 14.68、IR 1.01，图元 grounding F1 21.51→50.23，超 CADFusion/CAD-LLaMA/Cadrille。
tags:
  - "ICML 2026"
  - "物理引导的3D生成与编辑"
  - "B-Rep grounding"
  - "CadQuery"
  - "参数化与BRep融合"
  - "强化学习"
  - "文本查询"
  - "倒角圆角"
  - "复旦大学"
---
# Towards High-Fidelity CAD Generation via LLM-Driven Program Generation and Text-Based B-Rep Primitive Grounding

**会议**: ICML 2026
**arXiv**: [2603.11831](https://arxiv.org/abs/2603.11831)
**代码**: [github.com/JohanStackk/FutureCAD](https://github.com/JohanStackk/FutureCAD)
**领域**: CAD 生成 / 程序合成 / 图元 grounding
**关键词**: FutureCAD, BReGround, B-Rep primitive grounding, CadQuery, 文本查询, SFT+RL, 倒角圆角, 参数化-BRep 融合

## 一句话总结
复旦大学团队提出 FutureCAD——针对"参数化建模"与"B-Rep 合成"两大范式的割裂（高级操作如倒角圆角需要选择 B-Rep 图元，但图元不在参数化设计历史中；B-Rep 又缺参数结构与设计意图），用 LLM 生成可执行 CadQuery 脚本，并引入**文本化查询机制**：LLM 用自然语言（如"主体法兰与点之间的过渡区边"）指定几何选择，BReGround transformer 把文本 grounding 到目标图元；配真实 CAD 数据集，先 SFT 打底再 RL 提泛化。Median CD 14.68、IR 低至 1.01，图元选择 F1 从 21.51 提升到 50.23，全面超越 CADFusion、CAD-LLaMA、Cadrille。

## 背景与动机
CAD 生成有两大范式：
- **参数化建模**：把 CAD 表示为参数操作序列，可解释、可编辑，但**不支持倒角/圆角等依赖 B-Rep 图元的高级操作**（图元不在设计历史里）；
- **B-Rep 合成**：直接建模几何与拓扑，克服上述问题，但牺牲了参数结构与设计意图，模型难以复用。

在现代特征 CAD 系统中，二者本应**紧密交织**：B-Rep 在特征执行中增量构建，高级操作在执行时从瞬时 B-Rep（transient B-Rep）里显式选择图元。这种紧耦合正是实现复杂工业产品设计的基础，但现有 AI 方法把它人为割裂了。FutureCAD 要弥合这一范式鸿沟。

## 核心问题
如何让 LLM 生成的 CAD 程序既能保留参数化的可编辑性，又能在需要时精确选择 B-Rep 图元以支持倒角圆角等高级操作？如何用自然语言指定几何选择，并将其准确 grounding 到目标图元？

## 方法详解

### 整体框架
FutureCAD = LLM 程序生成 + 基于文本的 B-Rep 图元 grounding（BReGround）：
1. LLM 根据文本描述生成 CadQuery 脚本（含 revolve/extrude/chamfer/fillet 等操作）；
2. 当操作需要选择几何图元时，LLM 用自然语言文本查询指定（如"凹陷中心的边界环"、"过渡区分布的边"）；
3. BReGround transformer 把文本查询 grounding 到瞬时 B-Rep 上的目标图元（边/面/环），完成选择；
4. CAD kernel 执行脚本得到最终模型。
训练：构建真实 CAD 数据集 → SFT 建立基础生成能力 → RL 提升泛化。

### 关键设计
1. **参数 + B-Rep 融合**：既生成参数化脚本（可编辑），又通过 grounding 支持依赖 B-Rep 图元的高级操作，弥合范式割裂。
2. **文本化查询机制（核心创新）**：让 LLM 用自然语言指定几何选择，而非坐标或离散 token——更符合 LLM 的语言能力，也更容易泛化。
3. **BReGround transformer**：专门的 grounding 模块，把文本查询对齐到 B-Rep 图元，是文本查询能落地的关键。图 1 展示了 `model.fillet(cq.Query("..."))` 这种"自然语言作为查询参数"的形式。
4. **SFT + RL 两阶段**：SFT 建立基本 CAD 生成能力，RL（强化学习）提升泛化——消融显示 w/o BRepGround 时 IR 高达 8.29，完整模型降到 1.01。
5. **真实 CAD 数据集**：构建包含真实世界 CAD 模型的新数据集，支撑训练。

### 训练策略
先 SFT 学习"文本→CadQuery 脚本 + 文本查询"的基础能力，再用 RL 优化指导来执行正确性与泛化。

## 实验关键数据

**主结果（FutureCAD 数据集 + Fusion360 域外，节选）**

| 方法 | Advanced G-F1↑ | Adv Median CD↓ | Adv IR↓ | Standard G-F1↑ | Std Median CD↓ | Std IR↓ | OOD G-F1↑ | OOD Median CD↓ | OOD IR↓ |
|---|---|---|---|---|---|---|---|---|---|
| CAD-Translator | - | - | - | 79.08 | 94.23 | 3.57 | 76.82 | 159.98 | 3.86 |
| Text2CAD | - | - | - | 81.39 | 77.65 | 1.90 | 80.24 | 112.77 | 3.56 |
| Text-to-CadQuery | - | - | - | 87.04 | 109.83 | 8.38 | 84.36 | 188.88 | 11.70 |
| cadrille | - | - | - | 84.13 | 71.89 | 2.57 | 84.53 | 143.04 | 5.02 |
| CADFusion† | 79.02 | 54.14 | 50.60 | 91.91 | 42.61 | 10.76 | 89.32 | 41.48 | 12.15 |
| CAD-LLaMA† | 80.05 | 50.16 | 46.60 | 91.38 | 37.47 | 5.30 | 90.15 | 39.27 | 8.13 |
| **FutureCAD** | **80.54** | **31.12** | **1.01** | 90.39 | **14.68** | **0.91** | 90.34 | **17.01** | **1.00** |

> 关键：FutureCAD 的 IR（无效/失败率）低至 ~1%，而 CADFusion/CAD-LLaMA 高达 46-50——grounding 让生成几乎都能成功执行。

**图元 grounding 性能（Recall / mAP / F1）**

| 方法 | Recall@3↑ | Recall@5↑ | Recall@10↑ | mAP↑ | F1↑ |
|---|---|---|---|---|---|
| LLM-Query | - | - | - | - | 21.51 |
| CLIP-DE | 51.81 | 62.57 | 75.01 | 57.53 | 31.05 |
| Late Fusion | 51.43 | 63.55 | 76.72 | 58.18 | 43.32 |
| **Ours (BReGround)** | **56.39** | **65.86** | **78.47** | **63.07** | **50.23** |

**消融（SFT / w/o BRepGround / 完整）**

| 方法 | G-F1↑ | R-F1↑ | Median CD↓ | Mean CD↓ | IR(%)↓ |
|---|---|---|---|---|---|
| SFT only | 79.82 | 91.44 | 44.00 | 85.15 | 42.67 |
| w/o BRepGround | 80.36 | 82.22 | 38.50 | 76.01 | 8.29 |
| **Ours** | **80.54** | **85.35** | **31.12** | **71.39** | **1.01** |

### 要点
- IR 断崖式下降：从 SFT 的 42.67% 到 1.01%，BReGround 让程序几乎都能正确执行。
- CD 显著降低：Standard Median CD 14.68，远低于 CADFusion 42.61、CAD-LLaMA 37.47。
- grounding 质量：F1 从纯 LLM 查询 21.51 → 50.23，证明专门的 BReGround 模块价值巨大。
- 域外泛化好：Fusion360 OOD 上 G-F1 90.34、IR 1.00，说明 RL + grounding 的泛化能力。

## 亮点 / 我学到了什么
- **弥合范式割裂比选边站更重要**：不纠结"参数化 vs B-Rep"，而是让二者协同——参数化脚本管结构与可编辑性，B-ReGround 管图元选择，这是解决复杂 CAD 的正确方向。
- **自然语言作为"查询接口"**：让 LLM 用文本指定几何选择（而非坐标/索引），充分发挥 LLM 语言优势，也更接近人类设计师的表达方式——`fillet(cq.Query("..."))` 是很优雅的设计。
- **专门的 grounding 模块是落地关键**：纯 LLM 查询 F1 仅 21.51，加 BReGround 后 50.23——复杂视觉-符号对齐任务需要专门模块，不能全靠 LLM。
- **IR 是最有说服力的指标**：从 42.67%→1.01% 说明大量"看起来不错"的生成其实根本执行失败——可编译/可执行率应是一等指标。

## 局限与展望
- grounding 依赖瞬时 B-Rep 的质量，若前面脚本已产生错误几何，grounding 会在错误 B-Rep 上选择。
- 文本查询的歧义性（如"较大的边"）仍可能 grounding 错误，F1 50.23 还有提升空间。
- 依赖 CadQuery 表达，跨 CAD 内核迁移需适配。
- 数据来自真实 CAD，但覆盖的操作种类与复杂度边界未充分说明。

## 与相关工作的对比
- **vs CADFusion / CAD-LLaMA（同类 SFT 方法）**：CD 大幅降低（14.68 vs 42.61/37.47），IR 从 ~50% 降到 1%。
- **vs Text2CAD / CAD-Translator（命令序列）**：支持倒角圆角等高级操作，IR 更低。
- **vs Text-to-CadQuery / cadrille（代码生成）**：同为 CadQuery，FutureCAD 靠 grounding 解决实体选择，CD/IR 更优。
- **vs Pointer-CAD（同为实体选择）**：Pointer-CAD 用离散 Pointer 选候选，FutureCAD 用文本查询 + BReGround grounding——前者紧凑后者灵活，殊途同归。

## 与我的研究方向的关联
- **倒角圆角 = 应力集中的关键**：我的家具结构 FEA 分析中，圆角半径直接影响应力集中系数——FutureCAD 能生成并精确定位倒角圆角，对生成"工程合理的家具零件"至关重要。
- **IR（可执行率）→ 可网格化率**：IR 1% 意味着几乎都能被 CAD kernel 编译成有效实体——这正是我 fTetWild 网格化链路需要的，无效实体无法划分四面体网格。
- **文本查询 grounding 可用于结构参数指定**：我可以用自然语言指定"桌腿与桌面的连接边"做倒角，BReGround 式模块把它定位到具体图元——比手工索引边更适合自动化结构优化流水线。
- **SFT+RL 训练范式对接 DPO 数据**：我在做结构强度 DPO 训练数据，FutureCAD 的"SFT 打底 + RL 提泛化"两阶段，以及用 IR/几何指标作为奖励信号，可直接借鉴。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个文本化 B-Rep 图元 grounding + 参数/B-Rep 融合框架
- 实验充分度: ⭐⭐⭐⭐⭐ 多数据集 + 域外 + grounding 专项 + 消融
- 写作质量: ⭐⭐⭐⭐ ICML 标准，范式割裂问题分析透彻
- 对我的价值: ⭐⭐⭐⭐⭐ 倒角圆角 + 可网格化率 + SFT+RL，直击我的 FEA 与 DPO 链路

## 相关论文
- [\[CVPR 2026\] Pointer-CAD: Unifying B-Rep and Command Sequences](../CVPR/pointer_cad_unifying_b_rep_and_command_sequences_via_pointer_based.md)
- [\[ECCV 2026\] Pointer-CAD v2: Dimension-Aware Parametric Precision](../ECCV/pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware.md)
- [\[ICML 2026\] GIFT: Bootstrapping Image-to-CAD via Geometric Feedback](gift_bootstrapping_image_to_cad_program_synthesis_via_geometric_feedback.md)
- [\[AAAI 2026\] ReCAD: Reinforcement Learning Enhanced Parametric CAD Generation](../AAAI/recad_reinforcement_learning_enhanced_parametric_cad_model_generation.md)
