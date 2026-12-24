---
title: >-
  3D生成与编辑 · NeurIPS 论文汇总 · 13 篇论文解读
description: >-
  13 篇 NeurIPS（NeurIPS）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "NeurIPS"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "articraft_an_agentic_system_for_scalable_articulated_3d_asset_generation/"
    t: "Articraft: An Agentic System for Scalable Articulated 3D Asset Generation"
  - u: "instruct_particulate_scaling_feed_forward_3d_object_articulation_with/"
    t: "Instruct-Particulate: Scaling Feed-Forward 3D Object Articulation with Kinematic Control"
  - u: "intent2cad_how_semantic_parametric_supervision_shapes_text_to_cad/"
    t: "Intent2CAD: How Semantic–Parametric Supervision Shapes Text-to-CAD Generation"
  - u: "so_3_equivariant_learning_on_cad_boundary_representations/"
    t: "SO(3)-Equivariant Learning on CAD Boundary Representations"
  - u: "cad_coder_text_to_cad_generation_with_chain_of_thought_and_geometric/"
    t: "CAD-Coder: Text-to-CAD Generation with Chain-of-Thought and Geometric Reward"
  - u: "geocad_local_geometry_controllable_cad_generation_with_large_language/"
    t: "GeoCAD: Local Geometry-Controllable CAD Generation with Large Language Models"
  - u: "partcad_learning_cad_modeling_sequences_via_projection_and_part/"
    t: "PartCAD: Learning CAD Modeling Sequences via Projection and Part Awareness (from Point Clouds)"
  - u: "physx_3d_physical_grounded_3d_asset_generation/"
    t: "PhysX-3D: Physical-Grounded 3D Asset Generation"
  - u: "atlas3d_physically_constrained_self_supporting_text_to_3d_for/"
    t: "Atlas3D: Physically Constrained Self-Supporting Text-to-3D for Simulation and Fabrication"
  - u: "physically_compatible_3d_object_modeling_from_a_single_image/"
    t: "Physically Compatible 3D Object Modeling from a Single Image"
  - u: "text2cad_generating_sequential_cad_models_from_beginner_to_expert/"
    t: "Text2CAD: Generating Sequential CAD Models from Beginner-to-Expert Level Text Prompts"
  - u: "direct_preference_optimization_your_language_model_is_secretly_a/"
    t: "Direct Preference Optimization: Your Language Model is Secretly a Reward Model"
  - u: "attention_is_all_you_need/"
    t: "Attention Is All You Need"
item_total: 13
---

# 🧠 NeurIPS

**3D生成与编辑** · **13** 篇论文解读 · NeurIPS

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (26)](../CVPR/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧪 ICML (7)](../ICML/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（13 篇）

### B-rep 直接生成 { #c1 }

<span class="pn-year">2026</span> · **[SO(3)-Equivariant Learning on CAD Boundary Representations](so_3_equivariant_learning_on_cad_boundary_representations.md)** : 根特大学提出 SO3brep——针对"CAD 模型不以规范朝向存储（SOLIDWORKS / Fusion 360 都允许用户自选 Y 或 Z 轴，装配体内的零件还带着装配的坐标系），而现有 B-rep 网络要么在世界系下读坐标与法向（**零件一旋转输入就变、预测就崩**）、要么把每个面编码在自己的局部参考系里（FoV-Net，获得不变性但**面间消息被降为标量、丢掉相邻面的相对朝向**）"这一根本矛盾，提出**首个在 B-rep 面邻接图上做等变（而非不变）消息传递的图神经网络**：节点特征先在各自局部参考系计算、再由 **Wigner D 矩阵**映射到共享坐标系，**Clebsch-Gordan 张量积**把节点特征与面间方向耦合，使相对朝向在消息传递全程保留、输出保持 SE(3) 不变。在 3 个面分割 + 2 个分类共 5 个 CAD 基准（测试件随机旋转）上准确率最高且**参数量最少（0.36–0.41M，UV-Net 是 1.29–1.37M）**，且**标注稀缺时优势最大**——MFCAD++ 上仅用 10 个训练零件就比 FoV-Net 高约 20 个准确率百分点。

### 命令序列生成 { #c2 }

<span class="pn-year">2026</span> · **[Intent2CAD: How Semantic–Parametric Supervision Shapes Text-to-CAD Generation](intent2cad_how_semantic_parametric_supervision_shapes_text_to_cad.md)** : 提出 Intent2CAD——针对"实际 CAD 工作流要求的远不止可执行几何：生成的程序还应暴露**可复用的结构**以支持后续修改"，指出整个领域长期忽略的一个变量：**监督目标代码的表示粒度**。本文不改模型架构、不改训练目标、不改解码，只把监督代码分三级：**primitive-only**（保留线/圆弧/圆等低层构造轨迹）→ **semantic**（把可可靠恢复的 primitive group 重写为 `rect`、多边形、`slot`、`fillet`、`array` 等高层 CadQuery 操作）→ **semantic–parametric**（进一步把共享参数与轻量参数关系显式化为变量或派生表达式）；配套构建 **IntentCAD-100K（10 万配对，由 DeepCAD 低层构造轨迹转成可执行 CadQuery）与 IntentCAD-Edit-1K**。结论分工清晰：**语义提升**主要改善生成可靠性与特征恢复（IR 2.39%→0.22%、API Recovery 99.96%），**参数提升**主要改善需要保持共享/派生关系的零样本编辑（整体编辑成功率 88.90%→92.50%，派生关系编辑 77.09%→88.73%）。

<span class="pn-year">2024</span> · **[Text2CAD: Generating Sequential CAD Models from Beginner-to-Expert Level Text Prompts](text2cad_generating_sequential_cad_models_from_beginner_to_expert.md)** : 提出 Text2CAD——首个让各技能水平用户都能用的文本→参数化 CAD 框架：用 Mistral 和 LLaVA-NeXT 为 DeepCAD 数据集的约 170K 模型生成约 660K 条多层级文本标注（从抽象的"长条矩形"到精确的圆/拉伸参数指令），再用端到端 Transformer 自回归网络从文本生成 CAD 命令序列。

### LLM 生成代码 { #c3 }

<span class="pn-year">2025</span> · **[CAD-Coder: Text-to-CAD Generation with Chain-of-Thought and Geometric Reward](cad_coder_text_to_cad_generation_with_chain_of_thought_and_geometric.md)** : 北航团队把 text-to-CAD 重构为生成 CadQuery 脚本（Python 参数化 CAD 语言，可直接几何验证、词汇丰富、易与 LLM 结合），用两阶段管线——监督微调（SFT）+ GRPO 强化学习（CAD 专用奖励 = Chamfer 几何奖励 + 格式奖励）——并引入思维链规划，配套 110K 文本-CadQuery-3D 三元组 + 1.5K CoT 样本数据，推进 text-to-CAD SOTA。

### CAD 编辑 { #c4 }

<span class="pn-year">2025</span> · **[GeoCAD: Local Geometry-Controllable CAD Generation with Large Language Models](geocad_local_geometry_controllable_cad_generation_with_large_language.md)** : 浙江大学提出 GeoCAD——让用户按明确的几何指令（如"等腰直角三角形""切掉一角的矩形"）修改 CAD 模型的局部部件：用互补标注策略（顶点法标注简单部件 + VLLM 法标注复杂部件）为约 221K 个局部部件生成几何指令，训练时随机 mask 局部部件并用其几何指令+剩余部分让 LLM 预测，实现只改目标局部、其余保持不变的可控生成。

### 逆向工程 { #c5 }

<span class="pn-year">2025</span> · **[PartCAD: Learning CAD Modeling Sequences via Projection and Part Awareness (from Point Clouds)](partcad_learning_cad_modeling_sequences_via_projection_and_part.md)** : 北京理工与南洋理工提出 PartCAD——从点云直接重建 CAD 建模序列：用自回归方式把点云分解为"部件感知"的潜表示作为可解释锚点，用投影引导模块（triplane 投影）提供设计意图的显式线索，再用非自回归解码器一次前向生成 sketch-extrusion 参数（高效且结构连贯），在精度与鲁棒性上大幅超越已有方法。

### 物理可行性 { #c6 }

<span class="pn-year">2026</span> · **[Articraft: An Agentic System for Scalable Articulated 3D Asset Generation](articraft_an_agentic_system_for_scalable_articulated_3d_asset_generation.md)** : 剑桥与牛津提出 Articraft——把铰接 3D 资产生成规约为"写程序构建它"：设计领域专用 SDK（定义部件、组合几何、指定关节、写测试验证）+ agent harness（受限工作区、验证资产、返回结构化反馈），让现成 LLM 无需重训、凭代码能力与日常物体结构先验自动生成高质量铰接资产，超越专用生成器与通用编码 agent，并构建 245 类、1 万+ 资产的 Articraft-10K 数据集。

<span class="pn-year">2026</span> · **[Instruct-Particulate: Scaling Feed-Forward 3D Object Articulation with Kinematic Control](instruct_particulate_scaling_feed_forward_3d_object_articulation_with.md)** : Instruct-Particulate 把"从 3D mesh 恢复关节结构"这一数据稀缺任务，转化为**以运动学规格说明为条件**的前馈预测问题：输入 mesh + 规格（部件描述、连接关系、关节类型、可选点提示），输出部件分割与关节运动参数；测试时规格可由 VLM 自动生成，从而对任意 mesh 可用。为规模化训练，作者构建了 **15 万+ 异构数据集**（VLM 伪标注 27k 合成物体 + 120k 通用部件分解资产 + agent 生成 10k 关节资产），显著提升了跨类别与对 AI 生成 mesh 的泛化。

<span class="pn-year">2025</span> · **[PhysX-3D: Physical-Grounded 3D Asset Generation](physx_3d_physical_grounded_3d_asset_generation.md)** : NTU 与上海 AI Lab 提出 PhysX——首个端到端的**物理接地 3D 资产生成范式**：①构建 PhysXNet（首个系统标注 **绝对尺度、材料、可达性(affordance)、运动学、功能描述** 五维度的 3D 数据集，26K 条，XL 版 6M），并用基于 VLM 的 human-in-the-loop 流水线实现可扩展标注；②提出 PhysXGen 双分支前馈框架，显式建模 3D 结构与物理属性的潜在相关性，在保持几何质量的同时预测合理的物理属性——把 3D 生成从"好看"推向"能在物理世界用"。

<span class="pn-year">2024</span> · **[Atlas3D: Physically Constrained Self-Supporting Text-to-3D for Simulation and Fabrication](atlas3d_physically_constrained_self_supporting_text_to_3d_for.md)** : UCLA Chenfanfu Jiang 组提出 Atlas3D——把**可微分仿真损失 + 物理启发正则**注入现有 SDS 类 text-to-3D 框架（作为 refinement 或后处理模块），让生成模型满足重力、接触、摩擦下的稳定性，产出可自立（self-supporting）的 3D 资产，无需支撑即可 3D 打印、可直接在 ABD 等仿真器中稳定站立。TRD 0.060（Magic3D 0.389），用户研究稳定数 3–4/8（baseline 0–1/8），且不牺牲文本对齐（CLIP 25.36 vs 25.78）。

<span class="pn-year">2024</span> · **[Physically Compatible 3D Object Modeling from a Single Image](physically_compatible_3d_object_modeling_from_a_single_image.md)** : MIT CSAIL（含 Kaiming He、Wojciech Matusik）提出一个把**物理兼容性**嵌入单图 3D 重建的优化框架：核心洞察是"图像中的几何是物体在真实外力下的**静力平衡快照**"，由**力学属性、外力、rest-shape 几何**三个正交属性共同决定；框架显式解耦三者并以静力平衡为**硬约束**联合优化，使重建物体既能保持图像外观、又能在重力与用户指定材料下稳定运行。

### 通用基础方法 { #c8 }

<span class="pn-year">2023</span> · **[Direct Preference Optimization: Your Language Model is Secretly a Reward Model](direct_preference_optimization_your_language_model_is_secretly_a.md)** : DPO 证明 RLHF 的目标可以用一个简单的**二元交叉熵分类损失**精确优化：通过对奖励模型重新参数化，使对应的最优策略具有**闭式解**，从而省去"拟合奖励模型 → 用 RL 采样微调"的复杂流程，稳定、轻量、无需采样、无需大量超参调优。情感控制胜率 0.36（PPO 0.26），摘要与单轮对话质量持平或超越 PPO-RLHF，且实现大幅简化。

<span class="pn-year">2017</span> · **[Attention Is All You Need](attention_is_all_you_need.md)** : 彻底抛弃循环与卷积，仅用自注意力机制构建 Transformer 编解码架构，在翻译质量更高的同时大幅降低训练成本（8 张 P100 训练 12 小时即超越此前所有集成模型），成为此后所有大语言模型与序列生成模型的架构基石。
