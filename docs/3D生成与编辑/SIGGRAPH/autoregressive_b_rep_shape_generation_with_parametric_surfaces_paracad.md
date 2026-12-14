---
title: >-
  [论文解读] ParaCAD: 直接操作原生参数曲面的自回归 B-Rep 生成
description: >-
  [SIGGRAPH 2026][上海交大/港中文等][参数曲面] 针对既有 B-rep 生成依赖均匀采样点/网格、牺牲原生曲面类型与参数的问题，提出以曲面为中心 tokenization 的自回归框架：每个面编码为 13-token 块（精确曲面类型 + 连续参数 + 约束 UV 域），先自回归生成参数曲面，再全局求交恢复边/顶点拼成有效 B-rep。点云条件下 F1 0.784（NVDNet 0.502、Point2CAD 0.125），曲面类型 F1 在平面/圆柱/圆锥/球/环/自由曲面六类全面领先，validity 最高 77.5%。保留 CAD 语义与下游可编辑性。
tags:
  - "SIGGRAPH 2026"
  - "3D生成与编辑"
  - "B-rep生成"
  - "参数曲面"
  - "自回归"
  - "点云条件"
  - "曲面tokenization"
  - "几何求交"
---
# Autoregressive B-Rep Shape Generation with Parametric Surfaces (ParaCAD)

**会议**: SIGGRAPH 2026 (ACM SIGGRAPH Conference Proceedings)
**arXiv**: [2607.17093](https://arxiv.org/abs/2607.17093)
**DOI**: 10.1145/3799902.3811040
**作者**: Dafei Qin, Rui Xu, Zeyu Shen, Kaichun Qiao, Hongyang Lin, Qixuan Zhang, Huaijin Pi, Lan Xu, Jingyi Yu, Wenping Wang, Taku Komura（上海交大 / 港中文 / 港科等）
**领域**: B-rep 生成 / 参数曲面 / 点云条件生成
**关键词**: ParaCAD, 参数曲面, surface-centric tokenization, 自回归, 点云条件, UV 域, 曲面求交, 水密性, 下游可用性

## 一句话总结
针对既有 B-rep 生成方法依赖均匀采样点/网格表示、牺牲原生曲面类型与参数的问题，ParaCAD 提出**以曲面为中心（surface-centric）的自回归框架**直接操作原生参数曲面：每个面用固定 13-token 块显式编码其**精确曲面类型（平面/圆柱/圆锥/球/环/自由曲面）+ 连续参数 + 约束 UV 域**，先自回归生成这些参数曲面，再通过**全局曲面求交**恢复边与顶点、拼成有效 B-rep。点云条件下语义保真 F1 达 **0.784**（NVDNet 0.502、Point2CAD 0.125），六类曲面 F1 全面领先，保留 CAD 语义与下游可编辑性。

## 背景与动机
B-rep 是 CAD 主导表示，但已有生成方法（DeepCAD/SolidGen/BrepGen 等）大多依赖均匀采样的点或网格几何表示——把曲面离散成点云/体素/控制点序列。这带来两个问题：
1. **丢失原生语义**：精确的曲面类型（圆柱、圆锥、环面）与参数被离散化后丢失，几何保真度受限；
2. **下游不可用**：生成的模型没有参数化曲面，无法直接在 CAD 软件里编辑、仿真或制造。

ParaCAD 的出发点是：**直接从原生参数曲面生成 B-rep**，把点云条件生成放到 B-rep 合成的核心，让结果既是用户引导的重建工具，又能无缝接入现有 3D 生成管线。

## 核心问题
如何让自回归模型直接生成原生参数曲面（而非离散点/网格），并保证这些曲面能确定性地拼成拓扑有效、水密、可编辑的 B-rep？

## 方法详解

### 整体框架（三模块）
1. **Surface Tokenizer（曲面分词器）**：把每个有界参数曲面序列化为固定长度 13-token 块；
2. **自回归生成器**：在点云条件下，按序列生成所有面的 token；
3. **后处理（Post-Processing）**：曲面求交 + 面片选择，拼成有效 B-rep。

### 关键设计
- **曲面中心 tokenization（核心）**：每个面用原生参数曲面表示——曲面类型 τ∈{平面、圆柱、圆锥、球、环、自由曲面} + 内参 β（形状参数，如半径、半角）+ 外参 π（位置与朝向）+ 矩形 UV 域 [u_min,u_max]×[v_min,v_max]。13 个 token 显式编码这些量；解析曲面用规范表示（如圆锥先定义为单位尺度、对齐 Z 轴），让同一个 Transformer 能同时处理规则圆柱与不规则自由曲面。
- **确定性排序**：为得到确定的序列顺序，按面的放置位置对 z、x、y 词典序优先排序后 tokenize，序列两端加 [start]/[end]。
- **自回归建模**：p_γ(s|P)=∏ p_γ(s_t|s_<t, P)，用 teacher forcing 最小化 token 级交叉熵；码本大小选 1024（消融显示 2048/1024 validity 相近 ~98%，512 掉到 92.78%）。
- **几何后处理（split-and-selection）**：
  - **UV 延拓与求交**：在 UV 空间精确延拓曲面域（而非插值几何）制造重叠，检测相邻曲面相切关系并调整参数保证相交，然后曲面-曲面求交、切分成小面片；
  - **点云驱动的面片选择**：对每个面片算 point coverage score（采样查询点，检查距离与法向是否被输入点云支撑），选出与点云最吻合的一组面片，得到最终 B-rep。

### 训练与数据
构建超 58 万 CAD 模型的数据集；对比基线 ParseNet/SEDNet+Point2CAD、HoLa、NVDNet，测试集 1000 个随机形状（P2CAD/NVDNet 用完整 10240 点，HoLa/ParaCAD 用 4096 点；生成方法取 best-of-16 / best-of-4）。

## 实验关键数据

**点云条件 B-rep 生成（几何 + 语义保真）**

| 方法 | CD(×10⁻²)↓ | SP↑ | SR↑ | F1↑ |
|---|---|---|---|---|
| P2CAD (ParseNet) | 4.266 | 0.133 | 0.314 | 0.177 |
| P2CAD (SEDNet) | 1.470 | 0.091 | 0.247 | 0.125 |
| HoLa | 3.650 | – | – | – |
| NVDNet | 1.207 | 0.475 | 0.592 | 0.502 |
| **Ours** | **1.140** | **0.797** | **0.776** | **0.784** |

**按曲面类型的 F1（越高越好）**

| 方法 | 平面 | 圆柱 | 圆锥 | 球 | 环 | 自由曲面 |
|---|---|---|---|---|---|---|
| P2CAD | 0.3053 | 0.1960 | 0.0643 | 0.0120 | – | – |
| NVDNet | 0.5893 | 0.3968 | 0.4566 | 0.0390 | 0.0458 | – |
| **Ours** | **0.8229** | **0.6508** | **0.7189** | **0.6799** | **0.6082** | **0.4870** |

**保真度-有效性权衡（后处理配置）**

| 配置 | λ | w_b | CD↓ | Validity↑ |
|---|---|---|---|---|
| Best fidelity | 0.9 | 0.0 | 0.083 | 39.0% |
| Balanced | 0.6 | 3.0 | 0.088 | 67.5% |
| Best validity | 0.3 | 5.0 | 0.095 | 77.5% |

## 亮点 / 我学到了什么
1. **「原生参数曲面」而非离散几何是关键跃迁**：13-token 显式编码曲面类型 + 连续参数 + UV 域，让生成的 B-rep 保留 CAD 语义，可直接编辑——这正是「AI 生成」走向「工业可用」的分水岭。
2. **在 UV 域做精确求交**：延拓 UV 域而非插值几何，配合相切关系检测，保证了拓扑恢复的鲁棒性——用对表示做对操作，而不是靠网络硬拟合。
3. **语义指标（SP/SR/F1）比 CD 更能反映 B-rep 质量**：F1 0.784 vs NVDNet 0.502 的差距远大于 CD 1.140 vs 1.207——「曲面类型对不对」比「点靠得近不近」更本质。
4. **保真度-有效性可调**：通过 λ/w_b 在 CD 与 validity 间权衡（39%→77.5%），给了工程落地时的旋钮。

## 局限与展望
- 依赖输入点云质量，点云稀疏/噪声大时曲面拟合与面片选择会退化；
- 后处理（求交 + 选择）是确定性的几何步骤，网络与后处理之间的误差如何联合优化未讨论；
- 自回归序列仍受面数影响（长序列效率与误差累积）；
- 作者列出局限性章节，未在本文中完全展开。

## 与相关工作的对比
- **vs DeepCAD / SkexGen（命令序列）**：ParaCAD 不预测建模命令，直接生成参数曲面，不依赖构造历史；
- **vs BrepGen / DTGBrepGen（离散潜在 + 扩散）**：ParaCAD 用显式参数曲面 token，保留曲面语义与可编辑性；
- **vs NVDNet / Point2CAD（分割 + 拟合）**：ParaCAD 联合生成曲面类型与参数，六类曲面 F1 全面领先；Point2CAD 是「先分割后重建」的两段式，误差累积明显。

## 与我的研究方向的关联
ParaCAD 的「保留原生参数语义 + 下游可编辑」与 DSO-v2 追求的「生成即可用」目标一致。对我而言，它的价值在于：如果结构强度对齐要落到 FEA，那么**生成表示必须保留可解析、可网格化的曲面语义**（而非离散点云），否则无法可靠地接 fTetWild 生成 C3D4 四面体网格。ParaCAD 的 UV 域求交与水密性保证，是「AI 生成曲面 → 可靠网格化 → CalculiX 求解」链路的前置条件。

## 评分
8.5/10 — 参数曲面表示 + 自回归 + 几何后处理的链路清晰，曲面类型 F1 提升显著，实验扎实；局限在后处理与网络的联合优化不足。

## 相关论文
- [DualBrep: 双场连续表示统一 B-rep 几何与拓扑](dualbrep_a_dual_field_continuous_representation_for_b_rep_modelling.md)
- [BrepForge: 分解式 B-rep 合成](brepforge_factorized_b_rep_synthesis_via_wireframe_composition_and.md)
- [BrepGen: 结构化潜在几何的 B-rep 扩散生成](brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [Flatten the Complex: k-Cell 粒子联合 B-rep 生成](flatten_the_complex_joint_b_rep_generation_via_compositional_k_cell.md)
