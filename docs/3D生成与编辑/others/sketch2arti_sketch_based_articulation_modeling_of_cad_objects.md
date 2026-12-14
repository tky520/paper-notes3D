---
title: >-
  [论文解读] Sketch2Arti: 基于草图的 CAD 物体关节化建模
description: >-
  [arXiv 2026 / ACM TOG][爱丁堡/清华/UBC][草图驱动的关节建模] 首个基于草图的 CAD 关节化建模系统：用户从选定视角画简单 2D 草图（箭头/笔画）指定部件运动意图，系统自动发现可动部件并预测运动参数，支持复杂物体上多关节的迭代建模与细粒度控制（车门可标准/后铰链/蝴蝶式开启），类别无关训练带来强泛化，并支持对缺失内部结构的壳体模型做草图引导的内部机制补全。Average-10 F-Score 0.913，关节轴误差 0.220，优于 FreeArt3D(0.882) 与 Singapo。
tags:
  - "arXiv 2026"
  - "3D生成与编辑"
  - "ACM TOG 2026"
  - "Sketch2Arti"
  - "关节化建模"
  - "草图交互"
  - "CAD"
  - "清华大学"
  - "运动参数"
  - "内部补全"
---
# Sketch2Arti: Sketch-based Articulation Modeling of CAD Objects

**期刊**: ACM Transactions on Graphics 2026, 45(4), Article 1 · arXiv:2604.25781
**DOI**: [10.1145/3811375](https://doi.org/10.1145/3811375) · 项目页: [arlo-yang.github.io/Sketch2Arti](https://arlo-yang.github.io/Sketch2Arti/)
**作者**: Yi Yang（Edinburgh / 清华）, Hao Pan（清华）, Yijing Cui（清华）, Alla Sheffer（UBC）, Changjian Li（Edinburgh）
**领域**: CAD / 草图交互 / 关节化建模 / 形状生成
**关键词**: Sketch2Arti, articulation modeling, sketch-based modeling, motion parameters, category-agnostic, internal completion, CAD

## 一句话总结
Sketch2Arti 是**首个基于草图的 CAD 物体关节化建模系统**：观察到设计师天然用轻量草图（箭头、笔画）表达部件运动意图，系统让用户从选定视角画 2D 草图指定"怎么动"，自动发现对应可动部件并预测运动参数；支持复杂物体上多关节的迭代建模与细粒度控制（同一车门可画成标准/后铰链/蝴蝶式开启），**类别无关训练**使其泛化到数据集外类别，还能为缺内部结构的壳体模型草图引导补全内部机制。Average-10 F-Score 0.913（FreeArt3D 0.882），关节轴误差 0.220。

## 背景与动机
关节化建模（识别可动部件 + 恢复运动参数）是动画、仿真、交互编辑的基础。现有文本/图像/视频/点云方法大多依赖 PartNet-Mobility 等有限类别与实例，泛化受限。作者的key observation：**设计师表达关节意图最自然的方式是草图**——几笔箭头就能说清"这个门往哪开"，但把草图转成关节化 3D 模型目前仍靠手工。 Sketch2Arti 就是用学习型方法 bridging 这个 gap。

## 核心问题
如何让用户用简单 2D 草图精确指定 3D CAD 模型的关节化意图（哪个部件、怎么动），并自动生成符合约束的关节结构，同时泛化到训练外类别？

## 方法详解

### 交互流程
1. 输入 CAD 模型 + 选定视角；
2. 用户画 2D 草图（箭头/笔画）指示部件运动方向/方式；
3. 系统自动发现对应可动部件，预测运动参数；
4. **迭代建模**：在同一复杂物体上逐步发现多个可动部件（论文在复杂汽车模型上演示）。

### 关键设计
- **细粒度控制**：仅改变草图画法就能让车门按不同方式开启（标准、后铰链、蝴蝶门）——草图直接编码关节类型/轴；
- **类别无关（category-agnostic）训练**：不需要物体类别信息，带来对数据集外类别的强泛化；
- **内部机制补全（internal completion）**：对只有外壳、缺内部结构的模型（如泰迪熊），用户画出缺失部件，系统生成与现有几何和预测运动约束一致的内部机制；
- **技术组件**（消融表）：Trellis baseline → Disk Norm. → Masked Comp.（结构）→ Iteration（组件+边界）→ Kinematic Ref.（有效性）——逐步加入结构、组件、边界、运动学细化模块。

### 数据
- 自建数据集 5,114 个实例，覆盖 40+ 类别（table 512, door 96, refrigerator 81, eyeglasses 243, car 101, folding/swivel/rocking chair 等）。

## 实验关键数据

**家电/家具类（Average-7 / Average-10）**

| Method | F-Score ↑ (Avg-7/Avg-10) | Joint-Axis-Err ↓ (Avg-7/Avg-10) |
|---|---|---|
| **Ours** | **0.921 / 0.913** | 0.233 / 0.220 |
| FreeArt3D (Siggraph Asia 2025) | 0.903 / 0.882 | 0.028 / 0.033 |
| Singapo (ICLR 2025) | 0.799 / — | 0.039 / — |

> 注：不同方法在不同类别上各有优势——Ours 的 F-Score 更高（几何发现更准），FreeArt3D/Singapo 的部分类别关节轴误差更低；作者主张的是**可控性 + 泛化**的综合优势。

**车辆/工具类的泛化测试**

| Method | F-Score ↑ (Average-5) | CD ↓ | Joint-Axis-Err ↓ |
|---|---|---|---|
| **Ours** | **0.919** | 0.024 | 0.088 |
| FreeArt3D | 0.878 | 0.032 | 0.348 |

> 在训练外类别（skateboard, fan, bike, windmill 等）上，Ours F-Score 更高、关节轴误差仅为 FreeArt3D 的 1/4——类别无关训练的泛化优势明显。

## 亮点 / 我学到了什么
- **草图是高效的意图接口**：几笔画就能表达精确的运动学意图，比文本描述更直接、比 3D 标注更低成本——交互效率与表达精度的好平衡。
- **类别无关的强泛化**：不靠类别先验，而是靠草图-运动的几何对应关系学习——对数据稀缺的 CAD 关节化尤其重要。
- **迭代式发现**：复杂物体上逐步建模多个关节，符合设计师工作流程，也降低了单次预测难度。
- **内部补全**：不仅能"读懂"已有结构，还能"设计"缺失的内部机制——从感知走向生成式设计。

## 局限与展望
- 依赖用户选视角画草图，交互负担虽小但非零。
- 类别内复杂关节（多自由度、联动机构）仍具挑战（Table 类别轴误差 0.456 偏高）。
- 内部补全的"合理性"依赖学习先验，工程约束（如强度、干涉）未显式建模。
- 数据集中部分类别（swiss army knife, watch）实例极少。

## 与相关工作的对比
- **vs FreeArt3D / Singapo / Instruct-Particulate**：这些从文本/图像/点云自动推断关节；Sketch2Arti 用草图显式指定，可控性更强，且类别无关泛化更好。
- **vs 传统 CAD 装配建模**：手工定义约束耗时；Sketch2Arti 用草图大幅降低门槛。
- **vs Instruct-Particulate**：后者用 VLM 规格 + 15 万数据做通用关节化；Sketch2Arti 用草图 + 类别无关训练，更偏人机协同设计场景。

## 与我的研究方向的关联
- **草图作为结构意图接口 → 我的家具设计交互**：家具设计的草图（画一条线表示"桌腿往这里"）可直接作为我结构生成的条件输入——比纯文本更精确地表达结构意图，值得引入我的 pipeline。
- **内部机制补全 ↔ 家具结构补全**：我的家具生成常只有外观 shell，缺内部结构（如桌面下的支撑结构）；Sketch2Arti 的内部补全思路可直接用于生成"看不见但承重"的结构件。
- **类别无关训练 → 泛化到新家具类型**：我的 DSO-v2 想覆盖桌/椅/凳等多类别，类别无关训练能避免为每个家具类别单独收集结构数据。
- **草图指定受力/运动 → 结构仿真条件**：用户画箭头指定"这个抽屉往这拉"，等价于给出载荷方向——可转化为 FEA 边界条件，形成"草图 → 结构 → 仿真验证"的交互设计闭环。
- **迭代式关节发现 → 迭代式结构优化**：复杂家具的多部件结构也可逐步发现/优化，而非一次性全局生成。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个草图驱动 CAD 关节化建模，类别无关 + 内部补全
- 实验充分度: ⭐⭐⭐⭐⭐ 多类别 + 泛化测试 + 消融 + 用户评估
- 写作质量: ⭐⭐⭐⭐ ACM TOG 2026，交互场景描述清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 草图意图接口与内部补全，对家具结构交互设计与补全有直接启发

## 相关论文
- [\[NeurIPS 2026\] Instruct-Particulate: Scaling Articulation with Kinematic Control](../NeurIPS/instruct_particulate_scaling_feed_forward_3d_object_articulation_with.md)
- [\[arXiv 2026\] PhysX-3D: Physical-Grounded 3D Asset Generation](../NeurIPS/physx_3d_physical_grounded_3d_asset_generation.md)
- [\[arXiv 2026\] PhysForge: Physics-Grounded 3D Assets](physforge_generating_physics_grounded_3d_assets_for_interactive.md)
- [\[CVPR 2019\] PartNet: A Large-scale Benchmark for Part-level 3D Understanding](../CVPR/partnet_a_large_scale_benchmark_for_fine_grained_and_hierarchical_part.md)
