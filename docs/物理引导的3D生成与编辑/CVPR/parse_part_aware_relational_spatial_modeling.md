---
title: >-
  [论文解读] PARSE: 部件感知的关系化空间建模
description: >-
  [CVPR 2026][上海科技大学/影眸][部件级场景关系] 针对语言介词/物体级场景图太粗、无法指明"哪个部件支撑/容纳/接触哪个部件"导致布局歧义与物理不一致的问题，提出 PARSE：以 Part-centric Assembly Graph(PAG) 编码特定部件间几何关系，Part-Aware Spatial Configuration Solver 把关系转成几何约束，组装出无碰撞、物理有效的场景；构建 PARSE-10K（1 万场景、全部件分割、密集接触图）。VLM 空间推理 Visual Relation 97.4 / Part-level Contact 86.2（GPT-5 82.1/75.2）；场景生成 Contact Fidelity 45.0%（InstructScene 28.8%）。
tags:
  - "CVPR 2026"
  - "物理引导的3D生成与编辑"
  - "空间智能"
  - "部件级关系"
  - "场景图"
  - "PARSE-10K"
  - "物理有效场景"
  - "VLM空间推理"
  - "上海科技大学"
---
# PARSE: Part-Aware Relational Spatial Modeling

**会议**: CVPR 2026（Open Access）
**作者**: Yinuo Bai, Peijun Xu, Kuixiang Shao, Yuyang Jiao, Jingxuan Zhang, Kaixin Yao, Jiayuan Gu, Jingyi Yu（ShanghaiTech University / Deemos Technology）
**领域**: 空间智能 / 3D 场景生成 / 部件级关系 / VLM 推理
**关键词**: PARSE, Part-centric Assembly Graph (PAG), part-level contact, spatial configuration solver, PARSE-10K, scene graph, physical plausibility

## 一句话总结
PARSE 针对"语言介词与物体级场景图太粗，无法指明**哪个部件**支撑/容纳/接触**哪个部件**"导致的布局歧义与物理不一致，提出**部件级**关系建模框架：用 **Part-centric Assembly Graph（PAG）** 编码特定部件间的几何关系，用 **Part-Aware Spatial Configuration Solver** 把关系转成几何约束，组装出无碰撞、物理有效的场景；并构建 **PARSE-10K**（1 万真实图像引导场景、全部件分割、密集接触图）。用它微调 Qwen3-VL 后，Visual Relation 97.4 / Part-level Contact 86.2（GPT-5 82.1/75.2）；作为结构先验注入生成模型，Contact Fidelity 45.0%（InstructScene 28.8%）。

## 背景与动机
物体间关系是空间智能的下一前沿——尺度生成、布局合成、整理、装箱、堆叠、具身操作都更依赖"物体如何关联"而非孤立形状。关系编码了支撑、容纳、附着、遮挡、可达性，决定稳定性、affordance 与任务可行性。VLM 虽能理解 "on/in/against" 等介词，但这些语言线索**天然粗糙且依赖上下文**："书在桌上"没说清是书脊还是封面接触桌面；"吉他靠在书架上"没说清是琴头还是琴身。这种欠指定（underspecified）导致物理不一致的布局。作者借用 Latour 的行动者网络理论（ANT）：物体的意义来自它与他物的关系网络，而非内在属性——因此需要把关系**操作化**为有效的空间建模表示。

## 核心问题
如何把丰富的物体间关系编码为部件级、几何可落地（geometry-grounded）的表示，从而生成物理有效、接触丰富的场景，并提升 VLM 的空间推理能力？

## 方法详解

### 1. Part-centric Assembly Graph（PAG，核心表示）
- 场景的图表示，**节点是物体部件**（而非整个物体）；
- **边编码特定部件间的几何关系**（如"椅腿底部接触地面""笔记本底部接触桌面特定区域"）；
- 从真实图像 (a) 构建 PAG (b)，再结合物理仿真生成场景 (c)。

### 2. Part-Aware Spatial Configuration Solver
- 把 PAG 中的关系转换为**几何约束**；
- 求解出**无碰撞、物理有效**的场景配置——带丰富的部件级接触。

### 3. PARSE-10K 数据集
- **10,000 个 3D 室内场景**，从真实图像布局先验 + 部件标注形状库构建；
- 每个场景有全部件分割的物体实例、密集接触结构、**部件级接触图**。

**与现有数据集对比**

| Dataset | # Scenes | Layout Generation | Physical Optimization | Part Annots. | Part-Level Contact |
|---|---|---|---|---|---|
| HSSD-200 | 211 | Human-designed | ✗ | ✗ | ✗ |
| 3D-FRONT | 18,968 | Human-designed | ✗ | ✗ | ✗ |
| FurniScene | 111,698 | Human-designed | ✗ | ✗ | ✗ |
| METASCENES | 706 | Real-world Scanned | ✓ | ✗ | ✗ |
| **PARSE-10K** | **10,000** | **Real-image Guided** | **✓** | **✓** | **✓** |

> PARSE-10K 是唯一同时具备真实图像引导、物理优化、部件标注与部件级接触标注的数据集。

## 实验关键数据

### VLM 空间推理（微调 Qwen3-VL）

| Models | Visual Relation ↑ | Part-level Contact ↑ | Scene Graph F1 Avg. |
|---|---|---|---|
| GPT-5 | 82.1 | 75.2 | 15.3 |
| Gemini-2.5-Pro | 85.0 | 75.6 | 12.9 |
| Claude-Opus-4 | 80.3 | 73.2 | 9.7 |
| Qwen3-VL | 86.2 | 60.4 | 8.7 |
| **Ours（微调后）** | **97.4** | **86.2** | **14.1** |

> 部件级接触理解 86.2，大幅超过 GPT-5 75.2——结构化的部件级监督有效提升 VLM 空间推理。

### 场景生成质量（人工偏好）

| Method | Complexity ↑ | Realism ↑ | Contact Fidelity ↑ |
|---|---|---|---|
| InstructScene | 7.5% | 33.8% | 28.8% |
| Ours (uncond) | 45.0% | 27.5% | 26.3% |
| **Ours (cond)** | **47.5%** | **38.8%** | **45.0%** |

> 以 PAG 为条件（cond）时，复杂度、真实感、接触保真度全面最佳——结构先验确实提升生成物理真实性。

## 亮点 / 我学到了什么
- **"关系粒度"是关键**：从物体级降到部件级，模糊的"书在桌上"变成明确的部件接触对——粒度选择直接决定物理一致性。
- **图 + 求解器的可解释组合**：PAG 提供可解释结构，Solver 保证几何可行——比端到端黑箱更可控、可验证。
- **数据反哺 VLM**：用结构化场景数据微调 VLM 提升空间推理——生成数据 → 提升理解 → 更好生成的正循环。
- **ANT 的跨学科视角**：把社会网络理论类比到物体关系，是很新颖的问题 framing。

## 局限与展望
- 部件级关系仍以接触/支撑为主，未覆盖复杂动力学与材料交互。
- PARSE-10K 限定室内桌面/家具场景，泛化到其他域待验证。
- 依赖预标注的形状数据库，新物体接入成本。

## 与相关工作的对比
- **vs 物体级场景图（3D-FRONT 等）**：PAG 降到部件级，消除接触歧义。
- **vs 语言介词驱动布局**：PARSE 用几何约束替代模糊介词。
- **vs PhyScene3D**：PhyScene3D 用 AABB + SDF/TTO 做桌面场景；PARSE 用部件级图 + 约束求解——都追求物理一致，粒度与手段不同。
- **vs PhysX/PhysForge**：那些关注单物体物理属性，PARSE 关注物体间关系。

## 与我的研究方向的关联
- **部件级关系 ↔ 家具装配结构**：家具的承重本质就是部件接触关系（腿-面-横撑如何接触传力）——PARSE 的 PAG 可直接作为我家具结构图的表示，边属性还可以扩展为"传递的力/应力"。
- **接触图 → FEA 边界条件**：部件级接触图天然对应 FEA 中的接触/连接约束，可自动转成 CalculiX 的耦合/接触定义——大幅减少手工设边界条件的工作。
- **结构先验注入生成**：PARSE 证明 PAG 作为条件能提升场景真实感与接触保真；我可把家具的部件连接图作为条件注入生成器，保证结构合理。
- **数据反哺 VLM → 数据反哺结构理解**：我的家具结构数据也可用于微调 VLM 理解"哪些结构稳定"，再让 VLM 辅助标注新数据——与 DSO-v2 的自举闭环一致。
- **评估要多维**：PARSE 同时报复杂度/真实感/接触保真；我评估家具生成也应同时报外观、结构合理性、接触/受力正确性。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 部件级组装图 + 约束求解 + 数据反哺 VLM，空间表示层面创新
- 实验充分度: ⭐⭐⭐⭐⭐ VLM 推理 + 场景生成 + 数据集对比，多维验证
- 写作质量: ⭐⭐⭐⭐ CVPR 2026，问题动机清晰
- 对我的价值: ⭐⭐⭐⭐ 部件级接触图与 FEA 边界条件的对应，对家具结构建模有直接启发

## 相关论文
- [\[arXiv 2026\] PhyScene3D: Physically Consistent Tabletop Scenes](../others/physcene3d_physically_consistent_interactive_3d_tabletop_scene.md)
- [\[arXiv 2026\] Sketch2Arti: Sketch-based Articulation Modeling](../others/sketch2arti_sketch_based_articulation_modeling_of_cad_objects.md)
- [\[CVPR 2019\] PartNet: Part-level 3D Understanding](partnet_a_large_scale_benchmark_for_fine_grained_and_hierarchical_part.md)
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
