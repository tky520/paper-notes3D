---
title: >-
  [论文解读] Hunyuan3D 2.0: 面向高分辨率带纹理 3D 资产生成的扩散模型规模化
description: >-
  [arXiv 2025][大规模3D生成][腾讯] 开源大规模 3D 生成系统：Hunyuan3D-DiT（基于可扩展 flow-based DiT 的形状生成）+ Hunyuan3D-Paint（强几何/扩散先验的高分辨率纹理合成）+ Hunyuan3D-Studio（用户友好生产平台）；形状 V-IoU 93.6% 超 3DShape2VecSet/Michelangelo/Direct3D，纹理 CMMD 2.318/FID 26.44/CLIP 0.8893 超 Paint3D/TexPainter，在几何细节/条件对齐/纹理质量上超开源与闭源 SOTA。
tags:
  - "arXiv 2025"
  - "物理引导的3D生成与编辑"
  - "大规模3D生成"
  - "Hunyuan3D"
  - "DiT"
  - "纹理合成"
  - "腾讯"
  - "flow matching"
  - "开源"
---
# Hunyuan3D 2.0: Scaling Diffusion Models for High Resolution Textured 3D Assets Generation

**会议**: arXiv 2025 (arXiv:2501.12202v3)
**arXiv**: [2501.12202](https://arxiv.org/abs/2501.12202)
**代码**: [github.com/Tencent/Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2)
**领域**: 大规模 3D 生成 / 形状生成 / 纹理合成
**关键词**: Hunyuan3D 2.0, Hunyuan3D-DiT, Hunyuan3D-Paint, DiT, flow matching, 纹理合成, 腾讯, 开源基础模型

## 一句话总结
腾讯 Hunyuan3D 团队提出 Hunyuan3D 2.0——开源的大规模 3D 合成系统，包含两大基础组件：**Hunyuan3D-DiT**（可扩展的 flow-based diffusion transformer，生成与条件图像对齐的几何）+ **Hunyuan3D-Paint**（利用强几何与扩散先验，为生成或手工 mesh 合成高分辨率鲜艳纹理），并配套 Hunyuan3D-Studio 生产平台（支持低模、草图生 3D、动画）；系统评估显示其在几何细节、条件对齐、纹理质量上超越开源与闭源 SOTA，代码与权重公开以填补开源 3D 社区大规模基础模型的空白。

## 背景与动机
数字 3D 资产在游戏、影视、物理仿真、具身 AI 中无处不在，但制作流程（草图→建模→贴图）复杂耗时、需高专业技能。自动化高分辨率 3D 资产生成是近年最受期待的方向之一。

尽管图像/视频生成因扩散模型与大数据飞速发展，3D 生成在大模型/大数据时代相对停滞——3DShape2VecSet、Michelangelo、CLAY 逐步改进，但进展有限。其他领域的共同规律是：需要一个强开源基础模型（如图像领域的 Stable Diffusion、NLP 的 LLaMA）。Hunyuan3D 2.0 旨在填补开源 3D 社区这一空白。

## 核心问题
如何把扩散模型规模化到高质量 3D 形状与纹理生成？如何构建开源的基础 3D 生成模型，兼顾几何对齐、纹理质量与易用性？

## 方法详解

### 整体框架（图 1）
两大基础组件 + 一个平台：
1. **Hunyuan3D-DiT**：形状生成模型，基于可扩展的 flow-based diffusion transformer，生成与条件图像正确对齐的几何——为下游应用打基础；
2. **Hunyuan3D-Paint**：纹理合成模型，受益于强几何与扩散先验，为生成或手工 mesh 产出高分辨率、鲜艳的纹理图；
3. **Hunyuan3D-Studio**：多功能用户友好生产平台，简化 3D 资产再创作，支持专业/业余用户编辑甚至动画化 mesh。

### 关键设计
1. **Flow-based DiT 形状生成**：用流匹配（flow matching）+ DiT 架构，可扩展性强——规模化带来几何细节与对齐提升。
2. **形状-纹理解耦**：先形状（DiT）后纹理（Paint），两阶段各有专门基础模型——解耦让每阶段最优。
3. **强几何先验的纹理合成**：Paint 利用几何先验 + 扩散，生成高质量纹理，支持任意 mesh（生成或手工）。
4. **开源基础模型**：代码与预训练权重公开，填补开源 3D 社区空白——类似 Stable Diffusion 之于图像。
5. **生产平台**：Studio 让模型能力落地到实际应用（低模、草图生 3D、动画）。

### 训练/推理
在大规模 3D 数据上训练 DiT 与 Paint；推理时图像/文本条件 → 形状 → 纹理。

## 实验关键数据

**形状重建质量（ShapeVAE，V-IoU/S-IoU）**

| 方法 | V-IoU↑ | S-IoU↑ |
|---|---|---|
| 3DShape2VecSet | 87.88% | 80.66% |
| Michelangelo | 84.93% | 76.27% |
| Direct3D | 88.43% | 81.55% |
| **Hunyuan3D-ShapeVAE** | **93.6%** | **89.16%** |

**形状生成对齐（ULIP-T/I, Uni3D-T/I）**

| 方法 | ULIP-T↑ | ULIP-I↑ | Uni3D-T↑ | Uni3D-I↑ |
|---|---|---|---|---|
| Michelangelo | 0.0752 | 0.1152 | 0.2133 | 0.2611 |
| Craftsman 1.5 | 0.0745 | 0.1296 | 0.2375 | 0.2987 |
| Trellis | 0.0769 | 0.1267 | 0.2496 | 0.3116 |
| **Hunyuan3D-DiT** | 0.0771 | **0.1303** | **0.2519** | **0.3151** |

**纹理合成质量**

| 方法 | CMMD↓ | FID_CLIP↓ | CLIP-score↑ | LPIPS↓ |
|---|---|---|---|---|
| Text2Tex | 2.811 | 31.72 | 0.8680 | 0.0071 |
| Paint3D | 2.810 | 30.29 | 0.8724 | 0.0063 |
| TexPainter | 2.483 | 28.83 | 0.8789 | 0.0062 |
| **Hunyuan3D-Paint** | **2.318** | **26.44** | **0.8893** | **0.0059** |

### 要点
- ShapeVAE V-IoU 93.6%、S-IoU 89.16%，显著超 3DShape2VecSet(87.88%)/Direct3D(88.43%)。
- 形状生成 ULIP/Uni3D 对齐指标全面最优，条件对齐能力强。
- 纹理 CMMD 2.318、FID 26.44、CLIP 0.8893，全面超 Paint3D/TexPainter。
- 开源 + Studio 平台，工程生态完整。

## 亮点 / 我学到了什么
- **"大规模基础模型"范式进入 3D**：像 Stable Diffusion 之于图像，Hunyuan3D 2.0 试图成为 3D 的开源基座——规模 + 开源 + 生态（Studio）三管齐下。
- **形状-纹理解耦的成熟系统**：DiT 管形状、Paint 管纹理，两个专门基础模型各自 SOTA——解耦让每个子问题做到极致。
- **Flow-based DiT 的规模化**：用流匹配 + DiT 提升可扩展性与生成质量——这是当前生成模型的主流架构选择。
- **开源填补社区空白**：公开发布基础模型与权重，对推动整个 3D 生成领域意义重大——基础设施型贡献。

## 局限与展望
- 输出是带纹理 mesh，非参数化 CAD/B-rep——不可编辑、不可制造、无工程语义。
- 几何精度受 mesh 表示限制，对工程公差/尺寸精度无保证。
- 纹理与几何仍是两阶段，可能存在对齐误差。
- 3D 生成的"规模化"仍不及图像/语言领域的数据规模。

## 与相关工作的对比
- **vs 3DShape2VecSet/Michelangelo/CLAY**：Hunyuan3D-DiT 在形状生成与对齐上全面超越。
- **vs Trellis/Craftsman**：Uni3D/ULIP 对齐指标更优。
- **vs Paint3D/TexPainter**：纹理合成 CMMD/FID/CLIP 全面领先。
- **vs Unique3D/InstantMesh**：Hunyuan3D 2.0 是文本/图像条件的通用基础模型 + 纹理，规模与生态更完整。
- **与工程 CAD 的关系**：属"视觉 3D"路线，与 B-rep 生成（BrepGPT/DTGBrepGen 等）是不同目标。

## 与我的研究方向的关联
- **3D 生成基础模型的现状参照**：Hunyuan3D 2.0 代表当前视觉 3D 生成的最高水平，但输出 mesh 无工程语义——提醒我"视觉 3D 强大 ≠ 工程 CAD 可用"，我的研究需 B-rep/参数化路线。
- **形状-纹理解耦 → 我的结构-外观解耦**：DiT 管几何、Paint 管外观的分工，类比我可把家具的"结构（FEA）"与"外观（渲染）"分离建模。
- **DiT + flow matching 架构**：对我若做几何生成的模型选型有参考——flow-based DiT 是当前可扩展生成的主流。
- **Studio 平台的工程化思路**：把模型封装成易用平台，对我交付 DSO-v2 家具生成工具链有借鉴——工具化比模型本身更影响实用性。

## 评分
- 新颖性: ⭐⭐⭐⭐ 大规模 DiT+ Paint 解耦 3D 生成系统 + 开源基础模型
- 实验充分度: ⭐⭐⭐⭐⭐ 形状/纹理/对齐多指标 + 多基线 + 开源生态
- 写作质量: ⭐⭐⭐⭐ arXiv 报告，系统阐述完整
- 对我的价值: ⭐⭐⭐ 视觉 3D SOTA 参照 + 解耦/架构启发，但非工程 CAD 相关性有限

## 相关论文
- [\[CVPR 2023\] Objaverse: A Universe of Annotated 3D Objects](../CVPR/objaverse_a_universe_of_annotated_3d_objects.md)
- [\[arXiv 2024\] InstantMesh: Efficient 3D Mesh Generation](instantmesh_efficient_3d_mesh_generation_from_a_single_image_with.md)
- [\[arXiv 2024\] Unique3D: High-Quality Efficient 3D Mesh Generation](unique3d_high_quality_and_efficient_3d_mesh_generation_from_a_single.md)
- [\[CVPR 2024\] RichDreamer: Normal-Depth Diffusion for Text-to-3D](../CVPR/richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail.md)
