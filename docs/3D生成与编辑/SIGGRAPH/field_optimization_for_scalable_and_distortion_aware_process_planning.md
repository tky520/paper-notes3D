---
title: >-
  [论文解读] 面向可扩展、变形感知的增减材混合制造工艺规划的场优化方法
description: >-
  [ACM TOG 2026][Manchester/Charlie Wang组] 针对混合制造(AM+SM)工艺规划依赖离散/确定性表达、对体素分辨率敏感且忽略中间结构变形的问题，提出连续场(field)表示 + 数值优化框架：GE-Bracket 上制造时间估降 68.3%，支撑率/跳刀数/制造时间全面优于体素法（Femur 跳刀 6683 vs 61934，制造时间 65852s vs 165815s），且保留小特征、几何误差更小、刀路更连续，自然扩展到 3轴增材+5轴减材平台。
tags:
  - "ACM TOG 2026"
  - "3D生成与编辑"
  - "混合制造"
  - "工艺规划"
  - "场优化"
  - "变形感知"
  - "有限元"
  - "增材减材"
  - "Manchester"
---
# Field Optimization for Scalable and Distortion-Aware Process Planning in Hybrid Additive-Subtractive Manufacturing

**期刊**: ACM Transactions on Graphics (TOG) 2026, Article 252
**DOI**: [10.1145/3842560](https://doi.org/10.1145/3842560)
**作者**: Yongxue Chen, Tao Liu, Aoran Lyu, Yu Jiang, Neelotpal Dutta, Charlie C.L. Wang（University of Manchester）
**领域**: 数字制造 / 工艺规划 / 连续场优化 / 有限元
**关键词**: hybrid manufacturing, field optimization, distortion-aware, additive-subtractive, voxel-based, FEA, support ratio, toolpath continuity

## 一句话总结
曼彻斯特大学 Charlie Wang 组把**增材—减材混合制造（HM）工艺规划**从离散体素表述改为**连续场优化**：制造状态用连续场表示，规划问题变成数值优化，从而自然扩展到大模型与精细特征、生成更平滑的刀具运动，并在优化目标中显式加入中间结构变形（distortion）约束。GE-Bracket 上**制造时间估计降低 68.3%**，支撑率、跳跃次数（#Jumps）全面优于体素法（如 GE-Bracket #Jumps 4,934 vs 53,959），几何近似误差更小且保留小特征，计算时间与低分辨率体素法相当。

## 研究背景与动机
**领域现状与现有痛点**：
混合制造（增材 AM + 减材 SM）能兼顾复杂形状与高精度，但工艺规划（决定增/减材操作序列）很难：现有方法用离散或确定性表述，导致①制造时间未优化；②规划对体素分辨率敏感；③**未显式考虑制造中间结构的变形**——中间态刚度不足会因热/力变形导致最终误差。体素法在大尺寸/精细特征模型上计算时间爆炸（论文图中 500mm 模型体素法约 600,000s），且分辨率敏感性限制了可扩展性。

**核心问题与本文思路**：
如何把混合制造工艺规划从离散体素表述升级为连续场优化，使规划对尺寸/特征尺度不敏感、显式控制中间结构变形，并大幅缩短制造时间？


## 方法详解

### 连续场表示 + 数值优化
- **用连续场（continuous fields）表示制造状态**，替代离散体素/确定性序列；
- 把工艺规划表述为对连续场的**数值优化问题**，目标同时包含：制造时间、变形、支撑率、几何误差、操作连续性；
- 损失项（从消融表可见）：
  - $\mathcal{L}_{shp}$ 形状误差；
  - $\mathcal{L}_{str}$ 结构/变形项；
  - $\mathcal{L}_{vol}$ 体积项；
  - $\mathcal{L}_{spt}$ 支撑项；
  - $\mathcal{L}_{cAM}$ / $\mathcal{L}_{cSM}$ 增材/减材操作连续性项。

### 关键优势
1. **尺度可扩展**：连续场自然适配大尺寸与精细特征，计算时间不像体素法随分辨率爆炸（Fig.1 中 100→500mm 体素法从 ~5000s 飙到 ~600000s）；
2. **变形感知**：优化目标显式包含中间结构的 FEA 位移（distortion-aware）；
3. **平滑操作序列**：局部刀具运动速度频谱更连续（低频占比低、高频集中），减少 jumps；
4. **可扩展到 3 轴增材 + 5 轴减材** 的先进混合平台。

## 实验关键数据

**六个模型：Ours vs Voxel-Based**

| Model | Genus | Pre-proc (s) | Computing (s) | Post-proc (s) | Support Ratio Ours / Voxel | # Jumps Ours / Voxel | Fab. Time (s) Ours / Voxel |
|---|---|---|---|---|---|---|---|
| GE-Bracket | 20 | 769.90 | 9,282.20 | 2,833.90 | 28.39% / 43.02% | 4,934 / 53,959 | 44,351.93 / 139,770.48 |
| MBB Beam | 17 | 5.49 | 9,408.57 | 643.56 | 41.23% / 35.56% | 1,169 / 3,533 | 9,660.46 / 10,466.06 |
| Femur | 98 | 368.15 | 1,592.60 | 1,131.89 | 13.16% / 42.53% | 6,683 / 61,934 | 65,852.14 / 165,814.95 |
| Cantilever Bracket | 6 | 51.26 | 12,476.60 | 505.96 | 5.70% / 11.46% | 2,773 / 12,660 | 14,617.38 / 41,673.57 |
| Spiral Ellipsoid | 0 | 2,543.80 | 43,737.40 | 2,292.18 | 36.17% / 131.98% | 6,049 / 174,994 | 29,416.53 / 412,904.29 |
| Fertility | 4 | 268.77 | 14,166.20 | 1,060.06 | 17.51% / 17.80% | 3,678 / 24,564 | 20,094.98 / 76,145.38 |

> GE-Bracket 制造时间 44,352s vs 139,770s（**降 68.3%**）；Femur 跳刀 6,683 vs 61,934（降 89%）；Spiral Ellipsoid 制造时间 29,417s vs 412,904s（降 93%）。优势在高 genus / 复杂模型上尤为显著。

**分辨率敏感性消融（GE-Bracket）**

| Init. Res. | Time (s) | L_shp | L_str | L_vol | L_spt | L_cAM | L_cSM |
|---|---|---|---|---|---|---|---|
| 50×29×17 | 0.43 | 0.0199 | 0.087 | 0.48 | 0.0037 | 0.0005 | 0.0028 |
| 100×59×35 | 25.45 | 0.0196 | 0.038 | 0.38 | 0.0035 | 0.0005 | 0.0037 |
| 150×89×53 | 367.98 | 0.0192 | 0.016 | 0.31 | 0.0030 | 0.0004 | 0.0034 |

> 随分辨率提高，形状/结构/体积损失稳定下降（不像体素法结果随分辨率剧烈波动），证明连续场表述对分辨率不敏感——这是核心卖点的直接证据。

**最大位移分布（Fig.1）**：0.00mm 处体素法 0%、场法 0%；0.04mm 处体素法 1%、场法 5%；其余区间两者都接近 0——整体变形都控制在极小范围。

## 亮点与洞察
- **连续场替代离散体素**：这是"表示决定上限"的典范——换个表示，分辨率敏感性、时间爆炸、特征丢失一并缓解。
- **变形感知进入优化目标**：不是后处理补偿，而是在规划阶段就把中间结构刚度/变形纳入——"制造过程仿真"与"工艺规划"真正耦合。
- **多目标损失设计**：形状+结构+体积+支撑+增材连续性+减材连续性，6 个损失项各司其职——复杂工程优化的完整范式。
- **跳刀数（#Jumps）作为效率指标**：刀具运动连续性直接影响实际机器耗时与磨损，比单纯"体素数"更贴近物理。

## 局限与展望
- 连续场优化的预处理/计算时间仍不低（GE-Bracket 预处 770s + 计算 9,282s + 后处 2,834s）。
- 变形预测依赖 FEA 精度，材料/热过程模型若不准会误导规划。
- 案例集中在金属混合制造器械件，未覆盖更广材料与工艺。

## 相关工作与启发
- **vs Voxel-Based [Chen et al. 2025a]**：场法制造时间降 68–93%、跳刀降 85–97%、对分辨率不敏感、保留小特征；体素法在大模型上时间爆炸。
- **vs 确定性工艺规划**：场法显式优化时间/变形，而非按固定规则生成序列。
- **vs 拓扑优化（如 Stress Relief / Worst-case 类）**：拓扑优化管"最终形状"，工艺规划管"如何造出来"，本文把两者通过中间结构变形连接起来。

## 与我的研究方向的关联

这篇把增减材混合制造工艺规划从体素改成连续场优化、显式加入变形约束。对 CAD 生成与编辑，它代表「面向制造的设计（DFM）」这条线——生成/编辑的模型要考虑可制造性与变形；理解它的连续场优化，对我把可制造性纳入 CAD 生成评价很有参考，也呼应了 CAD 与制造协同的趋势。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 连续场表述替代体素做混合制造工艺规划，变形感知
- 实验充分度: ⭐⭐⭐⭐⭐ 6 模型 + 分辨率消融 + FEA 位移分布 + 频谱分析
- 写作质量: ⭐⭐⭐⭐ TOG 2026，工程优化链条完整
- 价值: ⭐⭐⭐⭐ 连续场表示与多目标损失设计，对结构优化建模有直接借鉴

## 相关论文
- [\[ACM TOG 2012\] Stress Relief: Improving Structural Strength of 3D Printable Objects](stress_relief_improving_structural_strength_of_3d_printable_objects.md)
- [\[ACM TOG 2013\] Worst-case Structural Analysis](worst_case_structural_analysis.md)
- [\[SCF 2025\] MechStyle: FEA-Augmented Stylization](../others/mechstyle_augmenting_generative_ai_with_mechanical_simulation_to.md)
- [\[ACM TOG 2016\] Stochastic Structural Analysis for Context-Aware Design and Fabrication](stochastic_structural_analysis_for_context_aware_design_and_fabrication.md)
