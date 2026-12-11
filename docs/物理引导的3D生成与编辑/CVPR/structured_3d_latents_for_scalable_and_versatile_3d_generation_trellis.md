---
title: >-
  [论文解读] TRELLIS: 面向可扩展多用途 3D 生成的结构化 3D 潜在表示
description: >-
  [CVPR 2025][统一潜在表示][清华/MSRA] 提出统一结构化潜在(SLAT)表示——稀疏 3D 网格 + 视觉基础模型提取的稠密多视图特征，同时捕捉结构(几何)与纹理(外观)且可解码为 Radiance Field/3D Gaussian/mesh 多种格式；用 rectified flow transformer（最高 2B 参数、500K 数据）做文/图生 3D，约 10 秒生成，质量全面超 CLAY/3DTopia-XL/LN3Diff，还支持灵活局部编辑。是用户研究链路中 TRELLIS 图生 3D 的核心参考。
tags:
  - "CVPR 2025"
  - "物理引导的3D生成与编辑"
  - "TRELLIS"
  - "SLAT表示"
  - "统一潜在空间"
  - "Rectified Flow"
  - "多格式解码"
  - "微软亚洲研究院"
  - "图生3D"
---
# Structured 3D Latents for Scalable and Versatile 3D Generation (TRELLIS)

**会议**: CVPR 2025
**arXiv**: [2412.01506](https://arxiv.org/abs/2412.01506)
**代码**: [github.com/Microsoft/TRELLIS](https://github.com/Microsoft/TRELLIS)
**领域**: 3D 生成 / 统一潜在表示 / 多格式解码
**关键词**: TRELLIS, SLAT, 结构化潜在表示, rectified flow, DiT, 3D Gaussian, Radiance Field, mesh, 局部编辑

## 一句话总结
清华大学、中科大与微软亚洲研究院提出 TRELLIS——核心是统一的结构化潜在（SLAT）表示：把稀疏填充的 3D 网格与视觉基础模型提取的稠密多视图视觉特征结合，同时捕捉结构（几何）与纹理（外观），且可灵活解码为 Radiance Fields、3D Gaussians、mesh 等多种格式；用为 SLAT 定制的 rectified flow transformer（最高 **2B 参数**、500K 多样物体数据）做文/图条件生成，约 10 秒产出高质量结果，全面超越包括同规模在内的现有方法，并首次支持输出格式选择与局部 3D 编辑。

## 背景与动机
3D AIGC 进步显著，但质量仍不及 2D 生成。3D 数据表示多样（mesh、点云、Radiance Field、3D Gaussian），各格式适配特定应用却难迁移：mesh/隐式场擅长几何但外观建模弱；Radiance Field/3D Gaussian 渲染强但难提取几何；结构差异也让统一网络架构处理困难。这与 2D 领域在统一潜在空间学习生成模型形成鲜明对比。

TRELLIS 想构建一个统一、多用途的潜在空间，支持跨表示的高质量 3D 生成与多样下游需求——这是此前很少被解决的问题。

## 核心问题
如何设计一个统一潜在表示，同时捕捉几何结构与外观纹理、可解码为多种 3D 格式、并支持灵活编辑？如何在此表示上训练可扩展的高质量生成模型？

## 方法详解

### 整体框架
1. **SLAT 表示**：稀疏 3D 网格（显式结构，编码局部体素属性）+ 视觉基础模型提取的稠密多视图视觉特征（纹理），两者结合；
2. **生成模型**：为 SLAT 定制的 rectified flow transformer（流匹配 + DiT），规模最高 2B；
3. **多格式解码**：同一潜在可解码为 Radiance Field、3D Gaussian、mesh；
4. **训练数据**：500K 多样 3D 资产。

### 关键设计
1. **SLAT（核心创新）**：
   - 引入显式稀疏 3D 结构，通过描述物体周围局部体素属性来解码为不同 3D 表示；
   - 跳过无 3D 信息的体素 → 高效高分辨率建模；
   - 引入局部性（locality）→ 支持灵活编辑。
2. **结构 + 纹理统一**：稀疏网格管几何结构，稠密多视图特征管外观纹理——一个表示同时涵盖两者。
3. **Rectified Flow Transformer**：用流匹配训练，2B 参数规模化——生成质量与可扩展性。
4. **多格式输出 + 局部编辑**：用户可选输出格式（Gaussian/Radiance Field/mesh），并支持局部 variation 编辑（如"房子→树+河"）。
5. **约 10 秒生成**：兼顾质量与效率。

### 训练策略
两阶段（SLAT 编码/解码 + rectified flow 生成）；对比 diffusion vs rectified flow，后者更优。

## 实验关键数据

**外观/几何质量**

| 方法 | PSNR↑ | LPIPS↓ | CD↓ | F-score↑ | PSNR-N↑ | LPIPS-N↓ |
|---|---|---|---|---|---|---|
| LN3Diff | 26.44 | 0.076 | 0.0299 | 0.9649 | 27.10 | 0.094 |
| 3DTopia-XL | 25.34 | 0.074 | 0.0128 | 0.9939 | 31.87 | 0.080 |
| CLAY | - | - | 0.0124 | 0.9976 | 35.35 | 0.035 |
| **TRELLIS** | **32.74** | **0.025** | **0.0083** | **0.9999** | **36.11** | **0.024** |

**文本/图像条件生成（CLIP↑ / FD_dinov2↓）**：TRELLIS-XL 在 CLIP（26.70 image cond）、FD_dinov2（237.48）上全面领先 Shap-E/LGM/InstantMesh/3DTopia-XL/LN3Diff/GaussianCube。

**Diffusion vs Rectified Flow**：Stage 1 flow 比 diffusion 的 CLIP 25.40 vs 25.09、FD 113.42 vs 132.71——流匹配更优。

### 要点
- PSNR 32.74、LPIPS 0.025、CD 0.0083、F-score 0.9999，全面 SOTA。
- Rectified flow 优于 diffusion（CLIP/FD 指标）。
- 2B 参数 + 500K 数据的规模化效果显著。
- 多格式解码 + 局部编辑是独有能力。

## 亮点 / 我学到了什么
- **"统一潜在空间"在 3D 的实现**：像 2D 的 latent diffusion 一样，TRELLIS 用 SLAT 统一了多种 3D 表示——统一表示是领域成熟的关键标志。
- **稀疏结构 + 稠密特征的互补**：稀疏网格保结构与编辑局部性，稠密视觉特征保纹理——"结构+外观分离又统一"的设计值得借鉴。
- **Rectified Flow 的规模化优势**：流匹配在 3D 生成上优于传统 diffusion——生成模型选型的重要参考。
- **多格式解码的实用性**：一个模型输出 Gaussian/RF/mesh，适配不同下游——好表示的红利。

## 局限与展望
- 输出 mesh 非参数化 CAD/B-rep，不可编辑为工程模型、无设计历史。
- 局部编辑能力虽新颖，但精确几何控制（尺寸/公差）有限。
- 2B 参数推理成本较高（虽 10 秒）。
- 稀疏网格分辨率与显存权衡仍存在。

## 与相关工作的对比
- **vs CLAY/3DTopia-XL/LN3Diff（大规模 3D 生成）**：TRELLIS 在 PSNR/CD/F-score 全面领先。
- **vs Shap-E/InstantMesh/LGM**：条件生成 CLIP/FD 更优。
- **vs Hunyuan3D 2.0**：同为大规模生成，TRELLIS 强调统一潜在 + 多格式解码。
- **vs 工程 CAD 方法**：TRELLIS 是视觉 3D（Gaussian/RF/mesh），非参数化 CAD——目标不同。

## 与我的研究方向的关联
- **TRELLIS 是我研究链路中的核心工具（最高相关）**：我的研究涉及 TRELLIS 图生 3D 用于家具/结构设计生成——理解其 SLAT 表示、rectified flow、多格式解码，是优化我生成 pipeline 的基础。
- **SLAT 统一表示 → 结构/外观解耦**：稀疏网格（结构）+ 稠密特征（纹理）的设计，与我"结构可仿真、外观可渲染"的家具建模思路一致——可借鉴其表示分离。
- **局部编辑 → 结构局部修改**：TRELLIS 的局部 variation 编辑可用于家具局部改型（如换椅背样式），对接我的结构迭代优化工作流。
- **图生 3D → CAD 的转换需求**：TRELLIS 输出 mesh/Gaussian 非工程 CAD，我需研究"视觉 3D → 可仿真 B-rep"的转换——这是连接我 TRELLIS 生成与 FEA 分析的关键 gap。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 统一 SLAT 表示 + 多格式解码 + 局部编辑的 3D 生成
- 实验充分度: ⭐⭐⭐⭐⭐ 外观/几何/条件生成多指标 + 大规模 + 消融
- 写作质量: ⭐⭐⭐⭐ CVPR 标准，表示设计阐述清晰
- 对我的价值: ⭐⭐⭐⭐⭐ TRELLIS 核心参考 + 结构/外观解耦 + 局部编辑，直击我的生成链路

## 相关论文
- [\[arXiv 2025\] Hunyuan3D 2.0: Scaling Diffusion for 3D Assets](../others/hunyuan3d_2_0_scaling_diffusion_models_for_high_resolution_textured_3d.md)
- [\[CVPR 2025\] Kiss3DGen: Repurposing Image Diffusion Models](kiss3dgen_repurposing_image_diffusion_models_for_3d_asset_generation.md)
- [\[arXiv 2024\] InstantMesh: Efficient 3D Mesh Generation](../others/instantmesh_efficient_3d_mesh_generation_from_a_single_image_with.md)
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../others/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
