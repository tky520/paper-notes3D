---
title: >-
  物理引导的3D生成与编辑 · SIGGRAPH 论文汇总 · 4 篇论文解读
description: >-
  4 篇 SIGGRAPH（SIGGRAPH / SIGGRAPH Asia）论文解读，聚焦物理引导的 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "SIGGRAPH"
  - "物理引导的3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "b_repler_language_guided_editing_of_cad_models/"
    t: "B-repLer: Language-guided Editing of CAD Models"
  - u: "multi_agent_cad_code_generation_cad_factory/"
    t: "Multi-Agent CAD Code Generation (CAD-Factory)"
  - u: "autobrep_autoregressive_b_rep_generation_with_unified_topology_and/"
    t: "AutoBrep: Autoregressive B-Rep Generation with Unified Topology and Geometry"
  - u: "brepdiff_single_stage_b_rep_diffusion_model/"
    t: "BrepDiff: Single-Stage B-rep Diffusion Model"
item_total: 4
---

# 🎨 SIGGRAPH

**物理引导的3D生成与编辑** · **4** 篇论文解读 · SIGGRAPH / SIGGRAPH Asia

📌 **同领域跨会议浏览：** [📷 CVPR (21)](../CVPR/index.md) · [🤖 AAAI (3)](../AAAI/index.md) · [🔬 ICLR (5)](../ICLR/index.md) · [🧪 ICML (5)](../ICML/index.md) · [🧠 NEURIPS (9)](../NEURIPS/index.md) · [📹 ICCV (6)](../ICCV/index.md) · [👁️ ECCV (1)](../ECCV/index.md) · [📂 others (37)](../others/index.md)

## 2026

**[B-repLer: Language-guided Editing of CAD Models](b_repler_language_guided_editing_of_cad_models.md)** : UCL 与 Adobe Research 等提出 B-repLer——首个**无需构造历史、直接在 B-Rep（边界表示）潜在空间**做生成式 CAD 编辑的框架：把高级自然语言指令（如"加个轴承座""修改顶面用于安装"）映射到 B-Rep 几何的细粒度修改，能处理从简单棱柱到 B-Spline 自由曲面的广泛几何，支持多重编辑且保持未改动区域的身份；为支撑研究，提出首个大规模配对数据集 **BrepEDIT-240K**，用现有 CAD 工具 + mLLM 自动生成/校验/规模化，完全不依赖外部标注。人类偏好 61.6%（CAD-Editor 仅 38.4%），可编辑性 D-CLIP 0.34 领先。

**[Multi-Agent CAD Code Generation (CAD-Factory)](multi_agent_cad_code_generation_cad_factory.md)** : 北京理工大学与南洋理工大学提出 CAD-Factory——把现有 LLM-based CAD 方法"把建模当扁平文本生成"的做法，重构为**结构化程序合成**：核心贡献是一个新的问题建模 + 可学习的层次化 CAD 程序表示（把结构拓扑与参数实例化解耦），并采用 manager-programmer-reviewer 多智能体架构（规划 agent 推断程序层次、编码 agent 初始化符号与数值参数、评估模块强制结构有效性与几何可行性）；支持直接程序合成、语言引导编辑、无条件/多样设计探索。ACC_ast 82.81、F1 76.06、MCD 2.90、JSD 1.18，全面超越通用 LLM（GPT-4/Claude-4）与任务专用方法（Text2CAD/CADFusion）。

## 2025

**[AutoBrep: Autoregressive B-Rep Generation with Unified Topology and Geometry](autobrep_autoregressive_b_rep_generation_with_unified_topology_and.md)** : Autodesk 提出 AutoBrep——用**单一自回归 Transformer** 按 B-Rep 面邻接图的广度优先逆序（breadth-first reversal）逐步生成几何与拓扑：核心是统一 token 化方案，把几何图元（曲面/曲线）编码为潜在几何 token、结构关系编码为特殊拓扑引用 token，几何与拓扑统一为离散 token 序列用 next-token prediction 生成；COV 71.49%、JSD 0.97、Valid 70.8%、推理仅 0.46s，全面超越 BRepGen/HoLa/DTGBrepGen，且统一 token 化原生支持 B-Rep 自动补全（保证输出精确保留条件面几何）。

**[BrepDiff: Single-Stage B-rep Diffusion Model](brepdiff_single_stage_b_rep_diffusion_model.md)** : 首尔大学与 MIT 提出 BrepDiff——针对多阶段级联 B-rep 生成方法因阶段间非确定性依赖而无法融入用户编辑的问题，提出**单阶段扩散模型**：用 masked UV grid 表示（面上结构化点采样）作为 diffusion transformer 输入，引入异步位移噪声调度（asynchronous shifted noise schedule）改善训练信号；显式表示让用户能直观理解并自由设计曲面几何而不受拓扑有效性约束，连通性从面布局推导、后处理成有效实体；质量对标级联 SOTA，同时解锁形状补全、合并、插值等强大编辑能力，推理比 BRepGen 快一个量级（PNDM 8.28s vs 29.32s）。
