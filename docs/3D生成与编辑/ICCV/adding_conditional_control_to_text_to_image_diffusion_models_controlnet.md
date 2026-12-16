---
title: >-
  [论文解读] ControlNet: 给文本到图像扩散模型添加条件控制
description: >-
  [ICCV 2023][可控生成][Stanford] ControlNet 锁定预训练大扩散模型、复用其强编码层作骨干，通过"零卷积"(zero convolution) 从零渐进增长参数、避免有害噪声影响微调，实现空间条件控制（边缘/深度/姿态/分割等）；小到 <50K 大到 >1M 数据都鲁棒。草图条件 Result Quality 4.22/条件保真 4.28 远超 Sketch-Guided，语义分割 FID 15.27 优于 PITI/LDM。是可控扩散生成的里程碑方法。
tags:
  - "ICCV 2023"
  - "3D生成与编辑"
  - "可控生成"
  - "ControlNet"
  - "零卷积"
  - "空间条件"
  - "Stable Diffusion"
  - "Stanford"
  - "微调"
---
# Adding Conditional Control to Text-to-Image Diffusion Models (ControlNet)

**会议**: ICCV 2023
**arXiv**: [2302.05543](https://arxiv.org/abs/2302.05543)
**代码**: 论文摘要未明确给出（ControlNet 广泛开源）
**领域**: 可控生成 / 扩散模型 / 条件控制
**关键词**: ControlNet, 零卷积, 空间条件控制, Stable Diffusion, Canny 边缘, 姿态, 深度, 语义分割, 微调

## 一句话总结
Stanford 提出 ControlNet——给大型预训练文生图扩散模型添加**空间条件控制**的神经网络架构：锁定生产级大扩散模型、复用其数十亿图像预训练的深而鲁棒编码层作强骨干，用"零卷积"（zero-initialized convolution layers）连接，参数从零渐进增长、确保无有害噪声影响微调；支持边缘、深度、分割、人体姿态等多种条件（单个/多个、有/无 prompt）。草图条件 Result Quality 4.22/Condition Fidelity 4.28 远超 Sketch-Guided（3.21/2.31），语义分割 FID 15.27 优于 PITI 19.74/LDM 25.35；小（<50K）大（>1M）数据集均鲁棒训练。

## 研究背景与动机
**领域现状与现有痛点**：
文生图扩散模型能通过 prompt 创造惊艳图像，但对图像**空间构图**的控制有限——仅靠文字难精确表达复杂布局、姿态、形状；用户常需反复试错修改 prompt。希望让用户提供额外图像（边缘图、姿态骨架、分割图、深度、法线等）直接指定想要的构图——即图像生成的条件控制。

端到端学习大文生图模型的条件控制很有挑战：特定条件的训练数据（约 100K）远小于通用文生图训练数据（LAION-5B，50 万倍）——直接微调/继续训练大模型有过拟合与灾难性遗忘风险。

**核心问题与本文思路**：
如何在不破坏预训练大模型能力的前提下，用少量条件数据为其添加多样化空间条件控制？如何稳定地训练这种条件控制模块？


## 方法详解

### 整体框架
ControlNet 锁定预训练扩散模型（如 Stable Diffusion）参数，复制其编码层作为可训练分支，用**零卷积**连接锁定骨干与可训练分支——条件信息通过零卷积注入，参数从零开始渐进学习。

### 关键设计
1. **锁定骨干 + 可训练副本（核心）**：
   - 保留生产级大模型的深编码层不动（冻结），保留其强先验；
   - 复制一份编码层做条件分支（可训练）——学习条件控制而不破坏原模型。
2. **零卷积（zero convolutions，核心创新）**：
   - 用零初始化的卷积层连接；
   - 初始时输出零 → 不引入任何噪声干扰预训练模型；
   - 训练中参数从零渐进增长 → 稳定微调，避免有害噪声。
3. **多条件支持**：边缘（Canny）、深度、分割、人体姿态等；支持单/多条件、有/无 prompt。
4. **数据鲁棒性**：小（<50K）大（>1M）数据集都能稳定训练——解决特定条件数据稀缺问题。
5. **广泛兼容**：可作为插件应用到各种扩散模型与任务（inpainting、depth-to-image、pose-to-image 等）。

### 损失函数 / 训练策略
冻结原模型，训练 ControlNet 分支（条件图像 + prompt）；推理时组合原模型 + ControlNet 输出。

## 实验关键数据

**草图控制（Result Quality↑ / Condition Fidelity↑，用户研究）**

| 方法 | Result Quality↑ | Condition Fidelity↑ |
|---|---|---|
| PITI (sketch) | 1.10±0.05 | 1.02±0.01 |
| Sketch-Guided (β=1.6) | 3.21±0.62 | 2.31±0.57 |
| Sketch-Guided (β=3.2) | 2.52±0.44 | 3.28±0.72 |
| ControlNet-lite | 3.93±0.59 | 4.09±0.46 |
| **ControlNet** | **4.22±0.43** | **4.28±0.45** |

**语义分割条件（FID↓ / CLIP-score↑ / CLIP-aes↑）**

| 方法 | FID↓ | CLIP-score↑ | CLIP-aes↑ |
|---|---|---|---|
| Stable Diffusion | 6.09 | 0.26 | 6.32 |
| VQGAN (seg.) | 26.28 | 0.17 | 5.14 |
| LDM (seg.) | 25.35 | 0.18 | 5.15 |
| PITI (seg.) | 19.74 | 0.20 | 5.77 |
| ControlNet-lite | 17.92 | 0.26 | 6.30 |
| **ControlNet** | **15.27** | 0.26 | 6.31 |

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 草图条件质量/保真双最高（4.22/4.28），远超 Sketch-Guided。
- 语义分割 FID 15.27，优于 PITI（19.74）、LDM（25.35）。
- 零卷积设计让小数据也能稳定训练——数据效率关键。
- 多条件、多任务兼容——通用可控生成框架。

## 亮点与洞察
- **"冻结 + 副本 + 零卷积"的微调范式**：锁定预训练模型保先验、副本学新条件、零卷积稳启动——这是给大模型添加新能力的通用安全模式，可迁移到很多领域（包括我的 CAD 生成模型条件控制）。
- **零卷积的精妙**：从零开始的参数注入保证训练初期不扰动原模型——"渐进式引入新信号"避免灾难性遗忘，是稳定微调的关键技巧。
- **少量数据适配大模型**：小数据（<50K）也能训练条件控制——破解"特定条件数据稀缺 vs 大模型数据饥饿"的矛盾。
- **插件化设计**：ControlNet 不改原模型、可组合——工程上极易复用，这是它广泛流行的原因。

## 局限与展望
- 主要是 2D 图像条件控制，3D 需间接（如先生成多视图）。
- 推理时需额外跑 ControlNet 分支，速度有开销。
- 多条件组合的冲突处理需设计。
- 条件图质量直接影响结果（如边缘图噪声）。

## 相关工作与启发
- **vs Sketch-Guided/PITI（条件生成）**：ControlNet 质量与保真度全面领先。
- **vs 直接微调**：零卷积 + 冻结骨干避免破坏预训练能力，小数据更稳。
- **vs 后续 ControlNet 变体**：ControlNet 是这类可控生成的开山与标准范式。

## 与我的研究方向的关联
- **可控生成范式 → 条件化家具生成（高相关）**：我研究涉及用草图/深度/结构图条件控制家具生成——ControlNet 的"冻结骨干 + 零卷积条件注入"可直接迁移到我的 TRELLIS/CAD 生成模型，加结构条件（如骨架图、载荷图）而不破坏生成先验。
- **草图/边缘条件 → 家具设计意图**：家具设计常从草图开始，ControlNet 的草图控制（质量 4.22）可用于"草图→家具 3D"的可控生成。
- **小数据适配 → 我的家具数据约束**：我的家具数据集规模有限，ControlNet 小数据（<50K）稳定训练的能力对我很有价值——无需海量数据即可加新条件。
- **结构条件控制 → 物理一致性**：可借鉴 ControlNet 思路，把"结构/应力条件"通过零卷积注入生成模型，实现物理感知的可控家具生成——这正是我"物理一致性嵌入 CAD 生成"的目标。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 零卷积 + 冻结骨干的条件控制架构
- 实验充分度: ⭐⭐⭐⭐⭐ 多条件 + 多任务 + 用户研究 + 数据规模鲁棒性
- 写作质量: ⭐⭐⭐⭐ ICCV 经典，架构阐述清晰
- 价值: ⭐⭐⭐⭐⭐ 可控生成范式 + 小数据适配 + 结构条件注入，直击我的条件化家具生成

## 相关论文
- [\[ICCV 2023\] X-Mesh: Text-driven 3D Stylization](x_mesh_towards_fast_and_accurate_text_driven_3d_stylization_via.md)
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](../CVPR/structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
- [\[CVPR 2024\] RichDreamer: Normal-Depth Diffusion](../CVPR/richdreamer_a_generalizable_normal_depth_diffusion_model_for_detail.md)
- [\[NeurIPS 2024\] Atlas3D: Physically Constrained Text-to-3D](../NeurIPS/atlas3d_physically_constrained_self_supporting_text_to_3d_for.md)
