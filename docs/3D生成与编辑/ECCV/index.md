---
title: >-
  3D生成与编辑 · ECCV 论文汇总 · 2 篇论文解读
description: >-
  2 篇 ECCV（ECCV）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ECCV"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "brepllm_enabling_large_language_models_to_understand_boundary/"
    t: "BrepLLM: Enabling Large Language Models to Understand Boundary Representations"
  - u: "pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware/"
    t: "Pointer-CAD v2: Plan-Then-Construct CAD Generation with Dimension-Aware Parametric Precision"
item_total: 2
---

# 👁️ ECCV

**3D生成与编辑** · **2** 篇论文解读 · ECCV

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (24)](../CVPR/index.md) · [🤖 AAAI (4)](../AAAI/index.md) · [🔬 ICLR (8)](../ICLR/index.md) · [🧪 ICML (5)](../ICML/index.md) · [🧠 NeurIPS (11)](../NeurIPS/index.md) · [📹 ICCV (6)](../ICCV/index.md) · [📂 others (29)](../others/index.md)

## 2026 { #y2026 }

### B-rep 直接生成 { #y2026-1 }

**[BrepLLM: Enabling Large Language Models to Understand Boundary Representations](brepllm_enabling_large_language_models_to_understand_boundary.md)** : BrepLLM 是首个让大语言模型直接解析和推理原生 B-rep（边界表示）CAD 模型的框架：通过自适应 UV 采样将 B-rep 转为面-边拓扑图，用层级化 BrepEncoder 提取面/边/拓扑三支解耦特征，再经 CLIP 对比预训练和两阶段渐进式 LLM 微调，最终在 3D 物体描述和分类任务上全面超越基于点云和图像的基线模型。

### 命令序列生成 { #y2026-2 }

**[Pointer-CAD v2: Plan-Then-Construct CAD Generation with Dimension-Aware Parametric Precision](pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware.md)** : 港大与 TranscEngram 等团队提出 Pointer-CAD v2——把 CAD 生成的评价标准从"看起来像"推进到"尺寸精确、尺度正确"：相比 v1 用 Pointer 缓解但仍受量化影响，v2 **直接预测连续值、彻底取消参数量化**；核心是 Plan-Then-Construct 范式——先生成带明确度量尺度参数的结构化设计计划（参数组织成字典），构造阶段再通过 Pointer 机制直接引用字典里的参数，从而消除离散化误差、保证尺寸一致性；同时构建带 plan 级标注的新数据集并提出顶点/边/面三级几何精度指标。0.5B/1.5B 模型在几何精度上全面超越 CADmium、Pointer-CAD v1 乃至 GPT-5.2、Gemini 3 Pro、Claude Opus 4.5、Qwen3-235B。
