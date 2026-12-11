---
title: >-
  [论文解读] InstantMesh: 基于稀疏视角大重建模型的单图高效 3D 网格生成
description: >-
  [arXiv 2024][图生3D][腾讯ARC] 前馈式单图生成 3D 网格框架：结合现成多视角扩散模型 + LRM 架构的稀疏视角重建模型，10 秒内生成高质量 3D mesh；先从单图生成多视角，再稀疏视角重建为网格（无需 NeRF 的逐场景优化）。LPIPS 0.119、CD 0.177、FS 0.882 全面超 TripoSR/CRM/LGM，兼具质量与效率。
tags:
  - "arXiv 2024"
  - "物理引导的3D生成与编辑"
  - "图生3D"
  - "InstantMesh"
  - "稀疏视角重建"
  - "LRM"
  - "多视角扩散"
  - "腾讯ARC"
  - "前馈生成"
---
# InstantMesh: Efficient 3D Mesh Generation from a Single Image with Sparse-view Large Reconstruction Models

**会议**: arXiv 2024 (arXiv:2404.07191v2)
**arXiv**: [2404.07191](https://arxiv.org/abs/2404.07191)
**代码**: [github.com/TencentARC/InstantMesh](https://github.com/TencentARC/InstantMesh)
**领域**: 图生 3D / 稀疏视角重建 / 前馈生成
**关键词**: InstantMesh, 单图生3D, 稀疏视角, 大重建模型 LRM, 多视角扩散, 前馈, 3D 网格, 腾讯 ARC

## 一句话总结
腾讯 ARC Lab 与上海科技大学提出 InstantMesh——前馈式单图 3D 网格生成框架：把现成多视角扩散模型（单图→多视角）与基于 LRM 架构的稀疏视角重建模型（多视角→3D mesh）协同，10 秒内生成多样化高质量 3D 资产，且具显著训练可扩展性；直接输出 mesh（而非 NeRF），避免逐场景优化。LPIPS 0.119、CD 0.177、FS 0.882，全面超越 TripoSR、CRM、LGM 等基线。

## 背景与动机
单图生 3D 是 3D 视觉的基础任务，但因其病态性（单视图几何歧义）而具挑战。SDS（Score Distillation Sampling）类方法（DreamFusion 等）从 2D 蒸馏 3D 知识，但每例优化耗时数小时、几何差、有 Janus（多头）问题。近期工作要么微调多视角扩散模型再从多视图恢复 3D，要么训练大重建模型（LRM）直接映射图像 token 到 3D 表示（triplane/3D Gaussian）。但前者有网格优化不一致，后者分辨率受限、计算昂贵。

InstantMesh 想同时实现高质量、一致性、高效率：用多视角扩散 + 稀疏视角 LRM 前馈重建，直接输出 mesh。

## 核心问题
如何从单张图像高效、高质量地生成 3D 网格？如何结合多视角扩散与稀疏视角大重建模型的优势，避免 SDS 的耗时与 LRM 的低分辨率问题？

## 方法详解

### 整体框架
两阶段前馈管线：
1. **多视角生成**：用现成多视角扩散模型把单图生成多个视角（通常 6 视角）；
2. **稀疏视角重建**：基于 LRM 架构的重建模型把多视角图重建为 3D 表示，并直接提取网格（flexicubes / 网格）。

### 关键设计
1. **多视角扩散 + 稀疏视角 LRM 协同（核心）**：发挥两者优势——扩散提供一致性多视角，LRM 提供快速前馈重建。
2. **直接输出 mesh**：相比 InstantNeRF 输出 NeRF，InstantMesh 直接生成网格，无需 marching cubes 后处理或逐场景优化，更快更实用。
3. **高分辨率渲染**：Render size 512（base/large），高于 InstantNeRF 的 192——更高质量的几何细节。
4. **可扩展性**：框架设计支持训练规模化（更大 transformer layers/dim、triplane dim）。
5. **10 秒生成**：前馈推理，单图到 mesh 仅需约 10 秒。

### 训练/推理策略
在 Objaverse 等数据上训练；推理时单图→多视角→mesh 全前馈。

## 实验关键数据

**模型配置对比**

| 参数 | InstantNeRF base/large | InstantMesh base/large |
|---|---|---|
| 表示 | NeRF | **Mesh** |
| Transformer layers | 12/16 | 12/16 |
| Triplane dim | 40/80 | 40/80 |
| Render size | 192/192 | **512/512** |

**定量对比（三组测试集，节选第一组）**

| 方法 | PSNR↑ | SSIM↑ | LPIPS↓ | CD↓ | FS↑ |
|---|---|---|---|---|---|
| TripoSR | 23.373 | 0.868 | 0.213 | 0.217 | 0.843 |
| LGM | 21.538 | 0.871 | 0.216 | 0.345 | 0.671 |
| CRM | 22.195 | 0.891 | 0.150 | 0.252 | 0.787 |
| **Ours (NeRF)** | 23.141 | **0.898** | **0.119** | **0.177** | **0.882** |
| **Ours (Mesh)** | 22.794 | 0.897 | 0.120 | 0.180 | 0.880 |

**另两组测试集趋势一致**：Ours 在 LPIPS（0.110/0.150）、CD（0.199/0.204）、FS（0.869/0.866）上持续领先。

### 要点
- LPIPS 显著优于基线：0.119 vs CRM 0.150、TripoSR 0.213——感知质量明显更好。
- CD（Chamfer Distance）0.177 最低，几何更准确。
- FS（F-Score）0.882 最高，重建完整性更好。
- Mesh 版本与 NeRF 版本质量接近，但 mesh 可直接用于下游（游戏/仿真/制造）。

## 亮点 / 我学到了什么
- **"多视角扩散 + 稀疏视角 LRM"的成熟组合**：把两个成熟组件协同（扩散保一致、LRM 保速度），是工程上很务实的架构选择——不必重新发明，组合得当即可 SOTA。
- **直接输出 mesh 的价值**：NeRF 需后处理且难编辑，直接 mesh 更贴合下游应用（游戏、仿真、3D 打印）——输出表示的选择往往决定实用价值。
- **前馈 = 效率质变**：10 秒 vs SDS 数小时，让单图生 3D 从"研究演示"走向"可用工具"。
- **高分辨率渲染提升细节**：512 vs 192 的渲染尺寸差异，说明分辨率是几何细节的关键瓶颈之一。

## 局限与展望
- 单图固有的几何歧义仍在，背面/遮挡区域依赖模型"猜测"，可能与真实不符。
- 输出是 mesh 而非参数化 CAD/B-rep——不可编辑、不可制造，与工程 CAD 需求有差距。
- 6 视角的稀疏重建在极复杂几何上可能细节丢失。
- 依赖多视角扩散模型质量，输入图风格偏移会影响多视角一致性。

## 与相关工作的对比
- **vs InstantNeRF（同团队）**：从 NeRF 改为直接 mesh，渲染分辨率 192→512，更实用。
- **vs TripoSR / LGM / CRM**：LPIPS/CD/FS 全面领先，几何与感知质量更优。
- **vs SDS 类（DreamFusion）**：前馈 10 秒 vs 逐场景优化数小时，效率质变。
- **vs Unique3D**：Unique3D 用多级放大 + ISOMER，在几何细节上更强（见下篇）；两者代表不同技术路线。

## 与我的研究方向的关联
- **图生 3D 的表示局限**：InstantMesh 输出 mesh，不可编辑、无参数化——对我的家具结构优化（需参数化 CAD 做 FEA）不适用，但可作为"从产品照片快速重建家具外观"的工具。
- **8 视角数据的相关性**：InstantMesh 用 6 视角重建，与我统一家具数据为 8 视角的思路相近——多视角数量与一致性的权衡是我也在处理的问题。
- **前馈重建 → 加速数据 pipeline**：我处理 DSO-V2 家具数据时，若需从渲染图反推几何，前馈模型比优化类方法高效得多。
- **与 CAD 生成的边界**：本知识库把图生 3D（mesh）与 CAD 生成并列，提醒我区分"视觉 3D"与"工程 CAD"——我的研究需要后者（可仿真、可制造）。

## 评分
- 新颖性: ⭐⭐⭐⭐ 多视角扩散 + 稀疏视角 LRM 前馈 mesh 生成的成熟组合
- 实验充分度: ⭐⭐⭐⭐⭐ 多测试集 + 多指标 + 与多个 SOTA 对比
- 写作质量: ⭐⭐⭐⭐ arXiv 论文，结构清晰
- 对我的价值: ⭐⭐⭐ 图生 3D 效率参考 + 多视角思路，但 mesh 非工程 CAD 相关性有限

## 相关论文
- [\[arXiv 2024\] Unique3D: High-Quality and Efficient 3D Mesh Generation](unique3d_high_quality_and_efficient_3d_mesh_generation_from_a_single.md)
- [\[CVPR 2023\] Objaverse: A Universe of Annotated 3D Objects](../CVPR/objaverse_a_universe_of_annotated_3d_objects.md)
- [\[CVPR 2024\] RichDreamer: Normal-Depth Diffusion for Text-to-3D](../CVPR/richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail.md)
