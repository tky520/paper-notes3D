---
title: >-
  3D生成与编辑 · ICML 论文汇总 · 7 篇论文解读
description: >-
  7 篇 ICML（ICML）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ICML"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "gift_bootstrapping_image_to_cad_program_synthesis_via_geometric_feedback/"
    t: "GIFT: Bootstrapping Image-to-CAD Program Synthesis via Geometric Feedback"
  - u: "physcene3d_physically_consistent_interactive_3d_tabletop_scene/"
    t: "PhyScene3D: Physically Consistent Interactive 3D Tabletop Scene Generation"
  - u: "physforge_generating_physics_grounded_3d_assets_for_interactive/"
    t: "PhysForge: Generating Physics-Grounded 3D Assets for Interactive Virtual World"
  - u: "towards_high_fidelity_cad_generation_via_llm_driven_program_generation/"
    t: "Towards High-Fidelity CAD Generation via LLM-Driven Program Generation and Text-Based B-Rep Primitive Grounding"
  - u: "cad_editor_a_locate_then_infill_framework_with_automated_training_data/"
    t: "CAD-Editor: A Locate-then-Infill Framework with Automated Training Data Synthesis for Text-Based CAD Editing"
  - u: "text_to_cad_generation_through_infusing_visual_feedback_in_large/"
    t: "Text-to-CAD Generation Through Infusing Visual Feedback in Large Language Models (CADFusion)"
  - u: "learning_transferable_visual_models_from_natural_language_supervision/"
    t: "Learning Transferable Visual Models From Natural Language Supervision (CLIP)"
item_total: 7
---

# 🧪 ICML

**3D生成与编辑** · **7** 篇论文解读 · ICML

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (26)](../CVPR/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（7 篇）

### 命令序列生成 { #c2 }

<span class="pn-year">2025</span> · **[Text-to-CAD Generation Through Infusing Visual Feedback in Large Language Models (CADFusion)](text_to_cad_generation_through_infusing_visual_feedback_in_large.md)** : 微软提出 CADFusion——针对 CAD 固有的多模态性（参数序列 + 渲染视觉）和 many-to-one 渲染特性（不同参数序列可渲染成相同视觉），以 LLM 为骨干交替训练：序列学习（SL）阶段用真值参数序列训练保证逻辑连贯，视觉反馈（VF）阶段奖励渲染后视觉受偏好的序列、惩罚差的，让 LLM 学会"视觉上好不好"，两种信号交替平衡学习，提升 Text-to-CAD 质量。

### LLM 生成代码 { #c3 }

<span class="pn-year">2026</span> · **[GIFT: Bootstrapping Image-to-CAD Program Synthesis via Geometric Feedback](gift_bootstrapping_image_to_cad_program_synthesis_via_geometric_feedback.md)** : MIT 与 McGill 等团队提出 GIFT（Geometric Inference Feedback Tuning）——从图像生成可执行 CAD 程序的瓶颈不在模型容量，而在"对齐视觉几何与程序语法的多样训练样本稀缺"；GIFT 用几何反馈把测试时计算转化为自举的高质量训练集：Soft-Rejection Sampling（GIFT-REJECT）保留不完全等于 GT 但高保真的多样程序，Failure-Driven Augmentation（GIFT-FAIL）把 near-miss 预测转成合成训练样本。把推理时搜索摊销进参数后，推理算力降 80%，mean IoU 较强监督基线提升 12%（0.698→0.782），且无需额外人工标注或专门架构。

<span class="pn-year">2026</span> · **[Towards High-Fidelity CAD Generation via LLM-Driven Program Generation and Text-Based B-Rep Primitive Grounding](towards_high_fidelity_cad_generation_via_llm_driven_program_generation.md)** : 复旦大学团队提出 FutureCAD——针对"参数化建模"与"B-Rep 合成"两大范式的割裂（高级操作如倒角圆角需要选择 B-Rep 图元，但图元不在参数化设计历史中；B-Rep 又缺参数结构与设计意图），用 LLM 生成可执行 CadQuery 脚本，并引入**文本化查询机制**：LLM 用自然语言（如"主体法兰与点之间的过渡区边"）指定几何选择，BReGround transformer 把文本 grounding 到目标图元；配真实 CAD 数据集，先 SFT 打底再 RL 提泛化。Median CD 14.68、IR 低至 1.01，图元选择 F1 从 21.51 提升到 50.23，全面超越 CADFusion、CAD-LLaMA、Cadrille。

### CAD 编辑 { #c4 }

<span class="pn-year">2025</span> · **[CAD-Editor: A Locate-then-Infill Framework with Automated Training Data Synthesis for Text-Based CAD Editing](cad_editor_a_locate_then_infill_framework_with_automated_training_data.md)** : 微软提出 CAD-Editor——首个文本驱动 CAD 编辑框架：用自动化数据合成 pipeline（设计变体模型生成原始/编辑 CAD 对 + 大型视觉语言模型把差异总结为编辑指令）解决"原始-指令-编辑"三元组数据稀缺问题，并用 locate-then-infill 两阶段框架（先定位待改区域、再填充编辑）以 LLM 为骨干，定量定性均达 SOTA。

### 物理可行性 { #c6 }

<span class="pn-year">2026</span> · **[PhyScene3D: Physically Consistent Interactive 3D Tabletop Scene Generation](physcene3d_physically_consistent_interactive_3d_tabletop_scene.md)** : PhyScene3D 把物理一致的桌面场景生成重构为**"人类式构建过程"（Human-Mimetic Constructive Process）**：用**认知拓扑推理链（CTRC）**做锚点条件的顺序放置（3D AABB 强结构归纳偏置），用**物理感知去噪对齐（PADA）**结合可微分 SDF 与测试时优化把生成场景投影到物理可行流形。质量通过率（τ=7）46.5%（GPT-4o 27.6%），场景级碰撞率 41.6%（参考数据 81.5%，**降 40%**），机器人任务成功率 IID 场景 50.4%（MesaTask 4.6%）。

<span class="pn-year">2026</span> · **[PhysForge: Generating Physics-Grounded 3D Assets for Interactive Virtual World](physforge_generating_physics_grounded_3d_assets_for_interactive.md)** : PhysForge（腾讯混元 + HKU 等）提出**解耦两阶段框架**生成物理接地 3D 资产：①VLM 作为"物理架构师"从单图规划**层级物理蓝图**（材料、功能、运动学约束）；②物理接地扩散模型通过 **KineVoxel Injection（KVI）** 把蓝图实现为高保真几何 + 精确关节参数。支撑它的是 **PhysDB**——15 万资产、四层物理标注的大规模数据集。结果：几何 CD 9.21（PhysXGen 9.81）、尺度误差 11.04cm（PhysXGen 25.83cm）、关节轴误差 0.101（Articulate anything 0.608），产出"可直接进仿真"的交互式资产。

### 通用基础方法 { #c8 }

<span class="pn-year">2021</span> · **[Learning Transferable Visual Models From Natural Language Supervision (CLIP)](learning_transferable_visual_models_from_natural_language_supervision.md)** : CLIP 用一个简单的**对比预训练任务**——在 4 亿（图像，文本）对上预测"哪段文字配哪张图"——从零学到 SOTA 图像表示；预训练后用**自然语言引用已学视觉概念（或描述新概念）**，实现零样本迁移到 30+ 视觉数据集。无需任何数据集专属训练，零样本 ImageNet 精度就匹配原 ResNet-50（后者用了 128 万训练样本）——证明网络规模的自然语言监督能带来视觉领域的"GPT-3 式"突破。
