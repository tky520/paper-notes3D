---
title: >-
  3D生成与编辑 · ICCV 论文汇总 · 7 篇论文解读
description: >-
  7 篇 ICCV（ICCV）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ICCV"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "cad_assistant_tool_augmented_vllms_as_generic_cad_task_solvers/"
    t: "CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers"
  - u: "cad_recode_reverse_engineering_cad_code_from_point_clouds/"
    t: "CAD-Recode: Reverse Engineering CAD Code from Point Clouds"
  - u: "cmt_a_cascade_mar_with_topology_predictor_for_multimodal_conditional/"
    t: "CMT: A Cascade MAR with Topology Predictor for Multimodal Conditional CAD Generation"
  - u: "dso_aligning_3d_generators_with_simulation_feedback_for_physical/"
    t: "DSO: Aligning 3D Generators with Simulation Feedback for Physical Soundness"
  - u: "adding_conditional_control_to_text_to_image_diffusion_models_controlnet/"
    t: "Adding Conditional Control to Text-to-Image Diffusion Models (ControlNet)"
  - u: "x_mesh_towards_fast_and_accurate_text_driven_3d_stylization_via/"
    t: "X-Mesh: Towards Fast and Accurate Text-driven 3D Stylization via Dynamic Textual Guidance"
  - u: "deepcad_a_deep_generative_network_for_computer_aided_design_models/"
    t: "DeepCAD: A Deep Generative Network for Computer-Aided Design Models"
item_total: 7
---

# 📹 ICCV

**3D生成与编辑** · **7** 篇论文解读 · ICCV

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (26)](../CVPR/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧪 ICML (7)](../ICML/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（7 篇）

### B-rep 直接生成 { #c1 }

<span class="pn-year">2025</span> · **[CMT: A Cascade MAR with Topology Predictor for Multimodal Conditional CAD Generation](cmt_a_cascade_mar_with_topology_predictor_for_multimodal_conditional.md)** : MIT 与上海交大提出 CMT——针对现有 CAD 生成"表示过度简化、架构无法支撑多模态设计需求"的问题，提出**首个基于 B-Rep 表示的多模态 CAD 生成框架**：用**级联 MAR**（Masked Autoregressive Network）先在连续 token 空间生成边、再以已生成的边为条件生成曲面，显式捕获 B-Rep 的"边勾勒曲面"拓扑先验（消融显示相对单网络同步生成带来 Coverage +9.91%、Valid +22.96%）；再用一个 cross-attention **拓扑预测器**直接从紧凑 token 预测边—曲面邻接矩阵来组装完整 B-rep（256 个模型仅 0.038 秒，比 Point2CAD 后处理快 4200 倍以上）；配套发布 **mmABC 数据集（1,353,251 个带点云、文本、14 视图标注的 B-rep 模型）**。ABC 无条件生成上 Coverage 57.92→68.60（+10.68）、Valid 48.2→58.5（+10.3），图像条件生成 Chamfer 改善 4.01，文本条件在 GPT-4o 与人工评估中分别以 75%/80% 胜率领先。

### 命令序列生成 { #c2 }

<span class="pn-year">2021</span> · **[DeepCAD: A Deep Generative Network for Computer-Aided Design Models](deepcad_a_deep_generative_network_for_computer_aided_design_models.md)** : 首个面向 CAD 设计本身的深度生成模型：把 CAD 建造操作序列类比为自然语言，用 Transformer 自编码器把 CAD 模型编码到潜空间再解码为命令序列，并配套构建 178,238 个带建造序列的数据集，生成的模型干净、特征锐利、可直接编辑——奠定了"自回归可编辑 CAD 生成"这一方向。

### LLM 生成代码 { #c3 }

<span class="pn-year">2025</span> · **[CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers](cad_assistant_tool_augmented_vllms_as_generic_cad_task_solvers.md)** : 卢森堡大学提出 CAD-Assistant——以视觉语言大模型（VLLM）为规划器、CAD 专用工具为增强的通用 CAD 智能体，处理文本/草图/手绘命令/3D 扫描等多模态查询，生成 FreeCAD Python 代码在解释器迭代执行，并根据几何状态反馈调整后续动作，在多个基准超越 VLLM 基线和专用方法。

### 逆向工程 { #c5 }

<span class="pn-year">2025</span> · **[CAD-Recode: Reverse Engineering CAD Code from Point Clouds](cad_recode_reverse_engineering_cad_code_from_point_clouds.md)** : 卢森堡大学提出 CAD-Recode——把点云逆向工程为可执行 Python（CadQuery）代码：将 sketch-extrude 序列表示为 Python 代码，利用预训练 LLM 对 Python 的掌握，用轻量点云投影器 + 相对小的 LLM 作解码器，在 100 万程序化生成数据上训练，在 DeepCAD/Fusion360/真实 CC3D 上大幅超越已有方法，且输出代码可被现成 LLM 解读实现 CAD 编辑与问答。

### 物理可行性 { #c6 }

<span class="pn-year">2025</span> · **[DSO: Aligning 3D Generators with Simulation Feedback for Physical Soundness](dso_aligning_3d_generators_with_simulation_feedback_for_physical.md)** : 牛津 VGG 提出 DSO（Direct Simulation Optimization）——**用非可微分仿真器的反馈来对齐 3D 生成器**：先让仿真器给物体打稳定性分数构建带标签数据集，再用 DPO 或作者新提出的 DRO（direct reward optimization，无需成对偏好）微调生成器，使其**直接输出稳定物体**，测试时无需任何仿真优化、秒级生成。以 TRELLIS 为骨干，完整集稳定率 85.1%→99.0%（DRO）、倾倒角 14.14°→1.88°，且几何质量不降反升（CD 0.0485→0.0440，F-Score 73.12→76.17）；还能在没有 ground-truth 3D 的情况下靠自生成反馈自举（self-improve）。

<span class="pn-year">2023</span> · **[X-Mesh: Towards Fast and Accurate Text-driven 3D Stylization via Dynamic Textual Guidance](x_mesh_towards_fast_and_accurate_text_driven_3d_stylization_via.md)** : 厦门大学与 CATL 提出 X-Mesh——针对 Text2Mesh/TANGO 等文本驱动 3D 风格化方法用**文本无关 MLP** 预测顶点属性、缺文本引导导致风格化不理想与收敛慢的问题，提出文本引导动态注意力模块（TDAM）：在顶点特征提取时动态融入目标文本的**空间与通道注意力**，属性预测更准确、收敛更快；并针对领域缺标准 benchmark 的问题，提出 MIT-30 基准 + 两个自动指标。MES 29.26（超 Text2Mesh 28.85）、ITS₀.₂₂ 88.53（远优于 Text2Mesh 173.27、TANGO 795.47）。

### 通用基础方法 { #c8 }

<span class="pn-year">2023</span> · **[Adding Conditional Control to Text-to-Image Diffusion Models (ControlNet)](adding_conditional_control_to_text_to_image_diffusion_models_controlnet.md)** : Stanford 提出 ControlNet——给大型预训练文生图扩散模型添加**空间条件控制**的神经网络架构：锁定生产级大扩散模型、复用其数十亿图像预训练的深而鲁棒编码层作强骨干，用"零卷积"（zero-initialized convolution layers）连接，参数从零渐进增长、确保无有害噪声影响微调；支持边缘、深度、分割、人体姿态等多种条件（单个/多个、有/无 prompt）。草图条件 Result Quality 4.22/Condition Fidelity 4.28 远超 Sketch-Guided（3.21/2.31），语义分割 FID 15.27 优于 PITI 19.74/LDM 25.35；小（<50K）大（>1M）数据集均鲁棒训练。
