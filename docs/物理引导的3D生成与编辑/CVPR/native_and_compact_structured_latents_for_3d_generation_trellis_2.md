---
title: >-
  [论文解读] TRELLIS 2: 原生且紧凑的 3D 生成结构化潜在表示
description: >-
  [CVPR 2026][O-Voxel][清华/MSRA] TRELLIS 2 提出"场无关"稀疏体素 O-Voxel——同时编码几何与外观(含 PBR 参数)，鲁棒建模任意拓扑(开放/非流形/全封闭)；配 Sparse Compression VAE 高压缩紧凑潜在 + 4B 参数 flow-matching 生成模型。1536³ 资产重建/约 1 分钟生成，紧凑度远超 TRELLIS/Dora/SparseFlex（Ours 512 仅 2.2K token 达 PI 0.888），几何材质质量全面超越。
tags:
  - "CVPR 2026"
  - "物理引导的3D生成与编辑"
  - "TRELLIS 2"
  - "O-Voxel"
  - "场无关表示"
  - "PBR材质"
  - "4B参数"
  - "微软亚洲研究院"
  - "紧凑潜在"
---
# Native and Compact Structured Latents for 3D Generation (TRELLIS 2)

**会议**: CVPR 2026
**arXiv**: [2512.14692](https://arxiv.org/abs/2512.14692)
**代码**: [microsoft.github.io/TRELLIS.2](https://microsoft.github.io/TRELLIS.2)
**领域**: 3D 生成 / 结构化潜在 / 紧凑表示
**关键词**: TRELLIS 2, O-Voxel, omni-voxel, 场无关表示, PBR, Sparse Compression VAE, flow matching, 4B 参数, 任意拓扑

## 一句话总结
清华大学与微软亚洲研究院等提出 TRELLIS 2——提出新的"场无关"（field-free）稀疏体素结构 **O-Voxel**：同时编码几何与外观（含 PBR 物理渲染参数），鲁棒建模任意拓扑（开放、非流形、完全封闭表面），克服现有等值面方法（SDF/Flexicubes）的固有局限；基于 O-Voxel 设计 Sparse Compression VAE（高空间压缩率、紧凑潜在）并训练 **4B 参数** flow-matching 生成模型。1536³ 资产重建、约 1 分钟生成（35s 形状+25s 纹理），紧凑度与保真度远超 TRELLIS/Dora/SparseFlex（Ours 512 仅 2.2K token 达 FI 0.888），几何与材质质量全面超越现有模型。

## 背景与动机
3D 生成 modeling 在潜在表示设计与大规模生成模型推动下飞速进步，但领域仍缺能忠实捕捉任意 3D 资产全谱信息、又能被神经网络高效处理的基础表示。现有大模型多依赖等值面场（SDF、Flexicubes）表示几何，有固有局限：难处理开放曲面、非流形几何、封闭内部结构；且多数只做几何生成，忽略与形状内在相关的外观/材质。TRELLIS 的 SLAT 虽联合建模几何外观，但依赖多视图 2D 特征输入与纯渲染监督，难捕捉复杂结构与材质。

TRELLIS 2 想用"原生 3D 数据"学习结构化潜在，解决复杂拓扑与细节外观的捕捉问题。

## 核心问题
如何设计一种表示，既鲁棒处理任意拓扑（开放/非流形/封闭），又同时编码几何与完整外观（含 PBR），且紧凑可高效生成？

## 方法详解

### 整体框架
1. **O-Voxel（omni-voxel，核心创新）**：场无关稀疏体素结构，编码几何 + 外观（含 PBR 参数：base color/roughness/metallic/alpha 等），支持任意拓扑；
2. **Sparse Compression VAE**：高空间压缩率 → 紧凑潜在空间；
3. **4B 参数 flow-matching 模型**：在多样公共 3D 数据上训练的大规模生成模型。

### 关键设计
1. **O-Voxel 场无关表示**：不依赖等值面场，直接用稀疏体素编码——鲁棒建模开放/非流形/完全封闭表面，保留封闭结构（图 1 第二行）。
2. **外观超越纹理颜色**：捕捉 PBR 参数（粗糙度、金属度、基础色等）——完整材质信息。
3. **Sparse Compression VAE**：高空间压缩率，紧凑潜在（Ours 512 仅 2.2K token）——又以少 token 达高精度。
4. **4B 参数 flow matching**：大规模生成，推理仍高效（约 1 分钟生成 1536³ 资产）。
5. **原生 3D 监督**：从原生 3D 数据学习（不同于 TRELLIS 的多视图 2D 特征），更好捕捉结构与材质。

### 训练/推理
在多样公共 3D 资产数据上训练 VAE + 4B flow-matching 模型；推理时 35s 形状 + 25s 纹理。

## 实验关键数据

**重建保真度与紧凑度（Toys4K，MD↓/FI↑/CD↓/PSNR↑）**

| 方法 | #Token | 压缩 | MD↓ | FI↑ | CD↓ | PSNR↑ |
|---|---|---|---|---|---|---|
| Dora | 2.0K | - | 37.7 | 366.1 | 0.019 | 27.26 |
| TRELLIS | 9.6K | 4× | 0.108 | 85.07 | 0.074 | 30.29 |
| Direct3D-S2 1024 | 17K | 8× | 73.17 | 13.45 | 0.001 | 27.38 |
| SparseFlex 1024 | 225K | 4× | 0.3132 | 0.845 | 0.8062 | 37.34 |
| **Ours 512** | **2.2K** | **16×** | **0.0323** | **0.888** | 0.5890 | 39.54 |
| **Ours 1024** | 9.6K | **16×** | **0.0042** | **0.971** | 0.5660 | **43.11** |

> Ours 512 用最少 token（2.2K）+ 最高压缩（16×）达 FI 0.888、PSNR 39.54——紧凑与保真兼得。

**生成质量（CLIP/ULIP-2/Uni3D/用户偏好）**：TRELLIS 2 在 alignment（CLIP/ULIP/Uni3D）与用户偏好（Pref%）上领先。

### 要点
- 紧凑度质变：2.2K token 达 FI 0.888，而 TRELLIS 9.6K token 仅 FI 85.07（量级差异）。
- 16× 压缩率，高于 TRELLIS 4×、Direct3D 8×。
- PSNR 43.11（Ours 1024），重建质量最高。
- 4B 参数大规模 + 约 1 分钟生成，质量与效率兼顾。

## 亮点 / 我学到了什么
- **"场无关"表示突破等值面局限**：O-Voxel 不依赖 SDF/Flexicubes，直接支持开放/非流形/封闭拓扑——表示层面的根本改进，扩大了可建模对象范围。
- **紧凑 + 高保真的兼得**：2.2K token 达 FI 0.888，说明好的表示（O-Voxel + Sparse VAE）能在极少 token 下保留极高精度——表示效率远超堆 token。
- **外观即几何的一部分**：同时编码 PBR 参数，把材质纳入统一表示——几何与外观原生联合，而非后贴纹理。
- **原生 3D 监督 > 多视图 2D 特征**：从 3D 数据直接学习，避免 TRELLIS 依赖多视图特征的信息损失——数据源选择决定表示质量。

## 局限与展望
- 输出是 O-Voxel 解码的资产（mesh/GS），非参数化 CAD/B-rep——工程应用受限。
- 4B 参数规模大，训练资源要求高（虽推理约 1 分钟）。
- 1536³ 高分辨率生成仍需约 1 分钟——实时性有限。
- 对工程公差/精确尺寸无保证。

## 与相关工作的对比
- **vs TRELLIS（前作）**：O-Voxel 取代 SLAT，场无关 + PBR + 原生 3D 监督，紧凑度（16× vs 4×）与保真度质变。
- **vs Dora/SparseFlex/Direct3D**：同 token 预算下保真度大幅领先。
- **vs Hunyuan3D 2.0**：同为大规模，TRELLIS 2 强调紧凑表示 + 任意拓扑 + PBR。
- **vs 工程 CAD 方法**：视觉 3D 路线，非参数化 CAD。

## 与我的研究方向的关联
- **TRELLIS 系列是我生成链路的核心（最高相关）**：我研究涉及 TRELLIS 图生 3D，TRELLIS 2 的 O-Voxel + 4B flow matching 是该系列最新进展——理解它对我升级生成 pipeline 至关重要。
- **紧凑表示 → 大规模家具数据**：16× 压缩 + 2.2K token，对我处理大规模家具数据集（合并 train/test、8 视角）的存储与训练效率有直接价值。
- **任意拓扑 + 封闭结构 → 复杂家具**：家具可能有开放/中空/封闭结构（如桌腿内腔），O-Voxel 支持任意拓扑比等值面方法更适合——但需转换为 B-rep 才能 FEA。
- **视觉 3D → 工程 CAD 的 gap**：TRELLIS 2 仍是视觉资产，我的 FEA 链路需要参数化 B-rep——"O-Voxel/高斯 → 可仿真 B-rep"的转换是我必须解决的关键环节。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ O-Voxel 场无关表示 + 紧凑 VAE + 4B flow matching
- 实验充分度: ⭐⭐⭐⭐⭐ 重建/生成/紧凑度/用户研究 + 多基线
- 写作质量: ⭐⭐⭐⭐ CVPR 标准，图 1 紧凑度对比直观
- 对我的价值: ⭐⭐⭐⭐⭐ TRELLIS 核心参考 + 紧凑表示 + 任意拓扑，直击我的生成链路

## 相关论文
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
- [\[arXiv 2026\] Text-Image Conditioned 3D Generation (TIGON)](../others/text_image_conditioned_3d_generation_tigon.md)
- [\[arXiv 2025\] Hunyuan3D 2.0: Scaling Diffusion for 3D Assets](../others/hunyuan3d_2_0_scaling_diffusion_models_for_high_resolution_textured_3d.md)
- [\[CVPR 2024\] RichDreamer: Normal-Depth Diffusion](richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail.md)
