---
title: >-
  [论文解读] Img2CADSeq: 基于序列扩散的图像到 CAD 生成
description: >-
  [SIGGRAPH 2026][清华][图生CAD] 针对单视图图像重建高质量 B-rep 的拓扑约束复杂、操作序列冗长、2D-3D 模态鸿沟三大难题，提出多阶段流水线：CAD 序列编码为三级层次码本（EB 全局语义 / SP 拓扑布局 / CC 局部曲线，轮廓优于细节），用由粗到细点云作中间表示（Dens3R + PEFT + 不确定性感知 DGCNN），对比学习（InfoNCE）对齐点云与 CAD 序列嵌入，VQ-Diffusion 生成结构化序列并解码为标准 STEP。图像条件 CD 1.21×10⁻²、HF 2.2%、Seg Acc 97.2%（CADDreamer 1.36/2.4/96.1%）；无条件 MMD 0.958、COV 80.17% 全面领先；提出 CAD-220K（22 万）与 PrintCAD（2000+ 真实打印件图像）数据集。
tags:
  - "SIGGRAPH 2026"
  - "3D生成与编辑"
  - "图生CAD"
  - "B-rep生成"
  - "序列扩散"
  - "层次码本"
  - "点云桥"
  - "VQ-Diffusion"
  - "清华"
---
# Img2CADSeq: Image-to-CAD Generation via Sequence-Based Diffusion

**会议**: SIGGRAPH 2026 (ACM SIGGRAPH Conference Proceedings)
**arXiv**: [2605.13293](https://arxiv.org/abs/2605.13293)
**DOI**: 10.1145/3799902.3811174
**作者**: Shiyu Tan, Zixuan Zhao, Hao Gao, Zhiheng Chen, Xiaolong Yin, Enya Shen（清华大学）
**领域**: 图生 CAD / B-rep 生成 / 序列扩散
**关键词**: Img2CADSeq, 图生CAD, 三级层次码本, Extrude-Block, Sketch-Patch, Curve-Cluster, 点云桥, InfoNCE, VQ-Diffusion, STEP, CAD-220K, PrintCAD

## 一句话总结
针对单视图图像重建高质量 B-rep 的三大难题（拓扑约束复杂、操作序列冗长、2D 图像与 3D CAD 的模态鸿沟），清华提出 Img2CADSeq 多阶段流水线：把 CAD 操作序列编码进**三级层次码本**（Extrude-Block 全局语义 / Sketch-Patch 拓扑布局 / Curve-Cluster 局部曲线，遵循「轮廓优于细节」并用局部坐标保平移不变性），用**由粗到细点云作中间表示**（Dens3R + PEFT + 不确定性感知 DGCNN），以 InfoNCE 对比学习对齐点云与 CAD 序列嵌入，再让 VQ-Diffusion 生成结构化序列、解码为可直接用于商业软件的**标准 STEP 文件**。图像条件 CD 1.21×10⁻²、HF 2.2%、Seg Acc 97.2%（CADDreamer 1.36/2.4/96.1%）；无条件 MMD 0.958、COV 80.17% 全面领先；配套 CAD-220K 与 PrintCAD 数据集。

## 研究背景与动机
**领域现状与现有痛点**：
从单视图图像重建高质量 B-rep 是逆向工程的核心难题，难在三处：
1. **拓扑约束复杂**：B-rep 的面-边-点必须满足严格流形规则；
2. **操作序列冗长**：CAD 构造序列长且非结构化，直接建模不稳定；
3. **模态鸿沟**：2D 图像的视觉特征与 3D CAD 的符号操作序列之间距离巨大。

同时，已有序列 CAD 生成方法（SkexGen、HNC-CAD）要么用并行编码器限制垂直层级依赖，要么过度依赖绝对欧氏坐标——把局部几何与全局放置纠缠，违反平移不变性，阻碍可迁移的几何基元。Img2CADSeq 的目标是打通「单图 → 可编辑 STEP」这条工业可用的链路。

**核心问题与本文思路**：
如何用层次化、平移不变的 CAD 序列表示驯服长序列建模，并用几何中间表示 + 跨模态对齐弥合 2D 图像与符号化 CAD 序列之间的鸿沟，最终直接产出工业标准 STEP？


## 方法详解

### 整体框架（三模块）
1. **CAD 序列编码器**：三级层次码本；
2. **点云获取**：单图 → 由粗到细点云；
3. **Cloud-to-CAD 转换**：跨模态对齐 + VQ-Diffusion 生成 + STEP 解码。

### 关键设计
- **三级层次码本（核心）**：建模过程分解为 Extrude-Block（EB，全局语义）、Sketch-Patch（SP，拓扑布局）、Curve-Cluster（CC，局部几何）三层，用新排序机制与**局部坐标表示**替代 HNC-CAD 的绝对欧氏坐标（保平移不变性）。
  - EB 层：用 MLP 把构造参数（草图平面法向 n、原点 p、拉伸深度 h、布尔类型 b）编码为全局向量 e_eb∈ℝ⁵¹²；
  - SP 层：编码轮廓布局（形状类型 S、起点位置/角度）；
  - CC 层：编码局部曲线（线长 l、角度变化 Δθ、曲率 κ、位移 δx/δy 等）。
  遵循「轮廓优先于细节」的重要性排序，把长序列压缩进稳定离散潜在空间。

- **点云获取（由粗到细）**：改编 Dens3R 把单图提升为 3D 点云，对 Q/V 线性层做 PEFT（参数高效微调），用重建损失对齐 CAD 刚体几何先验，得到全局结构合理但边界噪声的粗点云；再用**不确定性感知 DGCNN**（4 层 EdgeConv 预测几何重要性分数）精修噪声边界、保住尖锐边缘。

- **跨模态对齐 + 生成**：CAD 序列用因果 Transformer 编码为 z_S，点云嵌入为 z_P，用 **InfoNCE** 对比学习把二者映射到共享流形（匹配对拉近、错配推远），最大化互信息；条件 z_P 注入 VQ-Diffusion 生成层次码本序列，解码为标准 STEP。损失 L = L_recon + L_vq + λ_cls·L_closure（闭包分类保证序列闭合有效）。

### 数据集
- **CAD-220K**：22 万 CAD 模型（大规模合成/训练）；
- **PrintCAD**：2000+ 真实 3D 打印组件图像，真实光照条件采集、与原始 CAD 真值配对，用于工业域适应验证。

## 实验关键数据

**图像条件重建（3D 几何 + 分割）**

| 方法 | CD↓ | HF↓ | Seg Acc↑ |
|---|---|---|---|
| TripoSR | 9.68 | 32.7 | 40.4% |
| HoLa | 1.82 | 3.3 | 90.6% |
| CADDreamer | 1.36 | 2.4 | 96.1% |
| Img2CAD | 1.37 | 3.0 | 86.3% |
| Wonder3D | 14.26 | 47.2 | 32.4% |
| **Ours** | **1.21** | **2.2** | **97.2%** |

**点云条件重建**

| 方法 | Acc Err↓ | Comp Err↓ | Precision↑ | Recall↑ |
|---|---|---|---|---|
| HoLa | 6.59 | 5.05 | 0.944 | 0.920 |
| HP+P2C | 12.27 | 49.50 | 0.832 | 0.708 |
| SED+P2C | 7.60 | 47.10 | 0.860 | 0.676 |
| **Ours** | **6.49** | **4.91** | **0.947** | **0.923** |

**无条件生成**

| 方法 | MMD↓ | Nov↑ | COV↑ | Uniq↑ | JSD↓ | IR↓ |
|---|---|---|---|---|---|---|
| SkexGen | 1.480 | 93.9% | 73.61% | 97.8% | 1.129 | 11.23 |
| HNC-CAD | 1.296 | 94.7% | 73.86% | 90.7% | 1.484 | 12.09 |
| DTGBrepGen | 1.083 | 98.8% | 74.29% | 95.8% | 1.284 | 9.57 |
| BrepDiff | 1.320 | 93.2% | 75.21% | 91.8% | 1.127 | 11.76 |
| HoLa | 1.069 | 92.7% | 78.87% | 93.3% | 1.109 | 17.32 |
| **Ours** | **0.958** | 97.2% | **80.17%** | 96.4% | **0.839** | 10.89 |

**消融（图像条件）**

| 配置 | CD(×10²)↓ | HF%↓ | Seg Acc%↑ |
|---|---|---|---|
| Model 1 | 1.65 | 14.8 | 91.5 |
| Model 4 | 2.45 | 5.1 | 93.8 |
| **Full Model** | **1.21** | **2.2** | **97.2** |

## 亮点与洞察
1. **「点云作桥」弥合模态鸿沟**：不强行让图像直接预测符号序列，而是先提 3D 点云（带 CAD 先验的 PEFT + 边界精修），再用对比学习对齐到 CAD 序列嵌入——这是 2D→符号 CAD 的实用中间表示。
2. **层次码本 + 局部坐标**：三级码本（EB/SP/CC）把长序列分层压缩，局部坐标保平移不变性，让几何基元可迁移——直接针对 HNC-CAD 的痛点改进。
3. **输出 STEP 而非网格**：整个管线的终点是可直接进商业 CAD 软件的标准 STEP，这才是「图生 CAD」区别于「图生 3D」的本质——评测里 Seg Acc 97.2%、HF 2.2% 也说明它真的在产出工程可用模型。
4. **真实数据集 PrintCAD**：2000+ 真实光照下的打印件图像 + 原始 CAD 配对，补上了合成数据到真实工业域的适应验证。

## 局限与展望
- 多阶段流水线（图像→点云→对齐→扩散→解码）复杂，误差可逐级传播；
- 依赖 Dens3R 的点云质量，极端遮挡或复杂材质的单图仍可能退化；
- 分层码本的长序列建模虽缓解但仍有复杂度上限；
- 论文有专门的局限性章节，未在本文中完全展开。

## 相关工作与启发
- **vs CADDreamer / Img2CAD（图生 CAD）**：Img2CADSeq 用层次码本 + 点云桥 + 对比对齐，CD 1.21 vs 1.36/1.37，Seg Acc 97.2% vs 96.1%/86.3%；
- **vs SkexGen / HNC-CAD（序列 CAD 生成）**：用局部坐标 + 三层码本替代绝对坐标与并行编码器，无条件 MMD 0.958、COV 80.17% 全面领先；
- **vs TripoSR / Wonder3D（通用图生 3D）**：输出参数化 STEP 而非网格，CAD 可用性完全不同（TripoSR CD 9.68、HF 32.7%）；
- **vs HoLa（图/点云条件 B-rep 生成）**：在图像与点云两种条件下 CD、HF 均更优。

## 与我的研究方向的关联

Img2CADSeq 直接命中 CAD 生成与编辑的上游入口：**从单张图像生成可编辑的标准 STEP**，而不是静态 mesh。它用三级层次码本（轮廓优先于细节）+ 点云桥 + 对比对齐 + VQ-Diffusion，把 2D 视觉转成符号化 CAD 操作序列，产出的模型可直接进商业 CAD 软件改参数——这正是「图生 CAD」区别于「图生 3D」的本质。配套的 CAD-220K 与真实打印件数据集 PrintCAD 补上了图像→CAD 的数据底座；其 Seg Acc 97.2%、HF 2.2% 说明语义分割准确率已接近实用，是做图像引导 CAD 建模与逆向编辑时值得对标的基线。

## 评分
8.5/10 — 图生 CAD 链路完整（层次码本 + 点云桥 + 对比对齐 + STEP 输出），评测全面、数据集贡献实在；局限在多阶段复杂度与单图歧义。

## 相关论文
- [DualBrep: 双场连续表示统一 B-rep 几何与拓扑](dualbrep_a_dual_field_continuous_representation_for_b_rep_modelling.md)
- [ParaCAD: 直接操作原生参数曲面的自回归 B-Rep 生成](autoregressive_b_rep_shape_generation_with_parametric_surfaces_paracad.md)
- [BrepForge: 分解式 B-rep 合成](brepforge_factorized_b_rep_synthesis_via_wireframe_composition_and.md)
- [Flatten the Complex: k-Cell 粒子联合 B-rep 生成](flatten_the_complex_joint_b_rep_generation_via_compositional_k_cell.md)
