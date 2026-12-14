---
title: >-
  [论文解读] Instruct-Particulate: 用运动学控制扩展前馈 3D 物体关节化
description: >-
  [NeurIPS 2026][Oxford/Cambridge/NTU][DSO 同组] 针对关节化 3D 重建受限于标注数据稀缺的问题，提出以"运动学规格说明"(部件描述+连接关系+关节类型+可选点提示)为条件的模型：从静态 mesh 预测部件分割与关节参数，测试时规格由 VLM 自动生成，可应用于任意 mesh；构建 15 万+ 异构关节化数据集（VLM 伪标注 27k + 通用部件 120k + agent 生成 10k）。在完整设定下 Part Match 97.3%、Rest-Pose mIoU 0.799、Joint Axis Error 9.5°（Particulate 89.9%/0.576/20.9°），且泛化到 AI 生成 mesh 与真实图像。
tags:
  - "NeurIPS 2026"
  - "3D生成与编辑"
  - "关节化3D"
  - "articulation"
  - "VLM伪标注"
  - "运动学控制"
  - "Oxford VGG"
  - "DSO同组"
  - "数据引擎"
---
# Instruct-Particulate: Scaling Feed-Forward 3D Object Articulation with Kinematic Control

**会议**: NeurIPS 2026
**arXiv**: [2606.14699](https://arxiv.org/abs/2606.14699) · 项目页: instruct-particulate.github.io
**作者**: Ruining Li, Yuxin Yao, Matt Zhou, Chuanxia Zheng, Christian Rupprecht, Joan Lasenby, Shangzhe Wu, Andrea Vedaldi（Oxford / Cambridge / NTU）
**领域**: 3D 关节化 / 运动学理解 / 数据引擎 / VLM 伪标注
**关键词**: Instruct-Particulate, articulation, kinematic specification, joint parameters, part segmentation, VLM pseudo-labeling, URDF, DSO 团队

> 注：第一作者 Ruining Li 与末作者 Andrea Vedaldi 正是 **DSO（ICCV 2025）** 的原班人马——这篇是同一团队在"物理/功能理解"方向的延伸，值得连同 DSO 一起读。

## 一句话总结
Instruct-Particulate 把"从 3D mesh 恢复关节结构"这一数据稀缺任务，转化为**以运动学规格说明为条件**的前馈预测问题：输入 mesh + 规格（部件描述、连接关系、关节类型、可选点提示），输出部件分割与关节运动参数；测试时规格可由 VLM 自动生成，从而对任意 mesh 可用。为规模化训练，作者构建了 **15 万+ 异构数据集**（VLM 伪标注 27k 合成物体 + 120k 通用部件分解资产 + agent 生成 10k 关节资产），显著提升了跨类别与对 AI 生成 mesh 的泛化。

## 背景与动机
重建关节化 3D 物体（拆成部件 + 关节参数）对动画、游戏、机器人仿真至关重要，但标注数据稀缺是长期瓶颈：现有数据集靠程序化生成、部件置换或人工标注，多样性与规模都不够，导致模型泛化差。与此同时，世上存在数量多几个数量级的**无关节标注的通用 3D 资产**（Objaverse/HY3D 等），且前沿 VLM 对图像中的关节结构已有较强的 2D 理解能力——这两点构成了本文数据引擎的出发点。

## 核心问题
如何突破关节化标注数据瓶颈，让模型从海量通用 3D 资产中学习，并在测试时对任意输入 mesh（含 AI 生成的）恢复合理的关节结构？

## 方法详解

### 核心设计：运动学规格说明（Kinematic Specification）作为条件
- 规格包含：**部件描述**（part descriptions）、**连接关系**（connectivity）、**关节类型**（joint types，如 revolute / prismatic）、**可选点提示**（point prompts）；
- 模型输入：3D mesh + 规格 → 输出：运动学部件分割 + 关节运动参数；
- **规格的作用**：
  1. **消歧**：同一 mesh 可能有多种合理拆分方式，规格指定目标粒度与语义；
  2. **统一异构数据**：不同粒度/风格的标注可在同一框架下训练，从而把 120k 通用部件分解资产也纳入。

### 测试时：VLM 自动生成规格
- 用大规模 VLM 从输入 mesh/图像自动生成运动学规格 → 模型可应用于任意 mesh（包括 image-to-3D 生成器输出的 mesh）；
- 由此实现 **真实图像 → image-to-3D → 关节化资产** 的完整链路（图 1）。

### 数据引擎（15 万+ 异构数据）
| 来源 | 类型 | 规模 | 训练权重 |
|---|---|---|---|
| PartNet-Mobility | 现有关节资产 | 2.3k | 0.17 |
| GRScenes | 现有关节资产 | 1.8k | 0.10 |
| HY3D-Bench-Part-Level | 通用部件分解资产 | 117k | 0.18 |
| HY3D-Bench-Synthetic | VLM 伪标注合成资产 | 27k | 0.22 |
| Artircraft | Agent 生成关节资产 | 10k | 0.33 |

> 关键技巧：用 VLM 的推理与生成能力对（真实或生成的）3D 资产做类别无关的伪标注，从 27k 合成日常物体（432 类）中提取关节部件分割；再混入 120k 通用部件分解与 10k agent 生成资产。**Agent 生成数据权重最高（0.33）**——质量/多样性优先。

### 模型配置
| 超参 | 值 |
|---|---|
| Attention blocks B | 6 |
| Shape points N | 10,240 |
| Latent shape tokens L | 2,048 |
| Model dimension D | 768 |
| Loss weights λ_d / λ_c / λ_q | 5 / 5 / 10 |
| Optimizer | AdamW |
| Peak LR | 6.4×10⁻⁵ |
| Warmup | 1,000 steps |
| Global batch | 128 |
| Query points decided together M | 4,096 |
| Training steps | 100,000 |
| Compute | 16× NVIDIA Blackwell GPU |

## 实验关键数据

### 主结果对比（完整设定：mesh + 规格 + 点提示）

| Method | Input | Part Match Prec. ↑ / Rec. ↑ | Rest-Pose Seg. mIoU ↑ / gIoU ↑ | Articulated Geom. mIoU ↑ / gIoU ↑ | Joint OC ↓ | Axis AE ↓ / LE ↓ |
|---|---|---|---|---|---|---|
| SINGAPO | ⚙️ | 37.6% / 25.4% | 0.200 / 0.182 | 0.295 / 0.030 | 30.3 | 0.077 |
| URDF-Anything+ | ⚙️ | 70.7% / 23.9% | 0.259 / 0.260 | 0.305 / 0.033 | 50.4 | 0.128 |
| Particulate | ⚙️ | 89.9% / 51.5% | 0.332 / 0.168 | 0.576 / 0.305 | 20.9 | 0.040 |
| **INSTRUCT-PARTICULATE** | ⚙️ | **94.3% / 74.8%** | **0.583 / 0.091** | **0.724 / 0.108** | 13.9 | 0.018 |
| **INSTRUCT-PARTICULATE** | ⚙️ + 点 | **97.3% / 95.9%** | **0.799 / 0.010** | **0.821 / 0.039** | **9.5** | **0.015** |

> 在完整输入（mesh + 规格 + 点提示）下，Part Match 精确率 97.3%（Particulate 89.9%）、Rest-Pose mIoU 0.799（vs 0.576）、关节轴误差角 AE 9.5°（vs 20.9°）——全面领先。

### 数据消融（PM+GRS / 合成伪标 / Agent 生成）
| 设定 | Part Match Prec. | Rest-Pose mIoU | Articulated Geom. mIoU | Axis AE ↓ |
|---|---|---|---|---|
| A: PM+GRS only | 89.3% | 0.620 | 0.446 | 0.036 |
| B: + 合成伪标 | 95.3% | 0.743 | 0.652 | 0.025 |
| C: + 更多异构 | 96.8% | 0.813 | 0.745 | 0.020 |
| D: + Agent 数据 | 96.9% | 0.825 | 0.757 | 0.018 |

> 每加一类数据都有提升，证明数据引擎的有效性——规模与多样性是泛化的关键。

### 推理时规格自动生成消融
| 设定 | Part Match Prec. | Rest-Pose mIoU | Axis AE ↓ |
|---|---|---|---|
| 无规格、无点提示 | 64.1% | 0.463 | 0.048 |
| 仅规格 | 87.7% | 0.576 | 0.079 |
| 仅点提示 | 95.6% | 0.663 | 0.035 |
| **两者都有** | **96.9%** | **0.825** | **0.018** |

> 规格与点提示互补：规格提供语义/结构先验，点提示提供几何定位。

## 亮点 / 我学到了什么
- **"规格说明作为条件"是处理歧义任务的通用解法**：把原本一对多的映射（mesh → 多种拆分）变成条件生成（mesh + spec → 唯一拆分）——这个思路对任何存在多解的设计任务都适用。
- **VLM 伪标注解锁海量数据**：用 2D 强模型给 3D 资产打关节标签，把 2.3k 的瓶颈扩展到 150k——数据引擎比模型结构创新更关键。
- **异构数据统一训练**：通过规格条件化，把"有完整关节标注"与"仅有通用部件分解"的数据放进同一个训练集——极大扩展可用数据源。
- **测试时自动生成条件**：VLM 自动生成规格，让方法对任意输入可用——条件是" taught at training, inferred at test"的闭环。

## 局限与展望
- 关节轴误差 9.5° 仍有改进空间，复杂关节（多自由度）未验证。
- 依赖 VLM 规格生成质量，VLM 理解错误会级联到分割。
- 数据集中 Agent 生成资产权重最高，其分布偏差需关注。
- 训练需 16× Blackwell GPU，复现门槛高。

## 与相关工作的对比
- **vs Particulate**：同为前馈关节化，Instruct-Particulate 借规格 + 15 万数据全面领先（Part Match 97.3% vs 89.9%，AE 9.5° vs 20.9°）。
- **vs SINGAPO / URDF-Anything+**：这些用小数据集，泛化受限。
- **vs PhysX-Anything**：后者提供物理属性但关节化精度低（Part Match 20.3%）。
- **vs DSO**：同团队，DSO 做物理稳定性对齐，本文做功能/关节结构理解——共享"用大规模式数据 + 反馈/条件驱动 Specialist 模型"的研究哲学。

## 与我的研究方向的关联
- **规格条件化 → 我的家具生成控制**：我的家具生成需要控制"几腿、抽屉朝向、连接方式"等结构规格——Instruct-Particulate 证明用结构化规格（部件描述+连接+类型）作为条件，可精确控制生成并统一异构数据，我可借鉴其规格设计。
- **VLM 伪标注 → 我的结构数据标注**：我的家具结构标注稀缺，可用 VLM 从家具图像/模型推断"哪些部件承重/可动/如何连接"，大幅扩充训练数据——与 DSO-v2 数据 pipeline 直接相关。
- **关节化 = 家具装配结构**：桌椅的"腿-面-背板"连接本质是关节化结构，本文的部件分割+关节参数预测可用于家具的可装配建模与后续 FEA（部件级受力分析）。
- **15 万数据引擎的启示**：我的结构强度 DPO 数据也可由"少量真实 FEA + 大量 VLM/agent 伪标注 + 生成器自产"混合构成，而非全靠高成本 FEA。
- **测试时条件自动生成**：让 VLM 从用户文本/图像自动生成家具结构规格，再输入生成器——这是我实现"文本→结构可控家具生成"的可行路径。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 运动学规格条件化 + VLM 数据引擎，解决关节化数据瓶颈
- 实验充分度: ⭐⭐⭐⭐⭐ 多基线 + 数据消融 + 推理条件消融 + 真实图像演示
- 写作质量: ⭐⭐⭐⭐ NeurIPS 2026，同 DSO 团队的清晰风格
- 对我的价值: ⭐⭐⭐⭐⭐ 规格化控制 + VLM 伪标注，对家具结构生成与数据 pipeline 有直接借鉴

## 相关论文
- [\[ICCV 2025\] DSO: Aligning 3D Generators with Simulation Feedback（同团队）](../ICCV/dso_aligning_3d_generators_with_simulation_feedback_for_physical.md)
- [\[NeurIPS 2025\] PhysX-3D: Physical-Grounded 3D Asset Generation](physx_3d_physical_grounded_3d_asset_generation.md)
- [\[CVPR 2019\] PartNet: A Large-scale Benchmark for Part-level 3D Understanding](../CVPR/partnet_a_large_scale_benchmark_for_fine_grained_and_hierarchical_part.md)
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](../CVPR/structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
