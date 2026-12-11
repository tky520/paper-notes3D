---
title: >-
  [论文解读] Circular-DPO: 用偏好反馈闭环对齐多阶段 3D 生成模型
description: >-
  [CVPR 2026][浙大/阿里等][多阶段3D对齐] 针对多阶段 3D 生成（如 TRELLIS 稀疏结构→细节的 flow 两阶段）中"不可微操作阻断偏好信号回传到早期结构阶段、分阶段独立对齐又导致纹理-几何不一致"的问题，提出 Circular-DPO：先对最终 3D 资产做 DPO，再采样解码优化后模型构造新偏好对，用新对训练前一阶段，形成跨越不可微鸿沟的反馈闭环；并用质量感知加权提升对噪声数据的鲁棒性。TRELLIS 上 ImageReward -0.4596→-0.3146、R3D -0.7137→-0.5607、CLIP 0.3183→0.3290，全面优于单阶段 DPO。
tags:
  - "CVPR 2026"
  - "物理引导的3D生成与编辑"
  - "Circular-DPO"
  - "多阶段生成对齐"
  - "TRELLIS"
  - "偏好反馈闭环"
  - "不可微鸿沟"
  - "质量感知加权"
  - "浙江大学"
---
# Circular-DPO: Aligning Multi-Stage 3D Generative Models via Preference Feedback Loop

**会议**: CVPR 2026（Open Access）
**作者**: Zejian Li, Jirui Ma, Han Xu 等（浙江大学 / 江南大学 / 武汉大学 / Princeton AI Lab / 阿里巴巴 / SUTD）
**领域**: 3D 生成对齐 / 偏好优化 / 多阶段模型
**关键词**: Circular-DPO, multi-stage generation, non-differentiable gap, preference feedback loop, TRELLIS, quality-aware weighting, texture-geometry consistency

## 一句话总结
Circular-DPO 解决多阶段 3D 生成对齐的核心难题：像 TRELLIS 这样的两阶段流程（先生成稀疏结构、再填细节，各对应独立 flow 模型）**阶段间有不可微操作**，导致施加在最终资产的偏好信号无法回传到早期结构阶段，而简单分阶段独立 DPO 又会造成纹理-几何不一致。作者构建**偏好反馈闭环**：先对最终 3D 做 DPO → 采样解码优化模型的输出构造**新偏好对** → 用新对训练前一阶段 → 跨过不可微鸿沟；再加**质量感知加权**优先可靠偏好对。TRELLIS 上 ImageReward -0.4596→-0.3146、R3D -0.7137→-0.5607、CLIP 0.3183→0.3290，全面领先单阶段 DPO。

## 背景与动机
多阶段生成模型（结构阶段 + 纹理/细节阶段）在 3D 内容创作中表现优异，但输出常与人类审美/功能偏好不符。应用 DPO 对齐的关键瓶颈：**阶段间的不可微操作**——最终细节资产的偏好信号无法反向传播到关键的早期结构阶段。结果：只能在最终输出上做 DPO，管不到稀疏结构生成阶段；而如果简单对每个阶段独立做 DPO，又会产生**纹理-几何不一致**（结构阶段与细节阶段各自朝不同偏好优化）。作者的设问：如何在不要求可微的前提下，让偏好信号"流动"到所有阶段？

## 核心问题
如何跨越多阶段 3D 生成的不可微鸿沟，实现端到端的偏好对齐，同时保持阶段间（几何-纹理）的一致性？

## 方法详解

### Circular-DPO 反馈闭环（图 1）
1. **对最终阶段做 DPO**：先用偏好数据优化最后的细节生成阶段，得到优化后的模型；
2. **构造新偏好对**：从优化后模型采样并解码 3D 资产，形成新的偏好对；
3. **训练前一阶段**：用这些新偏好对训练更早的结构生成阶段——**用后阶段的优化结果作为前阶段的监督**；
4. **循环**：形成 preference feedback loop，信号逐阶段回传，跨过不可微鸿沟。

### 关键设计
- **不依赖梯度跨阶段**：通过"重新采样构造偏好对"的方式传递信号，绕开不可微操作——这是核心创新；
- **质量感知加权**：对偏好对按质量加权，优先使用可靠样本，提升对噪声偏好数据的鲁棒性；
- **整体多阶段优化**：避免分阶段独立对齐导致的纹理-几何不一致。

## 实验关键数据

### 主结果（TRELLIS / MVDream 等，ImageReward↑ / HPSv2↑ / R3D↑ / CLIP↑）

| Evaluation | IR ↑ | Hpsv2 ↑ | R3D ↑ | CLIP ↑ |
|---|---|---|---|---|
| Ln3diff | -1.9339 | 0.1368 | -2.4822 | 0.2831 |
| GaussianCube | -1.1711 | 0.1650 | -1.6606 | 0.3130 |
| Hunyuan3D | -0.8648 | 0.1864 | -0.6188 | 0.3241 |
| **TRELLIS** | -0.4596 | 0.1991 | -0.7137 | 0.3183 |
| **OURS-TRELLIS** | **-0.3146** | **0.2024** | **-0.5607** | **0.3290** |
| LGM | -0.9062 | 0.1690 | -0.9028 | 0.3253 |
| MVDream | -0.3948 | 0.2013 | -0.4292 | 0.3231 |
| DreamReward | -0.1930 | 0.1985 | 0.2733 | 0.3182 |
| DreamDPO | -0.3774 | 0.2013 | -0.1767 | 0.3234 |
| **OURS-MVDream** | **-0.3747** | **0.2030** | **-0.1047** | **0.3265** |

> 在两个骨干（TRELLIS、MVDream）上，Circular-DPO 都让 IR/Hpsv2/R3D/CLIP 全面提升——对所有指标无害。

### 消融（证明反馈闭环的必要性）

| 设定 | IR ↑ | Hpsv2 ↑ | R3D ↑ | CLIP ↑ |
|---|---|---|---|---|
| **(a) Ours（完整）** | **-0.3146** | **0.2024** | **-0.5607** | **0.3290** |
| (b) w/o-bridge（无桥接） | -0.3663 | 0.2010 | -0.5969 | 0.3264 |
| (c) dpo-only s1（仅阶段1 DPO） | -0.3748 | 0.2010 | -0.6338 | 0.3206 |
| (d) dpo-only s2（仅阶段2 DPO） | -0.5512 | 0.1964 | -0.7112 | 0.3163 |
| (e) only s1 | -0.4187 | 0.1997 | -0.6912 | 0.3191 |
| (f) only s2 | -0.4410 | 0.2007 | -0.6770 | 0.3145 |
| (g) w/o-w1（无质量加权1） | -0.3246 | 0.2009 | -0.6199 | 0.3286 |
| (h) w/o-w2（无质量加权2） | -0.4908 | 0.1969 | -0.6661 | 0.3230 |
| (i) TRELLIS baseline | -0.4596 | 0.1991 | -0.7137 | 0.3183 |

> 去掉桥接（b）、只做单阶段 DPO（c/d）、去掉质量加权（g/h）都会退化——完整闭环 + 加权缺一不可。尤其 (h) w/o-w2 退化明显，说明质量加权对噪声鲁棒性贡献大。

## 亮点 / 我学到了什么
- **用数据而非梯度跨越不可微鸿沟**：这是处理不可微系统的通用巧思——当梯度走不通时，用"后阶段输出构造前阶段训练数据"实现信号传递。
- **闭环自举**：优化后的模型自己产出新的偏好对来训练前阶段——与 DSO 的 self-improve、GIFT 的 bootstrap 是同一哲学。
- **一致性保持**：整体优化避免了分阶段独立对齐的纹理-几何失配——多阶段系统的对齐必须考虑阶段耦合。
- **噪声鲁棒性**：质量感知加权是实用的工程细节，偏好数据（尤其自动生成）噪声大，加权是必需。

## 局限与展望
- 闭环需多轮采样-训练，计算成本高于单阶段 DPO。
- 质量加权的设计细节对结果敏感。
- 只在 TRELLIS/MVDream 上验证，泛化待查。

## 与相关工作的对比
- **vs 单阶段 DPO（DreamDPO 等）**：Circular-DPO 能对齐到早期结构阶段，全指标更优。
- **vs 分阶段独立 DPO**：避免纹理-几何不一致。
- **vs DSO**：DSO 用仿真分数直接对齐单阶段生成器（DPO/DRO）；Circular-DPO 处理多阶段不可微问题——我的 TRELLIS 恰是两阶段，若做结构对齐必须面对这个问题。

## 与我的研究方向的关联（DSO-v2 专项）
- **TRELLIS 是两阶段，我的结构对齐必须处理不可微鸿沟**：DSO 直接在 TRELLIS 上做 DPO 时其实回避了"结构阶段"问题（对齐的是最终细节）；我若想让结构稳定性真正进入**稀疏结构阶段**（而非只改纹理细节），Circular-DPO 的反馈闭环正是我需要的方案。
- **结构偏好传递到结构阶段**：我的 FEA 强度分数应作用于 TRELLIS 的第一阶段（sparse structure），否则只优化第二阶段无法改变家具的承重骨架——Circular-DPO 提供了把最终奖励信号回传到结构阶段的方法。
- **质量加权 ↔ FEA 分数可靠性**：我的 FEA 打分（尤其代理模型）有噪声，Circular-DPO 的质量感知加权可直接用于降低低可信度结构偏好样本的权重。
- **与 DRO 的结合**：Circular-DPO 用 DPO（偏好对）；若我的 FEA 给连续强度分数，可尝试把它扩展为 Circular-DRO（闭环 + 单分数），结合两者优势——这是潜在的研究增量。
- **闭环自举 ↔ 我的数据 pipeline**：生成器自采样家具 → FEA 打分 → 构造偏好 → 训练结构阶段 → 再采样……这个循环与 Circular-DPO 完全同构，是我 DSO-v2 scale up 的路线。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 反馈闭环跨越不可微鸿沟，多阶段 3D 对齐首创
- 实验充分度: ⭐⭐⭐⭐ 多骨干 + 完整消融 + 四指标
- 写作质量: ⭐⭐⭐⭐ CVPR 2026，问题定位精准
- 对我的价值: ⭐⭐⭐⭐⭐⭐ TRELLIS 两阶段结构对齐的直接方案，DSO-v2 关键参考

## 相关论文
- [\[NeurIPS 2023\] Direct Preference Optimization (DPO)](../NEURIPS/direct_preference_optimization_your_language_model_is_secretly_a.md)
- [\[ICCV 2025\] DSO: Aligning 3D Generators（单阶段对齐）](../ICCV/dso_aligning_3d_generators_with_simulation_feedback_for_physical.md)
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents（两阶段生成）](structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
- [\[ICML 2026\] GIFT: Geometric Feedback Bootstrap](../ICML/gift_bootstrapping_image_to_cad_program_synthesis_via_geometric_feedback.md)
