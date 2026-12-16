---
title: >-
  [论文解读] TRELLIS 2: 原生且紧凑的 3D 生成结构化潜在表示
description: >-
  [CVPR 2026][O-Voxel][清华/MSRA] TRELLIS 2 提出"场无关"稀疏体素 O-Voxel——同时编码几何与外观(含 PBR 参数)，鲁棒建模任意拓扑(开放/非流形/全封闭)；配 Sparse Compression VAE 高压缩紧凑潜在 + 4B 参数 flow-matching 生成模型。1536³ 资产重建/约 1 分钟生成，紧凑度远超 TRELLIS/Dora/SparseFlex（Ours 512 仅 2.2K token 达 PI 0.888），几何材质质量全面超越。
tags:
  - "CVPR 2026"
  - "3D生成与编辑"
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

## 研究背景与动机
**领域现状**：3D 生成在潜在表示设计与大规模生成模型推动下飞速进步，主流范式是把 3D 资产编码成紧凑隐空间、再训练 latent 生成模型，重建与生成质量已接近工业可用（CLAY、TRELLIS、Dora、Direct3D、SparseFlex 等）。

**现有痛点**：瓶颈卡在「表示」这一层。其一，几何表示几乎都基于等值面场（SDF、Flexicubes），难处理开放曲面、非流形几何与封闭内部结构，且需要 SDF 求值、flood-fill、迭代优化等昂贵预处理；其二，多数工作只做形状、忽略与形状强相关的外观与材质；其三，即便 TRELLIS 的 SLAT 联合建模几何与外观，它依赖多视图 2D 图像特征输入、以纯渲染监督来学，复杂结构与材质捕捉不足，且稀疏体素路线 token 数巨大、压缩率低。

**核心矛盾**：「无结构隐空间」（CLAY/3DShape2VecSet 系）压缩率高但重建保真度受限；「结构化稀疏隐空间」（TRELLIS/SparseFlex）保真度高但 token 太多、难扩到高分辨率。两条路线都没能既紧凑又高保真，而且都绕开了「直接从原生 3D 数据学外观/材质」这件事。

**本文思路**：造一个能忠实承载任意 3D 资产全谱信息（任意拓扑几何 + 完整 PBR 材质）、又能被神经网络高效压成紧凑隐空间的原生 3D 表示——「场无关」全能体素 O-Voxel；再配高压缩比的稀疏卷积 VAE（SC-VAE）学出紧凑结构化隐空间，最后在其上训练 4B 参数的三阶段 flow-matching 生成模型，端到端出全纹理 3D 资产。

## 方法详解

### 整体框架
围绕三件事层层搭建：① 定义能装下任意几何与材质的原生 3D 表示 **O-Voxel**；② 学一个把它高度压缩的隐空间 **Sparse Compression VAE**；③ 在隐空间里训练 **4B 参数 flow-matching 生成模型**。输入一张图像，模型在紧凑隐空间里依次生成「稀疏结构 → 几何 → 材质」三组隐码，解码回 O-Voxel，再即时转回带 PBR 材质的 mesh。

### 关键设计
1. **O-Voxel 场无关表示**：不依赖 SDF/等值面场，直接用稀疏体素编码几何 + 外观（含 PBR 参数：base color / roughness / metallic / alpha），鲁棒建模开放、非流形、完全封闭表面，并保留封闭内部结构；每个活跃体素存对偶顶点、交点标志与切分权重，mesh↔O-Voxel 可即时双向互转（无需 SDF 求值与迭代优化）。
2. **外观超越纹理颜色**：捕捉完整 PBR 参数（粗糙度、金属度、基础色、不透明度），其中不透明度让它能表达半透明材质，超出「只有纹理颜色」的范畴。
3. **Sparse Compression VAE**：全稀疏卷积 U 形 VAE，高空间压缩率（16×，Ours 512 仅 2.2K token），紧凑潜在下仍保高精度；形状与材质用两个解耦的 VAE，支持「先形状后材质」的顺序生成。
4. **4B 参数 flow matching**：大规模生成模型，推理仍高效（约 1 分钟生成 1536³ 资产）。
5. **原生 3D 监督**：从原生 3D 数据学习（不同于 TRELLIS 的多视图 2D 特征），更好捕捉结构与材质，摆脱视角相关的烘焙后处理。

### 损失函数 / 训练策略
SC-VAE 在多样公共 3D 资产数据上训练，生成模型为大规模 flow-matching 模型；推理时 35s 形状 + 25s 纹理。

## 实验关键数据

### 主实验
**重建保真度与紧凑度（Toys4K，MD↓/FI↑/CD↓/PSNR↑）**

| 方法 | #Token | 压缩 | MD↓ | FI↑ | CD↓ | PSNR↑ |
|---|---|---|---|---|---|---|
| Dora | 2.0K | - | 37.7 | 366.1 | 0.019 | 27.26 |
| TRELLIS | 9.6K | 4× | 0.108 | 85.07 | 0.074 | 30.29 |
| Direct3D-S2 1024 | 17K | 8× | 73.17 | 13.45 | 0.001 | 27.38 |
| SparseFlex 1024 | 225K | 4× | 0.3132 | 0.845 | 0.8062 | 37.34 |
| **Ours 512** | **2.2K** | **16×** | **0.0323** | **0.888** | 0.5890 | 39.54 |
| **Ours 1024** | 9.6K | **16×** | **0.0042** | **0.971** | 0.5660 | **43.11** |

**生成质量（CLIP/ULIP-2/Uni3D/用户偏好）**：TRELLIS 2 在 alignment（CLIP/ULIP/Uni3D）与用户偏好（Pref%）上领先。

### 消融实验
（本地笔记未记录具体消融数据。）

### 关键发现
- 紧凑度质变：2.2K token 达 FI 0.888，而 TRELLIS 9.6K token 仅 FI 85.07（量级差异）。
- 16× 压缩率，高于 TRELLIS 4×、Direct3D 8×。
- PSNR 43.11（Ours 1024），重建质量最高。
- 4B 参数大规模 + 约 1 分钟生成，质量与效率兼顾。

## 亮点与洞察
- **「场无关」表示突破等值面局限**：O-Voxel 不依赖 SDF/Flexicubes，直接支持开放/非流形/封闭拓扑——表示层面的根本改进，扩大了可建模对象范围。
- **紧凑 + 高保真的兼得**：2.2K token 达 FI 0.888，说明好的表示（O-Voxel + Sparse VAE）能在极少 token 下保留极高精度——表示效率远超堆 token。
- **外观即几何的一部分**：同时编码 PBR 参数，把材质纳入统一表示——几何与外观原生联合，而非后贴纹理。
- **原生 3D 监督 > 多视图 2D 特征**：从 3D 数据直接学习，避免 TRELLIS 依赖多视图特征的信息损失——数据源选择决定表示质量。

## 局限与展望
- 输出是 O-Voxel 解码的资产（mesh/GS），非参数化 CAD/B-rep——工程应用受限。
- 4B 参数规模大，训练资源要求高（虽推理约 1 分钟）。
- 1536³ 高分辨率生成仍需约 1 分钟——实时性有限。
- 对工程公差/精确尺寸无保证。

## 相关工作与启发
- **vs TRELLIS（前作）**：O-Voxel 取代 SLAT，场无关 + PBR + 原生 3D 监督，紧凑度（16× vs 4×）与保真度质变。
- **vs Dora/SparseFlex/Direct3D**：同 token 预算下保真度大幅领先。
- **vs Hunyuan3D 2.0**：同为大规模，TRELLIS 2 强调紧凑表示 + 任意拓扑 + PBR。
- **vs 工程 CAD 方法**：视觉 3D 路线，非参数化 CAD，不可直接编辑。

## 与我的研究方向的关联
TRELLIS 2 用场无关 O-Voxel 表示同时编码几何/外观/PBR，4B 参数、约 1 分钟生成——对 CAD 生成与编辑，它代表 3D 生成基础模型的最新上限，但输出仍是解码的 mesh/GS、非可编辑 CAD，缺构造历史与设计意图语义。它给 CAD 生成的启发在于：紧凑结构化潜在 + 原生监督能在极少 token 下保住高保真与任意拓扑，这条「表示效率」路线值得 CAD 表示借鉴；同时它明确暴露了视觉 3D 路线在「可编辑性、参数与尺寸精确、工程语义」上的空白——这正是 CAD 生成与编辑要补位的地方。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ O-Voxel 场无关表示 + 紧凑 VAE + 4B flow matching
- 实验充分度: ⭐⭐⭐⭐⭐ 重建/生成/紧凑度/用户研究 + 多基线
- 写作质量: ⭐⭐⭐⭐ CVPR 标准，图 1 紧凑度对比直观
- 价值: ⭐⭐⭐⭐⭐ TRELLIS 核心参考 + 紧凑表示 + 任意拓扑，直击我的生成链路

## 相关论文
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
- [\[arXiv 2026\] Text-Image Conditioned 3D Generation (TIGON)](../others/text_image_conditioned_3d_generation_tigon.md)
- [\[arXiv 2025\] Hunyuan3D 2.0: Scaling Diffusion for 3D Assets](../others/hunyuan3d_2_0_scaling_diffusion_models_for_high_resolution_textured_3d.md)
- [\[CVPR 2024\] RichDreamer: Normal-Depth Diffusion](richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail.md)
