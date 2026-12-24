---
title: >-
  3D生成与编辑 · ICLR 论文汇总 · 10 篇论文解读
description: >-
  10 篇 ICLR（ICLR）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ICLR"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "cadbench_a_multimodal_benchmark_for_ai_assisted_cad_program_generation/"
    t: "CADBENCH: A Multimodal Benchmark for AI-Assisted CAD Program Generation"
  - u: "procedura_agentic_3d_modeling_with_procedural_control/"
    t: "PROCEDURA: AGENTIC 3D MODELING WITH PROCEDURAL CONTROL"
  - u: "cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific/"
    t: "CAD-Tokenize: Towards Text-Based CAD Prototyping via Modality-Specific Tokenization"
  - u: "learning_hierarchical_and_geometry_aware_graph_representations_for/"
    t: "Learning Hierarchical and Geometry-Aware Graph Representations for Text-to-CAD"
  - u: "multimat_multimodal_program_synthesis_for_procedural_materials_using/"
    t: "MultiMat: Multimodal Program Synthesis for Procedural Materials using Large Multimodal Models"
  - u: "plan_then_act_bi_level_cad_command_sequence_generation/"
    t: "Plan then Act: Bi-level CAD Command Sequence Generation"
  - u: "seek_cad_a_self_refined_generative_modeling_for_3d_parametric_cad/"
    t: "Seek-CAD: A Self-Refined Generative Modeling for 3D Parametric CAD Using Local Inference via DeepSeek"
  - u: "articulate_anything_automatic_modeling_of_articulated_objects_via_a/"
    t: "Articulate-Anything: Automatic Modeling of Articulated Objects via a Vision-Language Foundation Model"
  - u: "flexcad_unified_and_versatile_controllable_cad_generation_with_fine/"
    t: "FlexCAD: Unified and Versatile Controllable CAD Generation with Fine-Tuned Large Language Models"
  - u: "lora_low_rank_adaptation_of_large_language_models/"
    t: "LoRA: Low-Rank Adaptation of Large Language Models"
item_total: 10
---

# 🔬 ICLR

**3D生成与编辑** · **10** 篇论文解读 · ICLR

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (26)](../CVPR/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🧪 ICML (7)](../ICML/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（10 篇）

### 命令序列生成 { #c2 }

<span class="pn-year">2026</span> · **[CAD-Tokenize: Towards Text-Based CAD Prototyping via Modality-Specific Tokenization](cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)** : 多伦多大学与微软亚洲研究院等提出 CAD-Tokenizer——从"分词"这一被忽视的底层环节切入：标准 LLM 分词器把 CAD 构造序列按自然语言词片切分，割裂了图元（curve/loop/sketch/extrude）级语义、阻碍注意力模块建模几何结构；本文用带图元级池化的序列 VQ-VAE + 约束解码产出紧凑、感知图元的模态专属 token，并首次把 Text-to-CAD 生成与 CAD 编辑统一为"文本驱动 CAD 原型设计"任务。F1-Skt 达 88.6、F1-Ext 94.8、CD 13.5、IR 8.38，压缩率 85%，全面超越 GPT-4o、Vanilla-LLaMA 与任务专用基线。

<span class="pn-year">2026</span> · **[Plan then Act: Bi-level CAD Command Sequence Generation](plan_then_act_bi_level_cad_command_sequence_generation.md)** : 针对 LLM 直接生成 CAD 命令序列质量差的问题，本文提出 PTA：先用微调的 Planner（Qwen3-8B）把用户文本解析成「链式高层操作计划」，再由带需求感知机制（RAM）的 Actioner 把它实现为可执行的低层 CAD 命令序列。PTA 把非法率降到 0.85%，并在 Text2CAD 数据集的多项几何指标上取得领先。

### LLM 生成代码 { #c3 }

<span class="pn-year">2027</span> · **[PROCEDURA: AGENTIC 3D MODELING WITH PROCEDURAL CONTROL](procedura_agentic_3d_modeling_with_procedural_control.md)** : Procedura 把「3D 形状即代码」做成一个智能体框架：LLM 不再一次性写出整个模型，而是把物体规划成**一张装配图**——命名零件 + **带类型的配合关系**——再逐个零件写 CSG 程序，每个零件的位置由配合框架**解算**出来而不是模型猜的，并且必须通过**编译 / 配合 / 连通性**三道确定性门禁才能提交；随后由一个与写代码模型**解耦**的视觉 critic 每次只修一个已诊断的缺陷，同一张装配图还能继续承载逐零件 PBR 材质与经 Isaac Sim 验证的关节树。在自建的 36 个硬表面物体基准 MechBench-36 盲评中，综合分 0.694 超过所有原生 3D 生成器与既有 3D 代码智能体，锐边长度 176.2 是所有方法中最多的，且是唯一输出**可编辑、带部件结构的程序**的方法。

<span class="pn-year">2026</span> · **[Learning Hierarchical and Geometry-Aware Graph Representations for Text-to-CAD](learning_hierarchical_and_geometry_aware_graph_representations_for.md)** : Graph-CAD 把"文本→CAD 代码"这个长程任务拆成三段，先让 LLM 生成一张**显式表达装配层级与几何约束的分解图**作为中间表示，再依次规划动作、生成 bpy 代码，并配一套结构感知的渐进式课程学习不断逼近模型能力边界，在 CADBench 上的几何约束满足率（GCS）从端到端的 ~0.40 拉到 0.90。

<span class="pn-year">2026</span> · **[MultiMat: Multimodal Program Synthesis for Procedural Materials using Large Multimodal Models](multimat_multimodal_program_synthesis_for_procedural_materials_using.md)** : 提出 MultiMat，首个将大型多模态模型（LMM）用于程序化材质节点图合成的框架，通过在自回归生成过程中融合中间节点的视觉渲染反馈（混合调节/图调节两种模式），并配合增量式约束树搜索推理实现即时校验与回溯纠错，在 6878 个产级 Substance Designer 材质上训练后，无条件生成与条件生成均大幅超越纯文本基线。

<span class="pn-year">2026</span> · **[Seek-CAD: A Self-Refined Generative Modeling for 3D Parametric CAD Using Local Inference via DeepSeek](seek_cad_a_self_refined_generative_modeling_for_3d_parametric_cad.md)** : 复旦大学团队提出 Seek-CAD——首个用本地部署的 DeepSeek-R1-32B-Q4 做 CAD 参数化模型生成的 training-free 框架：不像微调方法，也不像依赖 GPT-4o 的训练自由方法（缺少 CoT 机制），它把 R1 的推理链引入 CAD 生成，并设计**视觉 + CoT 双重反馈的自精化闭环**——把初始 CAD 渲染成逐步透视图序列，VLM 结合 R1 生成的 CoT 评估模型，再把反馈回灌 R1 进行下一轮修正；同时提出基于 SSR（Sketch, Sketch-based feature, Refinements）三元设计范式的新数据集。CD 0.1811、IoGT 0.8095、G-Score 4.06，全面超越 3D-PreMise 与 CADCodeVerify。

### CAD 编辑 { #c4 }

<span class="pn-year">2025</span> · **[FlexCAD: Unified and Versatile Controllable CAD Generation with Fine-Tuned Large Language Models](flexcad_unified_and_versatile_controllable_cad_generation_with_fine.md)** : 浙江大学与微软研究院提出 FlexCAD——用微调 LLM 实现跨所有 CAD 构建层级（sketch-extrusion、extrusion、sketch、face、loop、curve）的统一可控生成：把 CAD 表示为结构化文本（每层抽象为 token 序列），提出层级感知 mask 策略（训练时 mask 某层级字段让 LLM 预测），一个模型即可按用户意图在任意粒度编辑 CAD，生成质量与可控性均优。

### 逆向工程 { #c5 }

<span class="pn-year">2027</span> · **[CADBENCH: A Multimodal Benchmark for AI-Assisted CAD Program Generation](cadbench_a_multimodal_benchmark_for_ai_assisted_cad_program_generation.md)** : MIT 团队提出 CADBENCH——一个面向 **CAD 程序生成**的统一多模态基准：18000 个样本、6 个基准族、5 种输入模态、6 个指标，并按 **B-rep 面数分层**、按 **DINOv3 嵌入聚类做多样性采样**，让评测从「一个数据集的一个测试集」变成**可诊断**的实验台；用它评测 11 个模型、生成 140 万+ CAD 程序后暴露三条规律——**几何越复杂重建越差**、**CAD 专用模型在模态偏移下急剧退化（而通用 VLM 稳健但整体不准）**、**模型排名随指标翻转**（Claude IoU 最高、Gemini CD 最低、CAD-Coder SIoU 最高）；理想输入下 mesh-to-CAD 专用模型大幅领先（CADFit IoU 0.859 / VSR 0.981），而**代码生成型 VLM 仍远不可靠**（Claude Opus 4.7 IoU 仅 0.412，GPT-5.4 掉到 0.158）。

### 物理可行性 { #c6 }

<span class="pn-year">2025</span> · **[Articulate-Anything: Automatic Modeling of Articulated Objects via a Vision-Language Foundation Model](articulate_anything_automatic_modeling_of_articulated_objects_via_a.md)** : 宾夕法尼亚大学提出 Articulate-Anything——从文本、图像、视频等多模态输入自动为多样复杂物体建模铰接结构生成可交互数字孪生：VLM 生成可编译进仿真器的代码，配合网格检索机制和 actor-critic 系统迭代"提出-评估-修正"自纠错，在 PartNet-Mobility 上把成功率从 8.7–12.2% 提升到 75%，并用于训练可迁移到真实机器人的细粒度操作策略。

### 通用基础方法 { #c8 }

<span class="pn-year">2022</span> · **[LoRA: Low-Rank Adaptation of Large Language Models](lora_low_rank_adaptation_of_large_language_models.md)** : LoRA 基于"模型适配的权重变化具有低内在秩"的假设，**冻结预训练权重**，只在 Transformer 每层注入可训练的**低秩分解矩阵**（$W + BA$，其中 $B \in \mathbb{R}^{d\times r}$、$A \in \mathbb{R}^{r\times k}$，$r \ll d$）。以 GPT-3 175B 为例，可训练参数减少 **10,000 倍**、GPU 显存需求降 **3 倍**，模型质量持平或超越全量微调，训练吞吐更高，且**无额外推理延迟**（BA 可合并回 W）。
