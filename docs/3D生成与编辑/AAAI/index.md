---
title: >-
  3D生成与编辑 · AAAI 论文汇总 · 4 篇论文解读
description: >-
  4 篇 AAAI（AAAI）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "AAAI"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "tracecad_trace_guided_repair_for_agentic_cad_generation/"
    t: "TraceCAD: Trace-Guided Repair for Agentic CAD Generation"
  - u: "nurbgen_high_fidelity_text_to_cad_generation_through_llm_driven_nurbs/"
    t: "NURBGen: High-Fidelity Text-to-CAD Generation through LLM-Driven NURBS Modeling"
  - u: "recad_reinforcement_learning_enhanced_parametric_cad_model_generation/"
    t: "ReCAD: Reinforcement Learning Enhanced Parametric CAD Model Generation with Vision-Language Models"
  - u: "cad_gpt_synthesising_cad_construction_sequence_with_spatial_reasoning/"
    t: "CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning-Enhanced Multimodal LLMs"
item_total: 4
---

# 🤖 AAAI

**3D生成与编辑** · **4** 篇论文解读 · AAAI

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (24)](../CVPR/index.md) · [🔬 ICLR (8)](../ICLR/index.md) · [🧪 ICML (5)](../ICML/index.md) · [🧠 NeurIPS (11)](../NeurIPS/index.md) · [📹 ICCV (6)](../ICCV/index.md) · [👁️ ECCV (2)](../ECCV/index.md) · [📂 others (29)](../others/index.md)

## 2027 { #y2027 }

### LLM 生成代码 { #y2027-3 }

**[TraceCAD: Trace-Guided Repair for Agentic CAD Generation](tracecad_trace_guided_repair_for_agentic_cad_generation.md)** : TraceCAD 用持久执行轨迹定位可执行 CAD 程序的缺陷，在依赖区域内试补丁并验证几何保留，在 DeepCAD 派生的 1K 文本测试集上把 IoU 从最强对比基线的 0.3610 提高到 0.3837。

## 2026 { #y2026 }

### LLM 生成代码 { #y2026-3 }

**[NURBGen: High-Fidelity Text-to-CAD Generation through LLM-Driven NURBS Modeling](nurbgen_high_fidelity_text_to_cad_generation_through_llm_driven_nurbs.md)** : DFKI 提出 NURBGen——首个用非均匀有理 B 样条（NURBS）从文本直接生成高保真 3D CAD 的框架：微调 LLM 把自由文本翻译为含 NURBS 曲面参数（控制点、节点向量、次数、有理权重）的 JSON，用 Python 直接转 B-Rep；提出混合表示（未修剪 NURBS + 解析基元）稳健处理修剪曲面/退化区域并降低 token 复杂度；构建 partABC 子集并自动标注，几何保真与尺寸精度超以往方法。

**[ReCAD: Reinforcement Learning Enhanced Parametric CAD Model Generation with Vision-Language Models](recad_reinforcement_learning_enhanced_parametric_cad_model_generation.md)** : 复旦大学提出 ReCAD——用强化学习引导预训练大模型（PLM）从多模态输入生成精确参数化 CAD：仅靠简单功能接口（如点坐标）就能涌现复杂 CAD 操作（阵列复制、镜像）；先用参数化代码微调 VLM 获得基础生成能力，再提出"以参数化代码作引导"的 RL 策略增强推理，并用层次化基元学习在统一奖励（几何精度+语义保真）下渐进习得结构化组合技能，在 text/image-to-CAD 达 SOTA，图像到 CAD 的平均 Chamfer 距离从 73.47 降到 29.61（分布内）、272.06 降到 80.23（分布外）。

## 2025 { #y2025 }

### 命令序列生成 { #y2025-2 }

**[CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning-Enhanced Multimodal LLMs](cad_gpt_synthesising_cad_construction_sequence_with_spatial_reasoning.md)** : 上海交大提出 CAD-GPT——空间推理增强的多模态大模型，接受单张图像或文本描述生成 CAD 建造序列；核心创新是"3D 建模空间机制"，把 3D 空间位置和草图平面旋转角用空间展开机制映射到 1D 语言特征空间、并把 2D 草图坐标离散到平面空间，从而精确确定空间起点、草图朝向和 2D 坐标，整体超越现有 SOTA。
