---
title: >-
  [论文解读] DSO: 用仿真反馈对齐 3D 生成器以实现物理可靠性（DSO-v2 直接前身）
description: >-
  [ICCV 2025][Oxford VGG][DSO-v2 项目直接技术源头] 针对 Atlas3D/PhysComp 依赖可微分仿真做 test-time 优化（慢、不稳、局部最优）的问题，提出 Direct Simulation Optimization：用非可微分仿真器给生成物体打稳定性分数构建数据集，再用 DPO 或新目标 DRO（无需成对偏好）微调 3D 生成器，使其直接输出稳定物体，推理零额外成本、秒级生成。以 TRELLIS 为骨干：稳定率 85.1%→99.0%（DRO），倾倒角 14.14°→1.88°，且几何反降（CD 0.0485→0.0440，F-Score 73.12→76.17）；甚至无需 ground-truth 3D 即可自举改进。
tags:
  - "ICCV 2025"
  - "物理引导的3D生成与编辑"
  - "DSO"
  - "DPO"
  - "DRO"
  - "仿真反馈"
  - "物理对齐"
  - "TRELLIS"
  - "LoRA"
  - "Oxford VGG"
  - "DSO-v2前身"
---
# DSO: Aligning 3D Generators with Simulation Feedback for Physical Soundness

**会议**: ICCV 2025
**arXiv**: [2503.22677](https://arxiv.org/abs/2503.22677)
**项目页**: [ruiningli.com/dso](https://ruiningli.com/dso)
**领域**: 3D 生成对齐 / 物理可靠性 / DPO/DRO / 仿真反馈
**关键词**: DSO, Direct Simulation Optimization, DPO, DRO, direct reward optimization, self-supporting, TRELLIS, LoRA, rectified flow, 稳定性分数

> ⭐ **对我特别重要**：这是我 DSO-v2 项目（`root/private_data/tzy/dso-v2/`）的直接技术源头。论文里的 DSO = Direct Simulation Optimization，用仿真分数 + DPO/DRO 微调 3D 生成器做物理对齐；我的 DSO-v2 家具结构优化、结构强度 DPO 数据 pipeline 就是在把它从"站立稳定性"扩展到"FEA 结构强度"。务必精读。

## 一句话总结
牛津 VGG 提出 DSO（Direct Simulation Optimization）——**用非可微分仿真器的反馈来对齐 3D 生成器**：先让仿真器给物体打稳定性分数构建带标签数据集，再用 DPO 或作者新提出的 DRO（direct reward optimization，无需成对偏好）微调生成器，使其**直接输出稳定物体**，测试时无需任何仿真优化、秒级生成。以 TRELLIS 为骨干，完整集稳定率 85.1%→99.0%（DRO）、倾倒角 14.14°→1.88°，且几何质量不降反升（CD 0.0485→0.0440，F-Score 73.12→76.17）；还能在没有 ground-truth 3D 的情况下靠自生成反馈自举（self-improve）。

## 背景与动机
大多数 3D 生成器只优化美学质量，忽略实际应用所需的物理约束——尤其是**自支撑性**（self-supporting，重力下保持平衡）。Atlas3D、PhysComp 等先前工作用**可微分物理仿真**在测试时优化几何，但作者指出三条硬伤：
1. **慢**：每个样本都要跑仿真优化，无法秒级生成；
2. **不稳**：可微分仿真器（如 [26,52]）在数值稳定性与速度上不如非可微分仿真器（如 MuJoCo [53]、Isaac Gym [88]）；
3. **局部最优**：逐样本优化容易卡住。

即使最强的 image-to-3D 模型（TRELLIS、Hunyuan3D 2.0），对训练见过的物体也有 15% 失败率，新物体（闹钟、摩托）失败率更高。作者的思路来自 LLM 对齐文献：**与其逐样本在测试时修正，不如让生成器本身学会输出稳定物体**。

## 核心问题
如何利用**非可微分**仿真器的反馈，高效地对齐一个前馈 3D 生成器，使其直接产出物理稳定的物体，同时避免测试时优化的成本与不稳定性？

## 方法详解

### Direct Simulation Optimization（DSO）总体流程
1. **仿真打分**：用非可微分物理仿真器（MuJoCo / Isaac Gym）对 3D 物体做释放测试，输出**稳定性分数**（二值 stable / 或连续量如倾倒角）。
2. **构建数据集**：对生成器的输出打标签，形成 "image / noise → 3D 物体 + 稳定性分数" 的训练集。
3. **对齐微调**：用稳定性分数作为对齐度量，微调生成器：
   - **L_DPO**：Direct Preference Optimization——把稳定/不稳定输出组成偏好对（chosen = stable，rejected = unstable）；
   - **L_DRO（作者新提）**：Direct Reward Optimization——直接用奖励（稳定性分数）优化，**不需要成对偏好**，样本效率更高。
4. **推理零成本**：微调后是纯前馈生成器，秒级出结果，测试时不再跑任何仿真。

### 关键设计
- **非可微分仿真器即可**：这是 DSO 与 Atlas3D/PhysComp 的根本区别——仿真器只当"打分器"，不需要梯度，可以用更快更稳的 MuJoCo/Isaac Gym。
- **无需 ground-truth 3D**：生成器可对自己的输出收集仿真反馈，实现自举式 self-improve（消融实验验证了 Synth. 数据的影响）。
- **基于 rectified flow 的 3D 生成器**（TRELLIS）：t 采样 LogitNorm(1,1)。

### 训练配置（论文给出）

| 项目 | L_DRO | L_DPO |
|---|---|---|
| Optimizer | AdamW | AdamW |
| Learning rate | 5×10⁻⁶ | 5×10⁻⁶ |
| Warmup | 2,000 iterations（Linear） | 2,000 iterations（Linear） |
| Weight decay | 0.01 | 0.01 |
| Effective batch size | 48 | 48 |
| Training iterations | 4,000 | 8,000 |
| Precision | bf16 | bf16 |
| LoRA rank / α / dropout | 64 / 128 / 0 | 64 / 128 / 0 |
| Rectified flow t sampling | LogitNorm(1,1) | LogitNorm(1,1) |
| β (L_DPO) | — | 500 |

> 注：DRO 只需 4,000 步（DPO 要 8,000 步），一半训练量——无需偏好对的效率优势。

## 实验关键数据

### 主结果：完整评估集（65 objects）

| Method | % Stable ↑ (% Output ↑) | Rot. ↓ | CD ↓ | F-Score ↑ |
|---|---|---|---|---|
| TRELLIS [101] | 85.1 (100) | 14.14° | 0.0485 | 73.12 |
| Atlas3D [7] | 69.4 (95.4) | 32.86° | — | — |
| TRELLIS + DSO (w/ L_DPO) | 95.1 (100) | 5.42° | 0.0480 | 73.62 |
| **TRELLIS + DSO (w/ L_DRO)** | **99.0 (100)** | **1.88°** | **0.0440** | **76.17** |

> 三个维度同时改善：稳定率 +13.9pp、倾倒角缩小到 1/7.5、**几何质量反而更好**（CD ↓、F-Score ↑）。这打破"物理对齐必然牺牲视觉/几何"的固有权衡——因为它优化的是生成器分布，而非事后破坏几何。

### 困难子集（11 个原本不稳定的物体）

| Method | % Stable ↑ (% Output ↑) | Rot. ↓ | CD ↓ | F-Score ↑ |
|---|---|---|---|---|
| TRELLIS | 54.5 (100) | 39.18° | 0.0529 | 72.48 |
| TRELLIS + PhysComp [21] | 80.3 (**46.2**) | 18.14° | **0.0698** | **53.73** |
| TRELLIS + DSO (w/ L_DPO) | 82.6 (100) | 16.83° | 0.0509 | 73.07 |
| TRELLIS + DSO (w/ L_DRO) | **95.5 (100)** | **5.58°** | 0.0520 | **73.61** |

> PhysComp 虽然稳定率看似接近，但只有 46.2% 的物体能成功输出，且 CD/F-Score 大幅退化——test-time 优化确实会破坏几何；DSO 避免了这一点。

### 与 SFT / 合成数据消融

| Method | % Stable ↑ | Rot. ↓ | CD ↓ | F-Score ↑ |
|---|---|---|---|---|
| TRELLIS | 85.1 | 14.14° | 0.0485 | 73.12 |
| TRELLIS + SFT | 89.5 | 10.22° | 0.0440 | 76.17 |
| TRELLIS + DSO w/ L_DPO | 95.1 | 5.42° | 0.0480 | 73.62 |
| TRELLIS + DSO w/ L_DRO | **99.0** | **1.88°** | 0.0440 | 76.17 |

| 是否用合成数据 | Loss | % Stable ↑ | Rot. ↓ | CD ↓ | F-Score ↑ |
|---|---|---|---|---|---|
| ✓ | L_DPO | 93.5 | 6.92° | 0.0483 | 73.40 |
| ✗ | L_DPO | **95.1** | **5.42°** | 0.0480 | **73.62** |
| ✓ | L_DRO | 97.6 | 3.17° | 0.0455 | 76.05 |
| ✗ | L_DRO | **99.0** | **1.88°** | **0.0440** | **76.17** |

> 反直觉：**不用合成数据反而更好**——生成器 self-improvement 的自产反馈质量足够，且避免了合成分布带来的分布偏移。这正是"无 ground-truth 3D 也能自举"的证据。

### 跨仿真器鲁棒性（MuJoCo 扰动 / Isaac Gym）

| Method | MuJoCo w/o perturb | θ=0.01 | θ=0.02 | θ=0.04 | θ=0.08 | Isaac Gym |
|---|---|---|---|---|---|---|
| TRELLIS | 85.1 | 84.8 | 84.2 | 82.5 | 77.2 | 97.3 |
| Atlas3D | 69.4 | 70.3 | 70.2 | 66.3 | 61.8 | 88.7 |
| + DSO (DPO) | 95.1 | 94.8 | 94.1 | 92.6 | 88.0 | 99.3 |
| **+ DSO (DRO)** | **99.0** | **98.8** | **98.6** | **97.2** | **93.7** | **99.6** |

> 跨仿真器（MuJoCo ↔ Isaac Gym）同样成立，说明学的是物理属性而非对某个仿真器的过拟合。极端扰动 θ=0.08 仍保持 93.7%。

### 特定类别与新物体泛化

| Method | Alarm clock % Stable ↑ | Rot. ↓ | Motorcycle % Stable ↑ | Rot. ↓ |
|---|---|---|---|---|
| TRELLIS | 67.5 | 14.14° | 44.4 | 46.53° |
| + DSO | **85.0** | **5.58°** | **58.1** | **36.75°** |

> 对没见过的类别也有提升，但摩托这类难物体仍有 42% 不稳定——留下改进空间。

### 强制底部平坦基线对比

| Enforcing flat at height z | z=0.05 | DSO (Ours) | z=0.1 | z=0.15 | z=0.2 |
|---|---|---|---|---|---|
| % Stable | 94.2 | 90.5 | 93.2 | 95.8 | **99.0** |
| Chamfer Distance | **0.0502** | 0.0537 | 0.0591 | 0.0662 | 0.0440 |

## 亮点 / 我学到了什么
- **把"对齐"范式引入 3D 生成**：LLM 里的 RLHF/DPO 迁移到 3D 生成，用仿真器当 reward model——这是方法论的跨域迁移，也是我 DSO-v2 的直接灵感来源。
- **非可微分仿真器就够了**：仿真只做打分，不做梯度回传——解除了可微分仿真的性能与稳定性枷锁，可以用 MuJoCo/Isaac Gym 这类成熟快 simulator。
- **DRO > DPO 且更高效**：不需要成对偏好，只需奖励分数，训练步数减半（4k vs 8k）却效果更好（99.0 vs 95.1）——对数据构造成本是巨大节省。
- **视觉与物理可以兼得**：以往认为稳定性优化必然损伤几何，DSO 通过优化生成器分布反而让 CD/F-Score 改善——这是"治本"而非"治标"。
- **自举改进**：无需 ground-truth 3D，生成器自己采样、仿真器打分、再对齐自己——数据闭环极优雅。

## 局限与展望
- 只针对"站立稳定性"这一维度，不涉及材料强度、受力变形、可制造性。
- 稳定率 99% 是在特定评估分布（65 objects）上，困难类别（摩托等）仍明显不足。
- 依赖仿真器的打分质量，仿真与现实的 gap（sim-to-real）仍存在，虽然做了 3D 打印验证。
- DPO 仍需构造偏好对，β=500 等超参敏感；DRO 虽好但对奖励尺度可能敏感。

## 与相关工作的对比
- **vs Atlas3D / PhysComp**：两者是 test-time 可微分优化（慢、破坏几何）；DSO 是训练时对齐、推理零成本。
- **vs DPO 原始工作（LLM）**：DSO 把 preference 从文本偏好换成仿真稳定性分数，并进一步提出 DRO 免偏好对。
- **vs SFT**：SFT 89.5% 不如 DSO DRO 99.0%——奖励信号比监督标签更直接有效。
- **vs Circular DPO（后续）**：Circular-DPO 面向多阶段 3D 生成模型的对齐，DSO 是单阶段基础。

## 与我的研究方向的关联（DSO-v2 专项）
- **这就是 DSO-v2 的 v1**：我的项目名 DSO-v2 正来源于此。论文用仿真稳定性分数做 DPO/DRO 对齐，我用 FEA（fTetWild C3D4 + CalculiX）的结构强度指标做对齐——核心范式完全一致，只是 reward 从"站立稳定"换成"结构强度/最大位移/安全系数"。
- **DRO 直接可用**：我的结构强度 DPO 训练数据 pipeline 若需成对偏好（稳定/不稳定家具对），构造成本高；论文证明 DRO 用单个奖励分数即可且效果更好（99.0 vs 95.1），**建议我的 pipeline 优先实现 DRO 目标**。
- **非可微分求解器正当性**：我用 CalculiX（非可微）而非可微分 FEA，正好对应 DSO "仿真器只做打分"的设计——不需要替换求解器，只需把 .inp 求解结果解析成 reward 分数。
- **LoRA 配置可直接借鉴**：rank 64 / α 128 / lr 5e-6 / bfloat16 / batch 48 / DRO 4000 iters——是我对 TRELLIS 做结构对齐微调的现成起点。
- **自举改进对我极关键**：我的家具数据若有 ground-truth 3D 稀缺问题，可让生成器自采样家具、FEA 打分、自举微调，无需人工标注结构优劣。
- **几何不退化很重要**：我担心的"结构优化破坏家具外观"问题，DSO 给出了答案——对齐生成器分布而非事后改几何，CD/F-Score 反升。
- **评估要跨仿真器/跨扰动**：我应用多种载荷工况、多种网格分辨率验证结构对齐的鲁棒性，正如论文跨 MuJoCo/Isaac Gym 和扰动角测试。
- **fem_vertices_max=1500 的权衡**：DSO 的仿真器打分很快；我的 CalculiX 受网格规模约束，需在打分吞吐与精度间平衡——可参考 DSO 的分批数据构建策略。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 把 DPO/新 DRO 对齐引入 3D 生成，非可微仿真反馈 + 自举，范式级贡献
- 实验充分度: ⭐⭐⭐⭐⭐ 主结果/困难子集/SFT/合成数据/跨仿真器/扰动/3D打印，非常全面
- 写作质量: ⭐⭐⭐⭐⭐ ICCV 2025，问题定位清晰，消融完整
- 对我的价值: ⭐⭐⭐⭐⭐⭐ 我的 DSO-v2 项目直接前身，方法与配置可直接迁移，必读必复现

## 相关论文
- [\[NeurIPS 2024\] Atlas3D: Physically Constrained Self-Supporting Text-to-3D](../NEURIPS/atlas3d_physically_constrained_self_supporting_text_to_3d_for.md)
- [\[NeurIPS 2024\] Physically Compatible 3D Object Modeling](../NEURIPS/physically_compatible_3d_object_modeling_from_a_single_image.md)
- [\[NeurIPS 2023\] Direct Preference Optimization (DPO)](../NEURIPS/direct_preference_optimization_your_language_model_is_secretly_a.md)
- [\[CVPR 2026\] Circular-DPO: Aligning Multi-Stage 3D Generative Models](../CVPR/circular_dpo_aligning_multi_stage_3d_generative_models_via_preference.md)
- [\[CVPR 2025\] TRELLIS: Structured 3D Latents](../CVPR/structured_3d_latents_for_scalable_and_versatile_3d_generation_trellis.md)
