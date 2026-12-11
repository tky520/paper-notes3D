---
title: >-
  物理引导的3D生成与编辑 · ICLR 论文汇总 · 5 篇论文解读
description: >-
  5 篇 ICLR（ICLR）论文解读，聚焦物理引导的 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ICLR"
  - "物理引导的3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific/"
    t: "CAD-Tokenize: Towards Text-Based CAD Prototyping via Modality-Specific Tokenization"
  - u: "seek_cad_a_self_refined_generative_modeling_for_3d_parametric_cad/"
    t: "Seek-CAD: A Self-Refined Generative Modeling for 3D Parametric CAD Using Local Inference via DeepSeek"
  - u: "articulate_anything_automatic_modeling_of_articulated_objects_via_a/"
    t: "Articulate-Anything: Automatic Modeling of Articulated Objects via a Vision-Language Foundation Model"
  - u: "flexcad_unified_and_versatile_controllable_cad_generation_with_fine/"
    t: "FlexCAD: Unified and Versatile Controllable CAD Generation with Fine-Tuned Large Language Models"
  - u: "lora_low_rank_adaptation_of_large_language_models/"
    t: "LoRA: Low-Rank Adaptation of Large Language Models"
item_total: 5
---

# 🔬 ICLR

**物理引导的3D生成与编辑** · **5** 篇论文解读 · ICLR

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (4)](../SIGGRAPH/index.md) · [📷 CVPR (21)](../CVPR/index.md) · [🤖 AAAI (3)](../AAAI/index.md) · [🧪 ICML (5)](../ICML/index.md) · [🧠 NEURIPS (9)](../NEURIPS/index.md) · [📹 ICCV (6)](../ICCV/index.md) · [👁️ ECCV (1)](../ECCV/index.md) · [📂 others (37)](../others/index.md)

## 2026

**[CAD-Tokenize: Towards Text-Based CAD Prototyping via Modality-Specific Tokenization](cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)** : 多伦多大学与微软亚洲研究院等提出 CAD-Tokenizer——从"分词"这一被忽视的底层环节切入：标准 LLM 分词器把 CAD 构造序列按自然语言词片切分，割裂了图元（curve/loop/sketch/extrude）级语义、阻碍注意力模块建模几何结构；本文用带图元级池化的序列 VQ-VAE + 约束解码产出紧凑、感知图元的模态专属 token，并首次把 Text-to-CAD 生成与 CAD 编辑统一为"文本驱动 CAD 原型设计"任务。F1-Skt 达 88.6、F1-Ext 94.8、CD 13.5、IR 8.38，压缩率 85%，全面超越 GPT-4o、Vanilla-LLaMA 与任务专用基线。

**[Seek-CAD: A Self-Refined Generative Modeling for 3D Parametric CAD Using Local Inference via DeepSeek](seek_cad_a_self_refined_generative_modeling_for_3d_parametric_cad.md)** : 复旦大学团队提出 Seek-CAD——首个用本地部署的 DeepSeek-R1-32B-Q4 做 CAD 参数化模型生成的 training-free 框架：不像微调方法，也不像依赖 GPT-4o 的训练自由方法（缺少 CoT 机制），它把 R1 的推理链引入 CAD 生成，并设计**视觉 + CoT 双重反馈的自精化闭环**——把初始 CAD 渲染成逐步透视图序列，VLM 结合 R1 生成的 CoT 评估模型，再把反馈回灌 R1 进行下一轮修正；同时提出基于 SSR（Sketch, Sketch-based feature, Refinements）三元设计范式的新数据集。CD 0.1811、IoGT 0.8095、G-Score 4.06，全面超越 3D-PreMise 与 CADCodeVerify。

## 2025

**[Articulate-Anything: Automatic Modeling of Articulated Objects via a Vision-Language Foundation Model](articulate_anything_automatic_modeling_of_articulated_objects_via_a.md)** : 宾夕法尼亚大学提出 Articulate-Anything——从文本、图像、视频等多模态输入自动为多样复杂物体建模铰接结构生成可交互数字孪生：VLM 生成可编译进仿真器的代码，配合网格检索机制和 actor-critic 系统迭代"提出-评估-修正"自纠错，在 PartNet-Mobility 上把成功率从 8.7–12.2% 提升到 75%，并用于训练可迁移到真实机器人的细粒度操作策略。

**[FlexCAD: Unified and Versatile Controllable CAD Generation with Fine-Tuned Large Language Models](flexcad_unified_and_versatile_controllable_cad_generation_with_fine.md)** : 浙江大学与微软研究院提出 FlexCAD——用微调 LLM 实现跨所有 CAD 构建层级（sketch-extrusion、extrusion、sketch、face、loop、curve）的统一可控生成：把 CAD 表示为结构化文本（每层抽象为 token 序列），提出层级感知 mask 策略（训练时 mask 某层级字段让 LLM 预测），一个模型即可按用户意图在任意粒度编辑 CAD，生成质量与可控性均优。

## 2022

**[LoRA: Low-Rank Adaptation of Large Language Models](lora_low_rank_adaptation_of_large_language_models.md)** : LoRA 基于"模型适配的权重变化具有低内在秩"的假设，**冻结预训练权重**，只在 Transformer 每层注入可训练的**低秩分解矩阵**（$W + BA$，其中 $B \in \mathbb{R}^{d\times r}$、$A \in \mathbb{R}^{r\times k}$，$r \ll d$）。以 GPT-3 175B 为例，可训练参数减少 **10,000 倍**、GPU 显存需求降 **3 倍**，模型质量持平或超越全量微调，训练吞吐更高，且**无额外推理延迟**（BA 可合并回 W）。
