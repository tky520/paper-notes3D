---
title: >-
  3D生成与编辑 · SIGGRAPH 论文汇总 · 17 篇论文解读
description: >-
  17 篇 SIGGRAPH（SIGGRAPH / SIGGRAPH Asia / ACM TOG）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "SIGGRAPH"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "autoregressive_b_rep_shape_generation_with_parametric_surfaces_paracad/"
    t: "Autoregressive B-Rep Shape Generation with Parametric Surfaces (ParaCAD)"
  - u: "b_repler_language_guided_editing_of_cad_models/"
    t: "B-repLer: Language-guided Editing of CAD Models"
  - u: "brepforge_factorized_b_rep_synthesis_via_wireframe_composition_and/"
    t: "BrepForge: Factorized B-rep Synthesis via Wireframe Composition and Boundary-Conditioned Surface Instantiation"
  - u: "dualbrep_a_dual_field_continuous_representation_for_b_rep_modelling/"
    t: "DualBrep: A Dual-Field Continuous Representation for B-rep Modelling"
  - u: "field_optimization_for_scalable_and_distortion_aware_process_planning/"
    t: "Field Optimization for Scalable and Distortion-Aware Process Planning in Hybrid Additive-Subtractive Manufacturing"
  - u: "flatten_the_complex_joint_b_rep_generation_via_compositional_k_cell/"
    t: "Flatten The Complex: Joint B-Rep Generation via Compositional k-Cell Particles"
  - u: "img2cadseq_image_to_cad_generation_via_sequence_based_diffusion/"
    t: "Img2CADSeq: Image-to-CAD Generation via Sequence-Based Diffusion"
  - u: "multi_agent_cad_code_generation_cad_factory/"
    t: "Multi-Agent CAD Code Generation (CAD-Factory)"
  - u: "autobrep_autoregressive_b_rep_generation_with_unified_topology_and/"
    t: "AutoBrep: Autoregressive B-Rep Generation with Unified Topology and Geometry"
  - u: "brepdiff_single_stage_b_rep_diffusion_model/"
    t: "BrepDiff: Single-Stage B-rep Diffusion Model"
  - u: "hola_b_rep_generation_using_a_holistic_latent_representation/"
    t: "HoLa: B-Rep Generation using a Holistic Latent Representation"
  - u: "stitch_a_shape_bottom_up_learning_for_b_rep_generation/"
    t: "Stitch-A-Shape: Bottom-up Learning for B-Rep Generation"
  - u: "brepgen_a_b_rep_generative_diffusion_model_with_structured_latent/"
    t: "BrepGen: A B-rep Generative Diffusion Model with Structured Latent Geometry"
  - u: "fusion_360_gallery_a_dataset_and_environment_for_programmatic_cad/"
    t: "Fusion 360 Gallery: A Dataset and Environment for Programmatic CAD Construction from Human Design Sequences"
  - u: "stochastic_structural_analysis_for_context_aware_design_and_fabrication/"
    t: "Stochastic Structural Analysis for Context-Aware Design and Fabrication"
  - u: "worst_case_structural_analysis/"
    t: "Worst-case Structural Analysis"
  - u: "stress_relief_improving_structural_strength_of_3d_printable_objects/"
    t: "Stress Relief: Improving Structural Strength of 3D Printable Objects"
item_total: 17
---

# 🎨 SIGGRAPH

**3D生成与编辑** · **17** 篇论文解读 · SIGGRAPH / SIGGRAPH Asia / ACM TOG

📌 **同领域跨会议浏览：** [📷 CVPR (26)](../CVPR/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧪 ICML (7)](../ICML/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（17 篇）

### B-rep 直接生成 { #c1 }

<span class="pn-year">2026</span> · **[Autoregressive B-Rep Shape Generation with Parametric Surfaces (ParaCAD)](autoregressive_b_rep_shape_generation_with_parametric_surfaces_paracad.md)** : 针对既有 B-rep 生成方法依赖均匀采样点/网格表示、牺牲原生曲面类型与参数的问题，ParaCAD 提出**以曲面为中心（surface-centric）的自回归框架**直接操作原生参数曲面：每个面用固定 13-token 块显式编码其**精确曲面类型（平面/圆柱/圆锥/球/环/自由曲面）+ 连续参数 + 约束 UV 域**，先自回归生成这些参数曲面，再通过**全局曲面求交**恢复边与顶点、拼成有效 B-rep。点云条件下语义保真 F1 达 **0.784**（NVDNet 0.502、Point2CAD 0.125），六类曲面 F1 全面领先，保留 CAD 语义与下游可编辑性。

<span class="pn-year">2026</span> · **[BrepForge: Factorized B-rep Synthesis via Wireframe Composition and Boundary-Conditioned Surface Instantiation](brepforge_factorized_b_rep_synthesis_via_wireframe_composition_and.md)** : 中科大 GCL 提出 BrepForge，基于 B-rep 的一个根本不对称——**线框组合涉及高熵结构决策、内部曲面几何主要受其边界环约束**——把 B-rep 合成分解为两阶段：① **面感知自回归模型**把线框序列化为显式编码 V-E-F 层级连通的结构化序列，产出拓扑完整骨架；② **边界条件曲面实例化**用从边界导出的**免学习几何先验**填充精确曲面几何，把复杂合成转为结构化精修。B-rep 生成 COV 72.65%、MMD 1.24、JSD 0.92、Valid 70.9%、CC 47.2，全面超 BrepGen/DTGBrepGen/BrepDiff；线框生成 COV 76.27% 也领先。

<span class="pn-year">2026</span> · **[DualBrep: A Dual-Field Continuous Representation for B-rep Modelling](dualbrep_a_dual_field_continuous_representation_for_b_rep_modelling.md)** : Autodesk AI Lab 提出 DualBrep——把 B-rep 这个「连续参数曲面 + 离散拓扑图」的异构结构，重写成两个空间对齐的**连续标量场**：**SDF** 编码整体形状几何、**UDF**（通过曲面元素的广义 Voronoi 划分 GVD）隐式编码拓扑分割；两场压进**同一个潜在空间**后，用 Flow Matching 从单个 code 联合采样几何与拓扑，避开自回归 B-rep 预测器的误差累积；最后用**可学习 rebuilder** 从连续场直接抽出含棱柱与自由曲面的解析 B-rep（含面-边邻接、裁剪曲线）。点云→B-rep 逆向工程 validity **76.34%**（HoLa 73.98%、NVDNet 12%），还支持单图/点云条件直接生成水密 B-rep。

<span class="pn-year">2026</span> · **[Flatten The Complex: Joint B-Rep Generation via Compositional k-Cell Particles](flatten_the_complex_joint_b_rep_generation_via_compositional_k_cell.md)** : 针对 B-rep 作为几何胞腔复形「拓扑与几何在不同阶 k-cell（顶点/边/面）间纠缠」的难题，提出把层级复形**拍平为无序粒子集**的新范式：每个拓扑实体编码为粒子组合，**相邻单元在界面共享相同潜在**以促进沿共享边界的几何耦合，从而解耦刚性层级、统一点/边/面，具备全局上下文地**联合生成拓扑与几何**；用组合式单元 VAE（CC-VAE）+ Rectified Flow 生成，支持无条件、单图/点云条件重建、局部修补，还能直接合成线框等非流形结构。ABC 上 validity **66.50%**（BrepGen 40.32%、DTGBrepGen 62.14%），且推理时增加粒子数可免重训提升有效性（scaling law）。

<span class="pn-year">2025</span> · **[AutoBrep: Autoregressive B-Rep Generation with Unified Topology and Geometry](autobrep_autoregressive_b_rep_generation_with_unified_topology_and.md)** : Autodesk 提出 AutoBrep——用**单一自回归 Transformer** 按 B-Rep 面邻接图的广度优先逆序（breadth-first reversal）逐步生成几何与拓扑：核心是统一 token 化方案，把几何图元（曲面/曲线）编码为潜在几何 token、结构关系编码为特殊拓扑引用 token，几何与拓扑统一为离散 token 序列用 next-token prediction 生成；COV 71.49%、JSD 0.97、Valid 70.8%、推理仅 0.46s，全面超越 BRepGen/HoLa/DTGBrepGen，且统一 token 化原生支持 B-Rep 自动补全（保证输出精确保留条件面几何）。

<span class="pn-year">2025</span> · **[BrepDiff: Single-Stage B-rep Diffusion Model](brepdiff_single_stage_b_rep_diffusion_model.md)** : 首尔大学与 MIT 提出 BrepDiff——针对多阶段级联 B-rep 生成方法因阶段间非确定性依赖而无法融入用户编辑的问题，提出**单阶段扩散模型**：用 masked UV grid 表示（面上结构化点采样）作为 diffusion transformer 输入，引入异步位移噪声调度（asynchronous shifted noise schedule）改善训练信号；显式表示让用户能直观理解并自由设计曲面几何而不受拓扑有效性约束，连通性从面布局推导、后处理成有效实体；质量对标级联 SOTA，同时解锁形状补全、合并、插值等强大编辑能力，推理比 BRepGen 快一个量级（PNDM 8.28s vs 29.32s）。

<span class="pn-year">2025</span> · **[HoLa: B-Rep Generation using a Holistic Latent Representation](hola_b_rep_generation_using_a_holistic_latent_representation.md)** : 提出 HoLa——针对 B-Rep 异质图元（面/曲线/顶点）缺乏统一表示、导致生成模型需多步管线（SolidGen 逐步指针选择、BRepGen 拓扑与几何分离）的难题，把 B-Rep 编码为**单一连续整体潜在向量（holistic latent）**，用神经求交模块统一学习几何与拓扑；在 DeepCAD 上成功率 82.68%（BRepGen 47.74%、DeepCAD 50.82%），Val/LFD/Cov/MMD/JSD 全面更优；还可用于点云到 B-Rep 重建，几何/拓扑指标超越 HPNet/SEDNet + Point2CAD。

<span class="pn-year">2025</span> · **[Stitch-A-Shape: Bottom-up Learning for B-Rep Generation](stitch_a_shape_bottom_up_learning_for_b_rep_generation.md)** : 中科院自动化所（BrepGPT 同组）提出 Stitch-A-Shape——**首个显式分离拓扑模块与几何模块、直接联合建模二者的 B-rep 生成框架**：用自底向上「缝合」（stitching）表示模仿 B-Rep 原生数据结构，从顶点→曲线→边界环→面逐步装配；几何模块决定顶点/曲线/曲面控制点的空间配置，拓扑模块建立连接关系并识别外环/内环。不同于「只学其一、后处理恢复另一个」的既有方法，它能处理拓扑/几何歧义、开放曲面与复合实体。DeepCAD 上 COV **77.12%**（BrepGen 73.87）、MMD 1.00、Valid 64.9%，单样本生成 **0.021s vs BrepGen 16.27s（约 775×）**；ABC 上 COV 69.00 vs 57.92，还支持类条件生成与 B-Rep 自动补全。

<span class="pn-year">2024</span> · **[BrepGen: A B-rep Generative Diffusion Model with Structured Latent Geometry](brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)** : Simon Fraser University 与 Autodesk 提出 BrepGen——**首个直接输出 B-rep 的扩散生成模型**：把 B-rep 表示为 novel 的结构化潜在几何层次树（根节点=整个 CAD 实体，面/边/顶点逐层生成子节点，节点存全局包围盒 + 描述局部形状的潜在码），用**节点复制隐式表达拓扑**（两个面共享的边在树中出现两次，T 型 junction 顶点出现六次），Transformer 扩散从根到叶逐步去噪节点特征并检测合并重复节点以恢复拓扑；首次生成含自由曲面与双曲面的复杂 B-rep，还支持 CAD 自动补全与设计插值。COV 71.26、JSD 0.09（远优于 SolidGen 1.31）、Valid 62.9%，全面超越既有方法。

### 命令序列生成 { #c2 }

<span class="pn-year">2021</span> · **[Fusion 360 Gallery: A Dataset and Environment for Programmatic CAD Construction from Human Design Sequences](fusion_360_gallery_a_dataset_and_environment_for_programmatic_cad.md)** : Autodesk 团队发布 Fusion 360 Gallery——一个仅用 sketch 和 extrude 两种操作的简洁 CAD 语言、8,625 条真实人类设计序列数据集，以及把 CAD 程序建造过程建模为马尔可夫决策过程（MDP）的交互式环境 Fusion 360 Gym，并用神经引导搜索在 CAD 重建任务上验证，为程序化 CAD 的机器学习研究奠定基础设施。

### LLM 生成代码 { #c3 }

<span class="pn-year">2026</span> · **[Multi-Agent CAD Code Generation (CAD-Factory)](multi_agent_cad_code_generation_cad_factory.md)** : 北京理工大学与南洋理工大学提出 CAD-Factory——把现有 LLM-based CAD 方法"把建模当扁平文本生成"的做法，重构为**结构化程序合成**：核心贡献是一个新的问题建模 + 可学习的层次化 CAD 程序表示（把结构拓扑与参数实例化解耦），并采用 manager-programmer-reviewer 多智能体架构（规划 agent 推断程序层次、编码 agent 初始化符号与数值参数、评估模块强制结构有效性与几何可行性）；支持直接程序合成、语言引导编辑、无条件/多样设计探索。ACC_ast 82.81、F1 76.06、MCD 2.90、JSD 1.18，全面超越通用 LLM（GPT-4/Claude-4）与任务专用方法（Text2CAD/CADFusion）。

### CAD 编辑 { #c4 }

<span class="pn-year">2026</span> · **[B-repLer: Language-guided Editing of CAD Models](b_repler_language_guided_editing_of_cad_models.md)** : UCL 与 Adobe Research 等提出 B-repLer——首个**无需构造历史、直接在 B-Rep（边界表示）潜在空间**做生成式 CAD 编辑的框架：把高级自然语言指令（如"加个轴承座""修改顶面用于安装"）映射到 B-Rep 几何的细粒度修改，能处理从简单棱柱到 B-Spline 自由曲面的广泛几何，支持多重编辑且保持未改动区域的身份；为支撑研究，提出首个大规模配对数据集 **BrepEDIT-240K**，用现有 CAD 工具 + mLLM 自动生成/校验/规模化，完全不依赖外部标注。人类偏好 61.6%（CAD-Editor 仅 38.4%），可编辑性 D-CLIP 0.34 领先。

### 逆向工程 { #c5 }

<span class="pn-year">2026</span> · **[Img2CADSeq: Image-to-CAD Generation via Sequence-Based Diffusion](img2cadseq_image_to_cad_generation_via_sequence_based_diffusion.md)** : 针对单视图图像重建高质量 B-rep 的三大难题（拓扑约束复杂、操作序列冗长、2D 图像与 3D CAD 的模态鸿沟），清华提出 Img2CADSeq 多阶段流水线：把 CAD 操作序列编码进**三级层次码本**（Extrude-Block 全局语义 / Sketch-Patch 拓扑布局 / Curve-Cluster 局部曲线，遵循「轮廓优于细节」并用局部坐标保平移不变性），用**由粗到细点云作中间表示**（Dens3R + PEFT + 不确定性感知 DGCNN），以 InfoNCE 对比学习对齐点云与 CAD 序列嵌入，再让 VQ-Diffusion 生成结构化序列、解码为可直接用于商业软件的**标准 STEP 文件**。图像条件 CD 1.21×10⁻²、HF 2.2%、Seg Acc 97.2%（CADDreamer 1.36/2.4/96.1%）；无条件 MMD 0.958、COV 80.17% 全面领先；配套 CAD-220K 与 PrintCAD 数据集。

### 物理可行性 { #c6 }

<span class="pn-year">2026</span> · **[Field Optimization for Scalable and Distortion-Aware Process Planning in Hybrid Additive-Subtractive Manufacturing](field_optimization_for_scalable_and_distortion_aware_process_planning.md)** : 曼彻斯特大学 Charlie Wang 组把**增材—减材混合制造（HM）工艺规划**从离散体素表述改为**连续场优化**：制造状态用连续场表示，规划问题变成数值优化，从而自然扩展到大模型与精细特征、生成更平滑的刀具运动，并在优化目标中显式加入中间结构变形（distortion）约束。GE-Bracket 上**制造时间估计降低 68.3%**，支撑率、跳跃次数（#Jumps）全面优于体素法（如 GE-Bracket #Jumps 4,934 vs 53,959），几何近似误差更小且保留小特征，计算时间与低分辨率体素法相当。

<span class="pn-year">2016</span> · **[Stochastic Structural Analysis for Context-Aware Design and Fabrication](stochastic_structural_analysis_for_context_aware_design_and_fabrication.md)** : Disney Research、Cornell、Adobe Research 等提出用**失败概率（probability of failure）**作为物件脆弱性的语义化且力学有意义的度量：随机有限元法（SFEM）结合快速刚体仿真（模拟真实世界载荷，含持续/瞬时摩擦接触）计算空间变化的失败概率；在 30+ 3D 打印模型上验证，算法预测了 **>90%** 的实际观察到的失败；并把失败概率嵌入应力约束拓扑优化，用于设计承重支架与鲁棒 3D 打印物件。降维技术使计算加速 9–21 倍。

<span class="pn-year">2013</span> · **[Worst-case Structural Analysis](worst_case_structural_analysis.md)** : 纽约大学提出 Worst-case Structural Analysis——仅凭物体几何与材料属性、**无需指定载荷或手工载荷设置**，自动识别 3D 打印模型的结构问题：通过求解约束优化问题确定"最容易导致高局部应力或大变形的最坏载荷分布"；虽然一般形式计算成本极高，但近似方法把它化为特征问题 + 线性规划序列，能对广泛打印模型快速求解；弱区域提取比暴力方法快 625–10527 倍，计算与实验验证其对断裂位置/极端变形的良好预测能力。

<span class="pn-year">2012</span> · **[Stress Relief: Improving Structural Strength of 3D Printable Objects](stress_relief_improving_structural_strength_of_3d_printable_objects.md)** : Purdue University 与 Adobe 提出 Stress Relief——自动检测并修正 3D 打印模型结构问题的系统：用轻量结构分析求解器结合 3D 中轴（medial axis）近似检测高应力区域，再用三种手段组合修正——掏空（hollowing）、加厚（thickening）、插入支撑（strut insertion）；检测与修正反复迭代直到问题消除，产出与原模型视觉相似但结构完整性大幅提升的模型。实验中应力降低 49–79%、材料用量基本不变，是"几何→FEA→自动修正"闭环的奠基性工作。
