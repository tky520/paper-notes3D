---
title: >-
  [论文解读] PhysX-3D: 物理接地(end-to-end)的 3D 资产生成
description: >-
  [NeurIPS 2025][NTU/上海AI Lab] 针对 3D 生成只重几何纹理、忽略物理属性（尺度/材料/可达性/运动学/功能描述）的问题，提出端到端物理接地范式：PhysXNet（首个五维物理标注数据集，26K / XL 6M，VLM 驱动的 human-in-the-loop 标注流水线）+ PhysXGen（双分支前馈框架，显式建模 3D 结构与物理属性的潜在相关性）。PhysXGen 在几何不退化下（PSNR 24.31→24.53、F-Score 76.9→77.3）绝对尺度误差 13.21→7.24、材料 8.63→13.01、affordance 7.23→11.30、描述 6.55→10.11。
tags:
  - "NeurIPS 2025"
  - "物理引导的3D生成与编辑"
  - "物理接地"
  - "PhysXNet"
  - "PhysXGen"
  - "物理属性数据集"
  - "VLM标注"
  - "双分支架构"
  - "NTU"
---
# PhysX-3D: Physical-Grounded 3D Asset Generation

**会议**: NeurIPS 2025
**项目页**: [physx-3d.github.io](https://physx-3d.github.io/)
**领域**: 物理接地 3D 生成 / 物理属性数据集 / 双分支架构
**关键词**: PhysXNet, PhysXGen, physical-grounded, absolute scale, material, affordance, kinematics, function description, VLM 标注

## 一句话总结
NTU 与上海 AI Lab 提出 PhysX——首个端到端的**物理接地 3D 资产生成范式**：①构建 PhysXNet（首个系统标注 **绝对尺度、材料、可达性(affordance)、运动学、功能描述** 五维度的 3D 数据集，26K 条，XL 版 6M），并用基于 VLM 的 human-in-the-loop 流水线实现可扩展标注；②提出 PhysXGen 双分支前馈框架，显式建模 3D 结构与物理属性的潜在相关性，在保持几何质量的同时预测合理的物理属性——把 3D 生成从"好看"推向"能在物理世界用"。

## 背景与动机
3D 建模正从虚拟走向物理：游戏、机器人、具身仿真都要求资产具备真实世界的物理属性。然而现有 3D 生成研究（数据集、表示、生成模型）几乎只强调几何与纹理，忽略了物体内在的物理与语义属性——**绝对尺度、材料、affordance、运动学、功能描述**。缺少这些，生成的资产无法支撑重力、摩擦、接触区域、运动轨迹等关键动态指标的计算，难以用于物理域。

现有数据集只提供部分解：ShapeNet/Objaverse 无物理标注；PartNet 有部件但无物理；PartNet-Mobility/GAParNet 有运动学但无尺度/材料；ABO 有物体级尺度/描述但非部件级。缺一个覆盖全谱系的、可扩展标注的物理接地数据集与相应生成模型。

## 核心问题
如何系统地为 3D 资产标注完整的物理属性谱系（可扩展、低成本），并让生成模型在产出几何的同时预测物理上合理的属性，而不牺牲原生几何质量？

## 方法详解

### 1. PhysXNet：物理接地数据集
- **五个基础维度**（如图 1 所示）：
  1. **绝对尺度**（absolute scale，如办公椅 120×70×70 cm）；
  2. **材料**（material & density，如 foam/fabric、glass、leather）；
  3. **affordance**（如 "supports user's left arm"、"displays visual output"）；
  4. **运动学**（kinematics：child/parent part、旋转范围、方向、位置）；
  5. **功能描述**（basic / functional / kinematical descriptions）。
- 规模：PhysXNet 26K，PhysXNet-XL 6M。
- **可扩展标注流水线**：基于视觉语言模型（VLM）的 human-in-the-loop，把原始 3D 资产批量转化为物理优先（physics-first）的资产。

**与现有数据集对比**

| Dataset | # Objs | Part anno | Physical Dim | Material | Affordance | Kinematic | Description | Year |
|---|---|---|---|---|---|---|---|---|
| ShapeNet | 51K | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 2015 |
| PartNet | 26K | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | 2019 |
| PartNet-Mobility | 2.7K | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ | 2020 |
| ABO | 7.9K | ✗ | ✓ | Obj-level | ✗ | ✗ | Obj-level | 2022 |
| Objaverse | 818K | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | 2023 |
| **PhysXNet** | **26K** | ✓ | ✓ | **Part-level** | ✓ | ✓ | **Part-level** | 2025 |
| **PhysXNet-XL** | **6M** | ✓ | ✓ | **Part-level** | ✓ | ✓ | **Part-level** | 2025 |

### 2. PhysXGen：双分支前馈生成框架
- 在预训练 3D 结构空间（以 TRELLIS 为基底）中注入物理知识；
- **双分支架构**：显式建模 3D 结构与物理属性之间的潜在相关性，一条分支保几何质量，一条预测物理属性；
- 前馈推理（feed-forward），不做测试时优化。

## 实验关键数据

### 主结果（PhysXGen vs TRELLIS / TRELLIS+PhysPre）

| Methods | PSNR ↑ | CD ↓ | F-Score ↑ | Absolute scale ↓ | Material ↑ | Affordance ↑ | Kinematic COV ↑ | Kinematic MMD ↓ | Description ↑ |
|---|---|---|---|---|---|---|---|---|---|
| TRELLIS | 24.31 | 13.2 | 76.9 | — | — | — | — | — | — |
| TRELLIS + PhysPre | 24.31 | 13.2 | 76.9 | 13.21 | 8.63 | 7.23 | 0.24 | 0.12 | 6.55 |
| **PhysXGen** | **24.53** | **12.7** | **77.3** | **7.24** | **13.01** | **11.30** | **0.33** | **0.08** | **10.11** |

> 物理属性全面大幅提升（尺度误差降 45%、材料 +51%、affordance +56%、描述 +54%），同时几何指标**不降反升**（PSNR +0.22、CD 13.2→12.7、F-Score +0.4）——双分支设计确实保住了原生几何质量。

### 消融：Dep-VAE / Dep-Diff 双模块

| Dep-VAE | Dep-Diff | PSNR ↑ | F-Score ↑ | Scale ↓ | Material ↑ | Affordance ↑ | COV ↑ | MMD ↓ | Description ↑ |
|---|---|---|---|---|---|---|---|---|---|
| ✗ | ✗ | 24.31 | 76.9 | 13.21 | 8.63 | 7.23 | 0.24 | 0.12 | 6.55 |
| ✗ | ✓ | 24.31 | 76.9 | 12.01 | 10.69 | 8.95 | 0.26 | 0.11 | 7.71 |
| ✓ | ✗ | 24.32 | 77.0 | 10.57 | 9.86 | 9.32 | 0.28 | 0.11 | 7.54 |
| ✓ | ✓ | **24.53** | **77.3** | **7.24** | **13.01** | **11.30** | **0.33** | **0.08** | **10.11** |

> 两个模块各自都有贡献，组合最强——尤其是尺度误差从 13.21 降到 7.24，说明 VAE 的连续属性建模与扩散的细粒度预测互补。

### 定性示例（办公椅）
- 输入 prompt "Find the part that serves as the main surface for placing items"：
  - TRELLIS+PhysPre 预测 72.3×71.5×97.1 cm，PhysXGen 61.2×62.4×88.9 cm，GT 60×60×90 cm——PhysXGen 明显更接近真值；
- 材料密度：TRELLIS+PhysPre 0.583 g/cm³（全物体一个值），PhysXGen 3.448 g/cm³，GT 7.48 g/cm³——部件级预测更精细（虽仍有误差）。

## 亮点 / 我学到了什么
- **"物理接地"比"物理约束"更宽**：Atlas3D/DSO 只管站立稳定，PhysX-3D 覆盖尺度、材料、affordance、运动学、功能描述——从单一物理属性走向完整物理描述。
- **数据是核心贡献**：26K/6M 的五维标注数据集 + VLM human-in-the-loop 流水线，比模型本身更有长期价值。
- **双分支保几何**：物理属性预测与几何生成解耦成两分支，避免了"加物理就掉几何"的常见问题——这个架构思路对我很有启发。
- **部件级标注**：材料/描述是 part-level 而非 object-level，对机器人精细操作与家具结构设计尤为关键。

## 局限与展望
- 作者自陈：细粒度属性学习仍有困难，存在伪影（artifacts）。
- 需纳入更多从合成到真实的数据以提升多样性；未来加入更多物理属性与运动学类型以更好模拟材料行为与运动。
- 物理属性预测仍与真值有差距（如材料密度 3.448 vs 7.48 g/cm³）。
- 未涉及把这些属性接入真实的动力学/力学仿真验证闭环。

## 与相关工作的对比
- **vs Atlas3D/DSO/PhysComp**：后三者聚焦"稳定性"这一单一物理属性；PhysX-3D 覆盖五维物理接地，更全面但每维深度较浅。
- **vs PartNet-Mobility / GAParNet**：只标注运动学；PhysXNet 同时标注五个维度且到部件级。
- **vs ABO**：物体级物理标注；PhysXNet 是部件级。
- **vs TRELLIS + 后置物理预测（PhysPre）**：PhysXGen 联合建模，几何与物理互相增益。

## 与我的研究方向的关联
- **物理属性数据集 → 我的家具结构数据**：我的 DSO-v2 需要家具的结构/材料/载荷标注，PhysXNet 的五维标注体系（尤其 part-level 材料与 affordance）可直接作为我家具数据集的标注规范参考。
- **VLM + human-in-the-loop 标注流水线**：我可用相同思路让 VLM 从家具 3D 模型自动推断"哪些部件承重、可能材料、典型载荷"，人工只做校验——极大降低结构数据标注成本。
- **双分支架构 → 风格/结构解耦**：一条分支保几何、一条预测物理，正如我把家具的"外观生成"与"结构强度"分开建模的思路——可避免在结构对齐时破坏外观。
- **affordance 与家具功能**：家具的"能坐/能放物/能支撑"本质就是 affordance，PhysX-3D 的 affordance 标注与预测对我的功能性家具生成直接相关。
- **从属性到仿真**：论文止步于属性预测；我可更进一步把预测的材料/尺度接入 fTetWild + CalculiX 做结构验证，形成"生成属性→仿真验证→DPO对齐"的完整闭环——这是相对 PhysX-3D 的增量空间。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个五维物理接地数据集 + 端到端生成范式
- 实验充分度: ⭐⭐⭐⭐ 数据集对比 + 主结果 + 消融 + 定性，但仿真验证较弱
- 写作质量: ⭐⭐⭐⭐ NeurIPS 2025，体系完整
- 对我的价值: ⭐⭐⭐⭐ 数据标注体系与双分支架构可直接借鉴，属性→仿真闭环是我的增量点

## 相关论文
- [\[NeurIPS 2024\] Atlas3D: Physically Constrained Self-Supporting Text-to-3D](atlas3d_physically_constrained_self_supporting_text_to_3d_for.md)
- [\[ICCV 2025\] DSO: Aligning 3D Generators with Simulation Feedback](../ICCV/dso_aligning_3d_generators_with_simulation_feedback_for_physical.md)
- [\[CVPR 2023\] Objaverse: A Universe of Annotated 3D Objects](../CVPR/objaverse_a_universe_of_annotated_3d_objects.md)
- [\[CVPR 2019\] PartNet: A Large-scale Benchmark for Part-level 3D Understanding](../CVPR/partnet_a_large_scale_benchmark_for_fine_grained_and_hierarchical_part.md)
