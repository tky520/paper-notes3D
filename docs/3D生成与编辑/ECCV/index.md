---
title: >-
  3D生成与编辑 · ECCV 论文汇总 · 3 篇论文解读
description: >-
  3 篇 ECCV（ECCV）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "ECCV"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "brepllm_enabling_large_language_models_to_understand_boundary/"
    t: "BrepLLM: Enabling Large Language Models to Understand Boundary Representations"
  - u: "dreamcad_scaling_multi_modal_cad_generation_using_differentiable/"
    t: "DreamCAD: Scaling Multi-modal CAD Generation using Differentiable Parametric Surfaces"
  - u: "pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware/"
    t: "Pointer-CAD v2: Plan-Then-Construct CAD Generation with Dimension-Aware Parametric Precision"
item_total: 3
---

# 👁️ ECCV

**3D生成与编辑** · **3** 篇论文解读 · ECCV

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (26)](../CVPR/index.md) · [🤖 AAAI (8)](../AAAI/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧪 ICML (7)](../ICML/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（3 篇）

### B-rep 直接生成 { #c1 }

<span class="pn-year">2026</span> · **[BrepLLM: Enabling Large Language Models to Understand Boundary Representations](brepllm_enabling_large_language_models_to_understand_boundary.md)** : BrepLLM 是首个让大语言模型直接解析和推理原生 B-rep（边界表示）CAD 模型的框架：通过自适应 UV 采样将 B-rep 转为面-边拓扑图，用层级化 BrepEncoder 提取面/边/拓扑三支解耦特征，再经 CLIP 对比预训练和两阶段渐进式 LLM 微调，最终在 3D 物体描述和分类任务上全面超越基于点云和图像的基线模型。

<span class="pn-year">2026</span> · **[DreamCAD: Scaling Multi-modal CAD Generation using Differentiable Parametric Surfaces](dreamcad_scaling_multi_modal_cad_generation_using_differentiable.md)** : DFKI 与华为伦敦提出 DreamCAD——针对"设计历史类方法受限于 DeepCAD-160k 这类小规模带标注数据集、B-rep 拓扑离散不可微导致无法梯度学习、百万级无标注 3D 网格完全无法利用"的三重瓶颈，提出**两阶段解耦范式**：第一阶段把形状表示为 **C0 连续的有理 Bézier 曲面片**，用**可微 tessellation** 转成网格，从而**只需点级监督**（Chamfer loss）就能在大规模 3D 网格上训练——C0 连续用**结构方式**保证（从稀疏体素网格 flood-fill 去掉内部四边形，相邻曲面片共享边界点），而不是用几何优化硬凑；再以 SLAT 结构化潜在空间 + 粗到细流匹配支持文本/图像/点云三模态生成；第二阶段才从这一几何先验恢复 CAD 拓扑。配套发布 **CADCap-1M（1100 万条 GPT-5 生成描述）**。ABC 上点云条件 F1 **92.12**、CD **0.93**（比 Cadrille 的 2.98 低 68%），文本条件 GPT-4o 偏好 **85.62%**、用户偏好 **85.40%**，几何到拓扑恢复有效率 **99.2%**。

### 命令序列生成 { #c2 }

<span class="pn-year">2026</span> · **[Pointer-CAD v2: Plan-Then-Construct CAD Generation with Dimension-Aware Parametric Precision](pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware.md)** : 港大与 TranscEngram 等团队提出 Pointer-CAD v2——把 CAD 生成的评价标准从"看起来像"推进到"尺寸精确、尺度正确"：相比 v1 用 Pointer 缓解但仍受量化影响，v2 **直接预测连续值、彻底取消参数量化**；核心是 Plan-Then-Construct 范式——先生成带明确度量尺度参数的结构化设计计划（参数组织成字典），构造阶段再通过 Pointer 机制直接引用字典里的参数，从而消除离散化误差、保证尺寸一致性；同时构建带 plan 级标注的新数据集并提出顶点/边/面三级几何精度指标。0.5B/1.5B 模型在几何精度上全面超越 CADmium、Pointer-CAD v1 乃至 GPT-5.2、Gemini 3 Pro、Claude Opus 4.5、Qwen3-235B。
