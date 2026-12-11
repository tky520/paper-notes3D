---
title: >-
  [论文解读] Advances in 3D Generation: A Survey
description: >-
  [arXiv 2024][3D生成][综述] 腾讯 AI Lab 等系统性梳理 3D 生成领域，按"3D表示 + 生成方法（前馈/优化/程序化/新视角合成）+ 数据集 + 应用 + 开放挑战"建立结构化路线图，是进入 3D 生成领域的全景式地图。
tags:
  - "arXiv 2024"
  - "物理引导的3D生成与编辑"
  - "3D生成"
  - "综述"
  - "NeRF"
  - "扩散模型"
  - "3D表示"
  - "SDS"
---
# Advances in 3D Generation: A Survey

**会议**: arXiv 2024（综述）
**arXiv**: [2401.17807](https://arxiv.org/abs/2401.17807)
**代码**: 暂无
**领域**: 3D视觉 / 生成模型
**关键词**: 3D生成, NeRF, 扩散模型, 自回归, SDS, 3D表示, 多视角一致性

## 一句话总结
系统梳理 3D 内容生成领域，建立"3D 表示 → 生成方法（前馈/基于优化/程序化/生成式新视角合成四大范式）→ 数据集 → 应用 → 开放挑战"的结构化路线图，并从算法范式和多维度两个视角对海量工作分类，帮助研究者快速定位。

## 背景与动机
3D 模型生成是计算机图形学的核心任务，在视频游戏、电影、虚拟角色、沉浸式体验和元宇宙中有巨大需求。图像/视频生成因扩散模型和大型生成模型（Stable Diffusion、Imagen、DALL-E 3）取得质的飞跃，但**3D 生成不是 2D 方法的简单延伸**：3D 资产相对稀缺（不像图像可从网络大量爬取）、3D 表示形式多样（点云/Mesh/Voxel/SDF/NeRF/Tri-plane）、评估生成质量需要多视角一致性等复杂目标函数。领域发展太快，亟需一份系统化的路线图。

## 核心问题
如何建立一个统一框架，把分散在 3D 表示、生成范式、数据集、应用各处的海量工作组织起来，让读者既能快速理解整体框架，又能按自身需求定位相关工作？

## 方法详解（本文为综述，此节梳理其核心 Taxonomy）

### 整体框架
综述按五大板块展开：Sec.3 **3D 表示与渲染**（生成的骨架）→ Sec.4 **生成方法**（核心，按算法范式分四类）→ Sec.5 **数据集** → Sec.6 **应用** → Sec.7 **开放挑战**。

### 关键设计：四大生成范式
1. **前馈生成（Feedforward）**：一次性直接输出 3D 模型，主流是生成模型——扩散模型（Point-E、3DShape2VecSet、DreamFusion）、自回归模型（PolyGen、AutoSDF）、VAE、GAN（EG3D、GIRAFFE）、Normalizing Flow（PointFlow）。表 1 从"生成模型/生成空间/重建空间/渲染方式/监督来源/条件"六个维度系统对比。
2. **基于优化的生成（Optimization-based）**：以 SDS（Score Distillation Sampling）为代表，把 2D 扩散模型的知识蒸馏到 3D 表示——DreamFusion（文本→3D）、Make-It-3D（图像→3D）。无需 3D 真值，但优化慢、有多面脸等问题。
3. **程序化生成（Procedural）**：用规则/语法生成，可控性强。
4. **生成式新视角合成（Generative Novel View Synthesis）**：Zero-1-to-3、MVDream 等视角条件扩散模型，单图生成多视角再重建 3D，泛化到 in-the-wild 图像。

### 关键设计：3D 表示
连续隐式表示（SDF、Occupancy、NeRF）、显式表示（点云、Mesh、Voxel、Tri-plane）、混合表示。表示决定了可用的渲染函数（体积渲染/表面渲染/网络渲染）和监督来源（2D/3D/SDS）。

## 实验关键数据

综述的核心"数据"是其系统性统计（表 1-5 及图 4）：

| 数据集 | 类型 | 年份 | 样本数 | 类别 |
|---|---|---|---|---|
| ShapeNet | 3D data | 2015 | 51K | objects |
| Objaverse | 3D data | 2022 | 800K | objects |
| Objaverse-XL | 3D Data | 2023 | 10.2M | objects |
| MVImgNet | multi-view images | 2023 | 219K (6.5M images) | 物体 |
| CO3D | multi-view images | 2021 | 19K (1.5M images) | objects |

单图/文本→3D 方法对比（部分）：

| Method | Chamfer Distance ↓ | Volume IoU ↑ |
|---|---|---|
| Point-E | 0.0426 | 0.2875 |
| Zero-1-to-3 | 0.0339 | 0.5035 |
| SyncDreamer | 0.0261 | 0.5421 |

CLIP-Similarity / PSNR / LPIPS 对比中 SyncDreamer（0.837 / 25.896 / 0.059）与 Magic123 表现领先。表 3 统计各 LLM/生成方法应用的工作数量（如图像生成 1 篇等）。

### 消融实验要点
综述无消融，但"开放挑战"一节实质是领域痛点清单：多视角一致性与 3D 几何质量评估困难、3D 数据稀缺、从 2D 先验到 3D 的对齐（Janus 问题）、生成效率与纹理质量等。

## 亮点 / 我学到了什么
- **多视角分类法**：既按算法范式（前馈/优化/程序化/NVS）分，又按表示/监督/条件多维度交叉，查文献极方便。
- **SDS 作为 2D→3D 桥梁**的清晰定位——DreamFusion 系列的本质是用 2D 扩散先验做 3D 优化，理解这点就理解了近年 text-to-3D 的主流。
- **表示决定一切**：生成空间、重建空间、渲染方式、监督来源都由 3D 表示选择派生，这是分析任何 3D 生成方法的第一性问题。
- **结构化的 evolution tree**：展示了方法间的传承关系，比平铺罗列更有洞察。

## 局限与展望
- 2024 年初的工作，未覆盖后续 3D Gaussian Splatting 驱动的生成、视频扩散驱动的 4D 生成等最新方向。
- 对不同范式的优劣缺乏定量横评（数据集、指标不统一）。
- 伦理/版权（3D 资产训练数据）讨论较少。

## 与相关工作的对比
- **vs 2D 生成综述**：本文强调 3D 特有的表示、多视角一致性、数据稀缺三大挑战，不能照搬 2D 框架。
- **vs 其他 3D 生成综述**：亮点是按"算法范式"而非单纯按表示或应用组织，并给出六维度对比表。

## 与我的研究方向的关联
- 这是我的核心领域（3D 生成 + 结构仿真）的**全景地图**：SDS、TRELLIS 的结构化潜变量、图生 3D 都在这张图的相应位置。
- "3D 表示选择决定监督与渲染"的视角，直接指导我理解 fTetWild 四面体网格、B-rep 等工程表示与 AI 生成表示的差异与衔接。
- 与物理/结构结合（PhysX-3D、DSO）正是"开放挑战"中"生成结果可用性"的延伸，是我后续工作的切入点。

## 评分
- 新颖性: ⭐⭐⭐ 综述，创新在分类体系与结构化组织
- 实验充分度: ⭐⭐⭐⭐⭐ 覆盖面极广，多维度对比表详实
- 写作质量: ⭐⭐⭐⭐ 结构清晰，路线图视角好
- 对我的价值: ⭐⭐⭐⭐⭐ 领域入门与文献定位的必备地图

## 相关论文
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents for Scalable and Versatile 3D Generation](../CVPR/structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
- [\[AAAI 2026\] Advances in 3D Generation 后续：3D Generation with Diffusion](../NEURIPS/attention_is_all_you_need.md)
