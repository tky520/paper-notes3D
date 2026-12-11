---
title: >-
  物理引导的3D生成与编辑 · ECCV 论文汇总 · 1 篇论文解读
description: >-
  1 篇 ECCV（ECCV）论文解读，聚焦物理引导的 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ECCV"
  - "物理引导的3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware/"
    t: "Pointer-CAD v2: Plan-Then-Construct CAD Generation with Dimension-Aware Parametric Precision"
item_total: 1
---

# 👁️ ECCV

**物理引导的3D生成与编辑** · **1** 篇论文解读 · ECCV

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (4)](../SIGGRAPH/index.md) · [📷 CVPR (21)](../CVPR/index.md) · [🤖 AAAI (3)](../AAAI/index.md) · [🔬 ICLR (5)](../ICLR/index.md) · [🧪 ICML (5)](../ICML/index.md) · [🧠 NEURIPS (9)](../NEURIPS/index.md) · [📹 ICCV (6)](../ICCV/index.md) · [📂 others (37)](../others/index.md)

## 2026

**[Pointer-CAD v2: Plan-Then-Construct CAD Generation with Dimension-Aware Parametric Precision](pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware.md)** : 港大与 TranscEngram 等团队提出 Pointer-CAD v2——把 CAD 生成的评价标准从"看起来像"推进到"尺寸精确、尺度正确"：相比 v1 用 Pointer 缓解但仍受量化影响，v2 **直接预测连续值、彻底取消参数量化**；核心是 Plan-Then-Construct 范式——先生成带明确度量尺度参数的结构化设计计划（参数组织成字典），构造阶段再通过 Pointer 机制直接引用字典里的参数，从而消除离散化误差、保证尺寸一致性；同时构建带 plan 级标注的新数据集并提出顶点/边/面三级几何精度指标。0.5B/1.5B 模型在几何精度上全面超越 CADmium、Pointer-CAD v1 乃至 GPT-5.2、Gemini 3 Pro、Claude Opus 4.5、Qwen3-235B。
