---
title: >-
  [论文解读] CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning-Enhanced Multimodal LLMs
description: >-
  [AAAI 2025][多模态LLM+CAD][空间推理] 上海交大提出 CAD-GPT——用空间推理增强的多模态大模型，从单图或文本生成 CAD 建造序列；核心是 3D 建模空间机制，把 3D 空间位置和草图平面旋转角映射到 1D 语言特征空间、把 2D 草图坐标离散到平面空间，精确推断空间起点/朝向/坐标，超越现有 SOTA。
tags:
  - "AAAI 2025"
  - "3D生成与编辑"
  - "多模态大模型"
  - "空间推理"
  - "CAD命令序列"
  - "图像到CAD"
  - "3D空间展开"
  - "上海交大"
---
# CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning-Enhanced Multimodal LLMs

**会议**: AAAI 2025
**arXiv**: [2412.19663](https://arxiv.org/abs/2412.19663)
**代码**: [OpenIWIN/CAD-GPT](https://github.com/OpenIWIN/CAD-GPT)
**领域**: 多模态 LLM / CAD 生成
**关键词**: 多模态大模型, 空间推理, CAD建造序列, 3D空间展开, 草图平面, MLLM

## 一句话总结
上海交大提出 CAD-GPT——空间推理增强的多模态大模型，接受单张图像或文本描述生成 CAD 建造序列；核心创新是"3D 建模空间机制"，把 3D 空间位置和草图平面旋转角用空间展开机制映射到 1D 语言特征空间、并把 2D 草图坐标离散到平面空间，从而精确确定空间起点、草图朝向和 2D 坐标，整体超越现有 SOTA。

## 研究背景与动机
**领域现状与现有痛点**：
CAD 命令序列是一种 CAD 模型表示（画 2D 草图 + 拉伸成 3D 实体），构建它需要领域专业知识和空间推理能力，且耗时。已有生成方法（VAE/VQ-VAE）把 CAD 映射到潜向量/codebook，问题在于：(1) 生成质量依赖引导向量质量，误差累积；(2) 需要高维数据输入，难以直接获得。也有从点云/草图直接推断的方法，但草图需专业绘制、点云需专门设备，采集成本高。多模态大模型（MLLM）有潜力消除这些障碍，但**现有 MLLM 难以推断精确的 3D 空间位置和朝向**，导致建造起点的空间位置和拉伸方向不准确。

**核心问题与本文思路**：
如何让多模态大模型具备精确的空间推理能力，从而正确推断 CAD 建造所需的 3D 起点位置、草图平面朝向和 2D 草图坐标？


## 方法详解

### 整体框架
输入（单图 或 文本描述）→ 空间推理增强的 MLLM → 3D 建模空间机制处理空间信息 → CAD 建造序列。

### 关键设计
1. **3D Modeling Spatial Mechanism（核心贡献）**：
   - **空间展开（spatial unfolding）**：把 3D 空间位置和 3D 草图平面旋转角映射到 1D 语言特征空间，使 MLLM 能用其擅长的语言建模方式处理空间信息。
   - **2D 坐标离散化**：把 2D 草图坐标离散到合适的平面空间，实现精确确定空间起点、草图朝向和 2D 草图坐标平移。
2. **多模态输入**：支持单张图像或文本描述，降低数据门槛（相比点云/专业草图）。
3. **空间推理增强的 MLLM**：在通用 MLLM 基础上注入 CAD 专用的空间推理能力。

### 训练策略
在空间展开表示的命令序列上微调/训练 MLLM，使其学会从图像/文本推断精确空间参数。

## 实验关键数据

| 项目 | 说明 |
|---|---|
| 输入 | 单张图像 或 文本描述 |
| 输出 | CAD 建造序列 |
| 对比 | 定量 + 定性均超越 SOTA |
| 关键能力 | 精确 3D 起点、草图朝向、2D 坐标 |

### 消融实验要点
- 3D 建模空间机制是核心——去掉后空间推断精度显著下降（原文的 key contribution）。
- 空间展开把 3D→1D 语言空间，让 MLLM 擅长处理，是关键 trick。

## 亮点与洞察
- **"把 3D 空间问题转成 1D 语言问题"**：这是让 MLLM 做空间推理的巧妙降维——用空间展开把位置/角度编码进语言特征空间，充分发挥 LLM 的序列建模能力。
- **精准定位 MLLM 的 CAD 短板**：不是生成能力不足，而是空间位置/朝向推断不准——问题定位准确，方案有的放矢。
- **降低数据门槛**：单图/文本输入比点云/专业草图更实用，推动 CAD 生成民主化。
- **空间展开是通用 trick**：这种 3D→1D 编码思路对其他需要空间推理的 MLLM 任务也有启发。

## 局限与展望
- 空间展开的离散化精度受分辨率限制。
- 复杂装配、自由曲面的空间推理仍困难。
- 依赖 MLLM 的视觉理解能力，图像质量影响大。

## 相关工作与启发
- **vs Text2CAD**：CAD-GPT 强调空间推理机制（解决 MLLM 空间短板），Text2CAD 强调多层级文本数据。
- **vs GenCAD**：都做图像/文本→CAD，GenCAD 用对比+扩散，CAD-GPT 用空间展开+MLLM。
- **vs 点云/草图方法**：CAD-GPT 用单图/文本，数据采集成本更低。

## 与我的研究方向的关联

CAD-GPT 的核心创新「3D 建模空间机制」正对 CAD 生成的痛点：把 3D 空间位置、草图平面旋转角映射到 1D 语言特征空间，让 LLM 能精确确定空间起点与草图朝向。对「文本/图像→可编辑 CAD」，空间定位不准是长期难题；它这套把 3D 空间信息注入语言模型的方法，对我提升生成 CAD 的几何精度很有借鉴。

## 评分
- 新颖性: ⭐⭐⭐⭐ 3D建模空间机制的空间展开思路新颖
- 实验充分度: ⭐⭐⭐⭐ 定量+定性+SOTA对比
- 写作质量: ⭐⭐⭐⭐ AAAI 标准，问题清晰
- 价值: ⭐⭐⭐⭐ 空间推理+MLLM 对我的家具装配生成有启发

## 相关论文
- [\[NeurIPS 2024\] Text2CAD: Generating Sequential CAD Models from Text Prompts](../NeurIPS/text2cad_generating_sequential_cad_models_from_beginner_to_expert.md)
- [\[arXiv 2024\] GenCAD: Image-Conditioned CAD Generation](../others/gencad_image_conditioned_computer_aided_design_generation_with.md)
