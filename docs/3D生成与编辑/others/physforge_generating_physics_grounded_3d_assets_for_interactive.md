---
title: >-
  [论文解读] PhysForge: 为交互式虚拟世界生成物理接地的 3D 资产
description: >-
  [arXiv 2026][腾讯混元/HKU][物理接地+关节一致性] 针对现有 3D 生成只重静态几何、忽略交互所需功能属性的问题，提出解耦两阶段框架 + PhysDB（15 万资产、四层物理标注）：VLM 作"物理架构师"规划层级物理蓝图（材料/功能/运动学约束），物理接地扩散模型经 KineVoxel Injection(KVI) 实现蓝图并合成保真几何+精确关节参数。CD 9.21 vs PhysXGen 9.81；绝对尺度误差 11.04cm vs 25.83cm；关节轴误差 0.101 vs Articulate anything 0.608；部件 IoU 53.74 优于 OmniPart 52.92。
tags:
  - "arXiv 2026"
  - "3D生成与编辑"
  - "PhysForge"
  - "腾讯混元"
  - "物理接地"
  - "PhysDB"
  - "KineVoxel Injection"
  - "关节一致性"
  - "扩散模型"
---
# PhysForge: Generating Physics-Grounded 3D Assets for Interactive Virtual World

**arXiv**: [2605.05163](https://arxiv.org/abs/2605.05163) · 项目页: [hku-mmlab.github.io/PhysForge](https://hku-mmlab.github.io/PhysForge/)
**作者**: Yunhan Yang, Chunshi Wang, Junliang Ye, Yang Li, Zanxin Chen, Zehuan Huang, Yao Mu, Zhuo Chen, Chunchao Guo, Xihui Liu（HKU / 腾讯混元 / ZJU / THU / SJTU / BUAA）
**领域**: 物理接地 3D 生成 / 关节化资产 / 具身智能
**关键词**: PhysForge, PhysDB, hierarchical physical blueprint, KineVoxel Injection, VLM planner, joint parameters, simulation-ready

## 一句话总结
PhysForge（腾讯混元 + HKU 等）提出**解耦两阶段框架**生成物理接地 3D 资产：①VLM 作为"物理架构师"从单图规划**层级物理蓝图**（材料、功能、运动学约束）；②物理接地扩散模型通过 **KineVoxel Injection（KVI）** 把蓝图实现为高保真几何 + 精确关节参数。支撑它的是 **PhysDB**——15 万资产、四层物理标注的大规模数据集。结果：几何 CD 9.21（PhysXGen 9.81）、尺度误差 11.04cm（PhysXGen 25.83cm）、关节轴误差 0.101（Articulate anything 0.608），产出"可直接进仿真"的交互式资产。

## 背景与动机
物理接地的 3D 资产是交互虚拟世界与具身 AI 的关键瓶颈。现有方法主要关注静态几何，忽略交互所需的功能属性（affordance、状态机、材料、质量、关节）。作者的核心主张：**交互式资产生成必须根植于功能逻辑与层级物理（functional logic + hierarchical physics）**——不是给几何附加标签，而是先有物理/功能设计，再实现几何。这与 PhysX-3D、Instruct-Particulate 一脉相承，但 PhysForge 更强调"VLM 规划 → 扩散实现"的解耦。

## 核心问题
如何从单张图像生成同时具备高保真几何、正确物理属性与精确关节参数、且可直接用于仿真的 3D 资产？

## 方法详解

### 数据基础：PhysDB
- **150,000 个资产**，带**四层物理标注**（功能、材料、运动学、交互适用性等，如图 1 中的 Label / Materials / Mass / StateMachine / AtomicAffordances）；
- 为大规模训练提供物理监督。

### 阶段一：VLM 作为"物理架构师"
- 输入单张图像，VLM 规划**层级物理蓝图（Hierarchical Physical Blueprint）**；
- 蓝图定义：材料约束、功能约束、运动学约束——即"这个物体应该由什么构成、有哪些功能、哪些部件可动"；
- 这是"先功能设计、后几何实现"的解耦关键。

### 阶段二：物理接地扩散模型 + KVI
- 按蓝图合成高保真几何；
- **KineVoxel Injection（KVI）**： novel 机制，把关节/运动学参数显式注入体素生成过程——使关节轴、枢轴等参数与几何**联合生成且一致**，而非事后拟合。

### 输出
- 部件几何（图 1a 不同颜色区分）；
- 部件物理属性（图 1b 文本标签：材料、质量、功能、affordance、状态机）；
- 可动部件的运动学参数（图 1c 箭头指示关节轴）。

## 实验关键数据

**与 PhysXGen / TRELLIS 对比（合成与真实两域）**

| Method | CD ↓ | F1-0.1 ↑ | Absolute scale (cm) ↓ | Material ↓ | Affordance ↓ | Description ↑ |
|---|---|---|---|---|---|---|
| TRELLIS | 10.10 | 86.53 | — | — | — | — |
| PhysXGen | 9.81 | 87.91 | 25.83 | 1.59 | 3.69 | 0.38 |
| **PhysForge** | **9.21** | **89.24** | **11.04** | **0.81** | **1.22** | **0.87** |

| Method（真实域） | CD ↓ | F1-0.1 ↑ | Absolute scale (m) ↓ | Material ↓ | Function ↑ | Interaction ↑ |
|---|---|---|---|---|---|---|
| TRELLIS | 24.32 | 68.19 | — | — | — | — |
| PhysXGen | 25.30 | 65.79 | 1.08 | 1.44 | 0.36 | 0.34 |
| **PhysForge** | **22.89** | **70.51** | **0.37** | **0.43** | **0.83** | **0.96** |

> 尺度误差降 57%（25.83→11.04 cm）、affordance 误差降 67%（3.69→1.22）、几何 CD 也更好——"物理规划前置"没有牺牲几何，反而互相增益。

**部件分割**

| Method | Voxel recall ↑ | Voxel IoU ↑ | Bbox IoU ↑ |
|---|---|---|---|
| PartField | 69.65 | 46.04 | 37.33 |
| OmniPart | 73.79 | 52.92 | 41.66 |
| **PhysForge** | **77.16** | **53.74** | **42.95** |

**关节参数预测**

| Method | CD ↓ | Clip-Sim ↑ | Joint-Axis-Err ↓ | Joint-Pivot-Err ↓ |
|---|---|---|---|---|
| Articulate anything | 23.31 | 0.87 | 0.608 | 0.257 |
| Singapo | 21.10 | 0.85 | 0.241 | 0.153 |
| URDFormer | 25.42 | 0.84 | 0.781 | 0.652 |
| PhysForge (w/o joint type emb) | 10.73 | 0.90 | 0.157 | 0.132 |
| PhysForge (w/o kinetics enc) | 11.31 | 0.89 | 0.158 | 0.117 |
| **PhysForge** | **10.21** | **0.93** | **0.101** | **0.071** |

> 关节轴/枢轴误差大幅低于所有基线，消融证明 joint type embedding 与 kinetics encoding 都有贡献。

## 亮点 / 我学到了什么
- **"功能逻辑先于几何"**：VLM 先规划蓝图、扩散再实现——这是从"生成后打标签"到"按物理设计生成"的范式转变。
- **KVI 实现几何-关节联合一致性**：把运动学参数注入体素生成过程，避免"几何生成完再拟合关节"的错位。
- **数据先行的规模效应**：15 万四层标注资产（PhysDB）是模型能力的地基——与 PhysXNet、Instruct-Particulate 的数据引擎思路一致。
- **物理属性与几何互相增益**：几何 CD 反而下降，说明物理先验不是负担而是约束，缩小了生成空间。

## 局限与展望
- 单一图像输入，对遮挡/复杂场景的蓝图规划可靠性未深入验证。
- VLM 蓝图的错误会级联到几何（两阶段误差传播）。
- 物理属性精度虽领先但与真实仿真仍有差距。

## 与相关工作的对比
- **vs PhysX-3D**：PhysX-3D 用双分支联合预测物理属性；PhysForge 用 VLM 规划 + 扩散实现的两阶段解耦，更强调功能逻辑。
- **vs Instruct-Particulate**：后者从已有 mesh 反推关节（逆问题）；PhysForge 从图像生成带关节资产（正问题），且联合生成物理属性。
- **vs TRELLIS**：纯几何生成，无物理属性。

## 与我的研究方向的关联
- **"蓝图 → 实现"两阶段可迁移到家具生成**：让 VLM 先输出家具的功能/结构蓝图（承重路径、材料、关节），再由生成器实现几何——比直接文生家具更可控、更可验证。
- **KVI 式的"参数注入几何生成"**：我的家具结构生成可注入"腿的位置/截面/连接方式"作为结构化条件（类似 KVI 注入关节），保证结构与几何一致。
- **PhysDB 标注体系**：四层物理标注（功能/材料/运动学/交互）可作为我家具结构标注的参考规范。
- **可仿真即交付（simulation-ready）**：PhysForge 以"直接进仿真"为目标，我的家具生成也应以"直接进 CalculiX/FEA"为交付标准——输出即带材料/边界条件/载荷假设。
- **与 DSO-v2 的衔接**：PhysForge 生成的物理接地资产可作为 DSO-v2 结构强度对齐的输入——先有物理属性，再用 FEA 打分 + DPO/DRO 微调，闭环更完整。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ VLM 物理蓝图 + KVI 关节注入 + 15 万四层标注数据集
- 实验充分度: ⭐⭐⭐⭐ 多域对比 + 关节/部件/几何多维指标 + 消融
- 写作质量: ⭐⭐⭐⭐ arXiv 2026，框架清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 蓝图式可控生成 + 物理属性联合建模，对我的家具生成 pipeline 有直接价值

## 相关论文
- [\[NeurIPS 2025\] PhysX-3D: Physical-Grounded 3D Asset Generation](../NeurIPS/physx_3d_physical_grounded_3d_asset_generation.md)
- [\[NeurIPS 2026\] Instruct-Particulate: Scaling Articulation with Kinematic Control](../NeurIPS/instruct_particulate_scaling_feed_forward_3d_object_articulation_with.md)
- [\[arXiv 2026\] PhyScene3D: Physically Consistent Tabletop Scenes](physcene3d_physically_consistent_interactive_3d_tabletop_scene.md)
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](../CVPR/structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
