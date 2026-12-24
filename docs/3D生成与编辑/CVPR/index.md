---
title: >-
  3D生成与编辑 · CVPR 论文汇总 · 26 篇论文解读
description: >-
  26 篇 CVPR（CVPR）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "CVPR"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "aeroagent_a_vision_physics_decision_framework_for_aerodynamic_vehicle/"
    t: "AeroAgent: A Vision-Physics-Decision Framework for Aerodynamic Vehicle Design"
  - u: "brepgaussian_cad_reconstruction_from_multi_view_images_with_gaussian/"
    t: "BRepGaussian: CAD Reconstruction from Multi-View Images with Gaussian Splatting"
  - u: "brepvgae_variational_graph_autoencoder_with_unified_latent/"
    t: "BrepVGAE: Variational Graph Autoencoder with Unified Latent Representation for B-rep"
  - u: "cad_refiner_a_unified_framework_for_cad_generation_and_iterative_editing/"
    t: "CAD-Refiner: A Unified Framework for CAD Generation and Iterative Editing"
  - u: "cadfs_a_big_cad_program_dataset_and_framework_for_computer_aided/"
    t: "CADFS: A Big CAD Program Dataset and Framework for Computer-Aided Design with Large Language Models"
  - u: "circular_dpo_aligning_multi_stage_3d_generative_models_via_preference/"
    t: "Circular-DPO: Aligning Multi-Stage 3D Generative Models via Preference Feedback Loop"
  - u: "hifi_brep_high_fidelity_latent_representation_for_robust_b_rep/"
    t: "HiFi-BRep: High-Fidelity Latent Representation for Robust B-Rep Generation"
  - u: "lam_language_articulated_object_modelers/"
    t: "LAM: Language Articulated Object Modelers"
  - u: "native_and_compact_structured_latents_for_3d_generation_trellis_2/"
    t: "Native and Compact Structured Latents for 3D Generation (TRELLIS 2)"
  - u: "parse_part_aware_relational_spatial_modeling/"
    t: "PARSE: Part-Aware Relational Spatial Modeling"
  - u: "pp_brep_few_shot_b_rep_classification_with_hybrid_graph_representation/"
    t: "PP-Brep: Few-Shot B-rep Classification with Hybrid Graph Representation"
  - u: "particulate_feed_forward_3d_object_articulation/"
    t: "Particulate: Feed-Forward 3D Object Articulation"
  - u: "pointer_cad_unifying_b_rep_and_command_sequences_via_pointer_based/"
    t: "Pointer-CAD: Unifying B-Rep and Command Sequences via Pointer-based Edges & Faces Selection"
  - u: "sketchfacegs_real_time_sketch_driven_face_editing_and_generation_with/"
    t: "SketchFaceGS: Real-Time Sketch-Driven Face Editing and Generation with Gaussian Splatting"
  - u: "text_image_conditioned_3d_generation_tigon/"
    t: "Text-Image Conditioned 3D Generation (TIGON)"
  - u: "brepgiff_lightweight_generation_of_complex_b_rep_with_3d_gat_diffusion/"
    t: "BrepGiff: Lightweight Generation of Complex B-rep with 3D GAT Diffusion"
  - u: "cad_llama_leveraging_large_language_models_for_computer_aided_design/"
    t: "CAD-Llama: Leveraging Large Language Models for Computer-Aided Design Parametric 3D Model Generation"
  - u: "cadcrafter_generating_computer_aided_design_models_from_unconstrained/"
    t: "CADCrafter: Generating Computer-Aided Design Models from Unconstrained Images"
  - u: "caddreamer_cad_object_generation_from_single_view_images/"
    t: "CADDreamer: CAD Object Generation from Single-view Images"
  - u: "dtgbrepgen_a_novel_b_rep_generative_model_through_decoupling_topology/"
    t: "DTGBrepGen: A Novel B-rep Generative Model through Decoupling Topology and Geometry"
  - u: "kiss3dgen_repurposing_image_diffusion_models_for_3d_asset_generation/"
    t: "Kiss3DGen: Repurposing Image Diffusion Models for 3D Asset Generation"
  - u: "structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis/"
    t: "Structured 3D Latents for Scalable and Versatile 3D Generation (TRELLIS)"
  - u: "richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail/"
    t: "RichDreamer: A Generalizable Normal-Depth Diffusion Model for Detail Richness in Text-to-3D"
  - u: "objaverse_a_universe_of_annotated_3d_objects/"
    t: "Objaverse: A Universe of Annotated 3D Objects"
  - u: "abc_a_big_cad_model_dataset_for_geometric_deep_learning/"
    t: "ABC: A Big CAD Model Dataset For Geometric Deep Learning"
  - u: "partnet_a_large_scale_benchmark_for_fine_grained_and_hierarchical_part/"
    t: "PartNet: A Large-scale Benchmark for Fine-grained and Hierarchical Part-level 3D Object Understanding"
item_total: 26
---

# 📷 CVPR

**3D生成与编辑** · **26** 篇论文解读 · CVPR

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧪 ICML (7)](../ICML/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（26 篇）

### B-rep 直接生成 { #c1 }

<span class="pn-year">2026</span> · **[BrepVGAE: Variational Graph Autoencoder with Unified Latent Representation for B-rep](brepvgae_variational_graph_autoencoder_with_unified_latent.md)** : 西北工业大学与 NUS 提出 BrepVGAE——**首个能整体编解码 B-rep 的变分图自编码器框架**：针对面/边异质性导致传统图表示无法统一建模的问题，把面和边都表示为图节点（统一同构节点表示），用稀疏图自编码器把完整 B-rep 结构压成紧凑全局潜在向量，再用集合式解码器（双线性层重建拓扑 + 可学习 query/cross-attention 生成所有面边节点特征）从单一潜在向量解码，两阶段训练确保几何-拓扑耦合；COV 79.82%、Valid 72.6% 超 BRepGen，在重建精度、拓扑有效性、生成多样性上全面领先，还对 CAD 零件检索与特征识别有启示。

<span class="pn-year">2026</span> · **[HiFi-BRep: High-Fidelity Latent Representation for Robust B-Rep Generation](hifi_brep_high_fidelity_latent_representation_for_robust_b_rep.md)** : 浙江大学 CAD&CG 国家重点实验室等提出 HiFi-BRep——针对现有 B-rep 生成的两类脆弱性：表示脆弱性（padding 噪声污染潜在空间）与生成脆弱性（级联误差传播 + 不可微有效性导致训练/推理失配），提出拓扑感知编码器（可学习 query 消除 padding、拓扑引导注意力防止特征污染）构建高保真潜在，并用单阶段解码器并行联合预测几何与拓扑、把核心流形约束嵌入为可微学习目标（而非推迟到后处理）；DeepCAD 上 Valid 72.2%、可编译率 90.38% 领先 SOTA，推理 3.83s（BRepGen 8.09s），消融验证完整模型有效性达 95.2%。

<span class="pn-year">2026</span> · **[PP-Brep: Few-Shot B-rep Classification with Hybrid Graph Representation](pp_brep_few_shot_b_rep_classification_with_hybrid_graph_representation.md)** : 把 CAD 的 B-rep 模型拆成「局部拓扑图 + 全局平行图 + 区域关联超图」三层混合图，配一个层次化异构 GNN，再用 RL 自适应扰动的对比预训练学通用表征、用结构感知的图 prompt 做少样本微调，在 TraceParts-11 / FabWave-31 两个零件数据集上以 1/3/5-shot 显著超过通用图 prompt 方法。

<span class="pn-year">2025</span> · **[BrepGiff: Lightweight Generation of Complex B-rep with 3D GAT Diffusion](brepgiff_lightweight_generation_of_complex_b_rep_with_3d_gat_diffusion.md)** : 西北工业大学、上海交大与 NUS 提出 BrepGiff——针对直接生成复杂 B-rep 的困难（参数化难编码、BRepGen 限 50 面以内），提出轻量方法：把 B-rep 转为 **3D 图表示**（节点=3D 空间中面质心，保留邻接与度信息；几何特征从 UV 域采样提取；顶点作为边特征），用 **GAT（图注意力网络）在度引导扩散中从局部到全局强制拓扑约束**；仅 2 张 RTX4090 即可生成 >100 面的复杂 B-rep。COV 75.52%、MMD 0.98、Valid 67.7% 超 BRepGen，参数量仅 78M（BRepGen 456M 的 1/6），训练时间减半。

<span class="pn-year">2025</span> · **[DTGBrepGen: A Novel B-rep Generative Model through Decoupling Topology and Geometry](dtgbrepgen_a_novel_b_rep_generative_model_through_decoupling_topology.md)** : 中国科学技术大学提出 DTGBrepGen——针对 B-rep 拓扑与几何复杂相互依赖、现有方法重几何轻拓扑导致结构有效性差的问题，提出**拓扑-几何解耦框架**：先用两阶段过程（独立建模边-面邻接、边-顶点邻接）生成严格有效的拓扑结构，再用 Transformer 扩散按顺序生成顶点→边→面几何（曲线/曲面用 B-spline 表示，直接学控制点分布，更精确）；在 DeepCAD/ABC/家具数据集上，拓扑有效性与几何精度全面超越 BRepGen 等方法，家具子集（桌/椅/床/沙发）COV/MMD/JSD 全面领先，有效率 88–92%。

<span class="pn-year">2019</span> · **[ABC: A Big CAD Model Dataset For Geometric Deep Learning](abc_a_big_cad_model_dataset_for_geometric_deep_learning.md)** : TU Berlin、NYU、Skoltech 等联合发布 ABC-Dataset——一个包含**超过 100 万个 CAD 模型**的数据集，每个模型由显式参数化的曲线与曲面构成，为微分量估计、面片分割、几何特征检测、形状重建提供精确真值；通过对参数描述采样可生成不同格式/分辨率的数据（点云/网格），支持公平比较多种几何学习算法。作者用法向量估计作为用例构建大规模 benchmark（7 个深度学习方法 + 5 个传统算法），奠定了后续 CAD 生成（含扩散/自回归模型）广泛依赖的基石数据。

### 命令序列生成 { #c2 }

<span class="pn-year">2026</span> · **[Pointer-CAD: Unifying B-Rep and Command Sequences via Pointer-based Edges & Faces Selection](pointer_cad_unifying_b_rep_and_command_sequences_via_pointer_based.md)** : 由 Transcengram、北航、港大、腾讯、DeepSeek、UC Berkeley 等联合提出 Pointer-CAD——针对命令序列表示"无法选择面/边→不支持倒角圆角等复杂编辑"与"连续变量离散化→拓扑错误"两大痛点，提出**基于指针的命令序列**：逐步生成时每步同时以文本描述和前序步骤生成的 B-Rep 为条件，当操作需要选择特定几何实体时，LLM 预测一个 Pointer 从候选集中选出特征最一致的实体，从而支持实体选择并降低量化误差；配套数据标注 pipeline 产出专家级自然语言描述、构建约 57.5 万 CAD 模型数据集。Arc F1 从基线 45 提到 95.14，分割误差 SegE 降到 0.11，显著优于通用大模型。

<span class="pn-year">2025</span> · **[CAD-Llama: Leveraging Large Language Models for Computer-Aided Design Parametric 3D Model Generation](cad_llama_leveraging_large_language_models_for_computer_aided_design.md)** : 复旦大学提出 CAD-Llama——用层次化标注 pipeline 和类代码格式 SPCC（Structured Parametric CAD Code，含层次语义描述）把 CAD 参数序列转成 LLM 友好的表示，通过 SPCC 自适应预训练 + CAD 专用指令微调，让 LLM 获得参数序列中的空间知识，从文本生成更复杂、更精确的参数化 CAD，超越以往自回归方法和 LLM 基线。

### LLM 生成代码 { #c3 }

<span class="pn-year">2026</span> · **[CADFS: A Big CAD Program Dataset and Framework for Computer-Aided Design with Large Language Models](cadfs_a_big_cad_program_dataset_and_framework_for_computer_aided.md)** : Applied AI Institute 与 KAUST 等提出 CADFS——以数据为中心的框架让大型 VLM 生成复杂 CAD 设计历史：引入 FeatureScript 表示 + 45 万真实 CAD 模型数据集（覆盖 15 种建模操作），用新 pipeline 重建干净、可执行的 FeatureScript 程序并提供多模态标注，微调 VLM 在文本条件 CAD 生成与图像重建上达 SOTA，消融证明 FeatureScript 表示、扩展操作集、表示对齐文本描述各组件均显著提升性能。

### CAD 编辑 { #c4 }

<span class="pn-year">2026</span> · **[CAD-Refiner: A Unified Framework for CAD Generation and Iterative Editing](cad_refiner_a_unified_framework_for_cad_generation_and_iterative_editing.md)** : 吉林大学团队提出 CAD-Refiner——首个把 CAD "初始生成"与"多轮迭代编辑"统一到单一框架的 LLM 方法：用 CAD Insighter 把自由形式的多模态输入翻译成显式的拓扑结构图（面/环/草图/拉伸等元素及其关系）作为互补约束，再用专用解码器 + 序列注入策略(SIS)在同一模型内支持生成与多种编辑应用，并用 CAD Checker 在优化阶段做基于几何的奖励纠错；配套发布多模态 DeepCAD 扩展 MMCAD，在文本/图像/多模态三档生成任务上全面超过 DeepCAD、MambaCAD、FreeCAD、GenCAD，且保持 47M 参数、~1.1s 推理的轻量优势。

### 逆向工程 { #c5 }

<span class="pn-year">2026</span> · **[BRepGaussian: CAD Reconstruction from Multi-View Images with Gaussian Splatting](brepgaussian_cad_reconstruction_from_multi_view_images_with_gaussian.md)** : BRepGaussian 首次实现了从多视图图像直接重建完整 B-rep CAD 模型，通过两阶段的 2D 高斯泼溅学习边缘和面片特征，再经参数化拟合生成水密的边界表示，无需点云监督。

<span class="pn-year">2025</span> · **[CADCrafter: Generating Computer-Aided Design Models from Unconstrained Images](cadcrafter_generating_computer_aided_design_models_from_unconstrained.md)** : 南洋理工大学、A*STAR 等提出 CADCrafter——从用户随手拍的真实世界无约束图像逆向工程生成可编辑的参数化 CAD 命令序列：仅在**合成无纹理 CAD 数据上训练、却在真实图像上测试**；用几何编码器提取纹理无关的几何特征来弥合图像与 CAD 的巨大表示差距并带来真实场景泛化；针对 CAD 参数序列解码为实体的不可微性（缺乏显式几何监督），用 **DPO（直接偏好优化）+ 自动代码检查器反馈**施加几何有效性约束。在自建真实数据集 RealCAD 上 ACC_cmd 83.18%、IR 6.7%，远超基于合成数据训练的方法（DeepCAD 56.59%、IR 52.7%），还能泛化到未见通用物体。

<span class="pn-year">2025</span> · **[CADDreamer: CAD Object Generation from Single-view Images](caddreamer_cad_object_generation_from_single_view_images.md)** : 德州大学达拉斯分校、香港大学等提出 CADDreamer——针对扩散 3D 生成产生过密无序 mesh、与人类设计的紧凑结构化锐利边缘 CAD 模型差距巨大的问题，从单张图像生成 CAD 对象的边界表示（B-rep）：用图元感知多视角扩散模型（把图元语义编码到颜色域，借助预训练扩散先验）从单图推断多视图法线图与语义图，重建带图元标签的 mesh，再用几何优化 + 拓扑保持提取方法抑制噪声/失真，得到完整无缝水密 B-rep。CD 1.27、NC 92.6、SEG(V) 95.7、SEG(P) 97.9，全面碾压 CRM/LRM/InstantMesh 等 3D 生成方法。

### 物理可行性 { #c6 }

<span class="pn-year">2026</span> · **[AeroAgent: A Vision-Physics-Decision Framework for Aerodynamic Vehicle Design](aeroagent_a_vision_physics_decision_framework_for_aerodynamic_vehicle.md)** : AeroAgent 针对"生成模型能快速画出惊艳车辆外形，但把它变成气动高效、合规的设计仍需数周高保真 CFD + 人工迭代"的痛点，提出**视觉-物理-决策三模块框架**：单一可编辑 3D 表面表示贯穿全流程；视觉模块从文本/真实图/图文/三视图生成标准化候选并支持图像级编辑；物理模块 **AeroFormer**（约 5 万 CFD 仿真训练的几何引导 Transformer，三任务头预测 Cd、压力场、速度场）做高速代理；决策模块把法规尺寸与美学约束编码为可行性检验，用原型先验与灵敏度引导自由形变编辑，跑**预算感知的 propose-evaluate-refine 循环**，只对最终 top-K 做高保真 CFD 确认。5 轮迭代平均降阻 2–12%，高保真 CFD 调用降 50–80%。

<span class="pn-year">2026</span> · **[Circular-DPO: Aligning Multi-Stage 3D Generative Models via Preference Feedback Loop](circular_dpo_aligning_multi_stage_3d_generative_models_via_preference.md)** : Circular-DPO 解决多阶段 3D 生成对齐的核心难题：像 TRELLIS 这样的两阶段流程（先生成稀疏结构、再填细节，各对应独立 flow 模型）**阶段间有不可微操作**，导致施加在最终资产的偏好信号无法回传到早期结构阶段，而简单分阶段独立 DPO 又会造成纹理-几何不一致。作者构建**偏好反馈闭环**：先对最终 3D 做 DPO → 采样解码优化模型的输出构造**新偏好对** → 用新对训练前一阶段 → 跨过不可微鸿沟；再加**质量感知加权**优先可靠偏好对。TRELLIS 上 ImageReward -0.4596→-0.3146、R3D -0.7137→-0.5607、CLIP 0.3183→0.3290，全面领先单阶段 DPO。

<span class="pn-year">2026</span> · **[LAM: Language Articulated Object Modelers](lam_language_articulated_object_modelers.md)** : 南加州大学团队提出 LAM——一个用 LLM 与 VLM 多模块协作、从纯文本生成关节物体（articulated objects，如钟、键盘、摩天轮、折叠桌、剪刀、机械臂）的系统：它不依赖任何视觉先验或预建 3D 资产，而是把生成统一为"代码生成"任务，几何与关节从头协同设计；Link Designer 先推理部件的层次结构，Geometry/Articulation Coders 负责写码、编译、调试，Checkers 用多视图图像做多轮自纠错。五类物体成功率 77.1%、通用类 68.2%（Articulate Anything 仅 40.3/48.9），MMD 0.0149、GPT-5 评分 77.0%，全面 SOTA。

<span class="pn-year">2026</span> · **[PARSE: Part-Aware Relational Spatial Modeling](parse_part_aware_relational_spatial_modeling.md)** : PARSE 针对"语言介词与物体级场景图太粗，无法指明**哪个部件**支撑/容纳/接触**哪个部件**"导致的布局歧义与物理不一致，提出**部件级**关系建模框架：用 **Part-centric Assembly Graph（PAG）** 编码特定部件间的几何关系，用 **Part-Aware Spatial Configuration Solver** 把关系转成几何约束，组装出无碰撞、物理有效的场景；并构建 **PARSE-10K**（1 万真实图像引导场景、全部件分割、密集接触图）。用它微调 Qwen3-VL 后，Visual Relation 97.4 / Part-level Contact 86.2（GPT-5 82.1/75.2）；作为结构先验注入生成模型，Contact Fidelity 45.0%（InstructScene 28.8%）。

<span class="pn-year">2026</span> · **[Particulate: Feed-Forward 3D Object Articulation](particulate_feed_forward_3d_object_articulation.md)** : Particulate 是**首个前馈式 3D 关节化模型**：核心 Part Articulation Transformer 从静态 3D mesh 一次前向推断全部关节的 3D 部件分割、运动学结构与运动约束，**秒级完成**（对比需要逐物体优化的 10 分钟级方法）；能处理 AI 生成资产，配合 image-to-3D 实现"单张（真实或合成）图像 → 关节化 3D 对象"；同时提出更有挑战的新 benchmark 与更贴合人类偏好的评测协议。Lightwheel gIoU 0.183（mIoU 0.430）、PartNet-Mobility gIoU 0.879（mIoU 0.883），全面超越 SINGAPO、Articulate AnyMesh 等。

<span class="pn-year">2019</span> · **[PartNet: A Large-scale Benchmark for Fine-grained and Hierarchical Part-level 3D Object Understanding](partnet_a_large_scale_benchmark_for_fine_grained_and_hierarchical_part.md)** : Stanford、UCSD、SFU、Intel AI Lab 提出 PartNet——一致的大规模 3D 物体部件标注数据集：**24 类别、26,671 个 3D 模型、573,585 个部件实例**，提供细粒度、实例级、层级化的部件信息；基于此建立三个基准任务（细粒度语义分割、层级语义分割、实例分割），benchmark 了多个 SOTA 算法。PartNet 催化了形状分析、动态 3D 场景建模与仿真、affordance 分析、形状编辑与生成等任务，其家具类别（椅 17.6 万部件、桌 8.2 万部件）标注尤为丰富。

### 3D 资产生成 { #c7 }

<span class="pn-year">2026</span> · **[Native and Compact Structured Latents for 3D Generation (TRELLIS 2)](native_and_compact_structured_latents_for_3d_generation_trellis_2.md)** : 清华大学与微软亚洲研究院等提出 TRELLIS 2——提出新的"场无关"（field-free）稀疏体素结构 **O-Voxel**：同时编码几何与外观（含 PBR 物理渲染参数），鲁棒建模任意拓扑（开放、非流形、完全封闭表面），克服现有等值面方法（SDF/Flexicubes）的固有局限；基于 O-Voxel 设计 Sparse Compression VAE（高空间压缩率、紧凑潜在）并训练 **4B 参数** flow-matching 生成模型。1536³ 资产重建、约 1 分钟生成（35s 形状+25s 纹理），紧凑度与保真度远超 TRELLIS/Dora/SparseFlex（Ours 512 仅 2.2K token 达 FI 0.888），几何与材质质量全面超越现有模型。

<span class="pn-year">2026</span> · **[SketchFaceGS: Real-Time Sketch-Driven Face Editing and Generation with Gaussian Splatting](sketchfacegs_real_time_sketch_driven_face_editing_and_generation_with.md)** : SketchFaceGS 用一个前馈、coarse-to-fine 架构，把单张手绘草图（加可选参考图）一次性映射成可实时渲染的逼真 3D 高斯人脸，并用 UV Mask Fusion + 逐层特征融合实现自由视角、免优化的局部实时编辑，在生成保真度（FID 92.65）和编辑延迟（~0.3s / 243 FPS）上都超过 SketchFaceNeRF。

<span class="pn-year">2026</span> · **[Text-Image Conditioned 3D Generation (TIGON)](text_image_conditioned_3d_generation_tigon.md)** : 上海交通大学、华为与华中科大提出 TIGON——形式化"文本-图像条件 3D 生成"新任务：诊断研究显示即使简单地对文本/图像条件预测做 late fusion，也超过任何单模态模型，揭示强跨模态互补性（图像锚定局部外观、文本补充未观测区域语义）；提出极简双分支 baseline TIGON（独立图文 backbone + 轻量跨模态融合）。文本+图像条件在 View-1 上 CLIP 90.64/FD 82.40，远超图像条件 TRELLIS（88.16/143.58）与文本条件（86.30/148.21），验证视觉-语言互补引导是 3D 生成的重要方向。

<span class="pn-year">2025</span> · **[Kiss3DGen: Repurposing Image Diffusion Models for 3D Asset Generation](kiss3dgen_repurposing_image_diffusion_models_for_3d_asset_generation.md)** : 香港科技大学（广州）等提出 Kiss3DGen（Keep It Simple and Straightforward in 3D Generation）——把复杂的 3D 生成问题**转化为简单的 2D 图像生成**：微调一个训练良好的 2D 扩散模型来生成"3D Bundle Image"（多视图图像 + 对应法线图的平铺表示），法线图用于重建 3D mesh、多视图图提供纹理映射，得到完整 3D 模型；无需大规模 3D 训练数据（突破了 3D 数据稀缺瓶颈）。147K 数据下 CLIP 0.844/Quality 3.248 超 MVDream，CD 0.149/FS 0.769 超 Craftsman/Hunyuan3D-1.0，且兼容多种扩散技术，支持文生 3D、图生 3D、3D 编辑、mesh/纹理增强等统一任务。

<span class="pn-year">2025</span> · **[Structured 3D Latents for Scalable and Versatile 3D Generation (TRELLIS)](structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)** : 清华大学、中科大与微软亚洲研究院提出 TRELLIS——核心是统一的结构化潜在（SLAT）表示：把稀疏填充的 3D 网格与视觉基础模型提取的稠密多视图视觉特征结合，同时捕捉结构（几何）与纹理（外观），且可灵活解码为 Radiance Fields、3D Gaussians、mesh 等多种格式；用为 SLAT 定制的 rectified flow transformer（最高 **2B 参数**、500K 多样物体数据）做文/图条件生成，约 10 秒产出高质量结果，全面超越包括同规模在内的现有方法，并首次支持输出格式选择与局部 3D 编辑。

<span class="pn-year">2024</span> · **[RichDreamer: A Generalizable Normal-Depth Diffusion Model for Detail Richness in Text-to-3D](richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail.md)** : 香港中文大学（深圳）与阿里巴巴提出 RichDreamer——针对"用 2D RGB 扩散优化表面法线存在分布不匹配、导致优化不稳定与细节不足"的问题，提出**可泛化的 Normal-Depth 扩散模型**（在 LAION 上结合图像到深度/法线先验模型训练），先基于它生成几何、再建模材质；并引入反照率(albedo)扩散模型对材质分量施加数据驱动约束、缓解生成材质中的混合光照效应。集成到现有 text-to-3D 管线后，几何/外观 CLIP Score 达 26.06/31.71，超 DreamFusion/Magic3D/ProlificDreamer/MVDream/Fantasia3D，细节丰富度达 SOTA。

<span class="pn-year">2023</span> · **[Objaverse: A Universe of Annotated 3D Objects](objaverse_a_universe_of_annotated_3d_objects.md)** : Allen Institute for AI 与华盛顿大学发布 Objaverse 1.0——一个包含 **80 万+ 3D 模型**（由 15 万+ 艺术家创作）的大规模数据集，模型带自然语言描述、标签与动画，在规模、类别数、类内视觉多样性上全面超越既有 3D 库；作者用四个应用（训练生成式 3D 模型、提升 LVIS 长尾类别分割、训练具身 AI 开放词汇导航模型、构建视觉模型鲁棒性新 benchmark）展示其巨大潜力，成为 3D 生成（含扩散模型）的关键数据基础设施。
