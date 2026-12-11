---
title: >-
  [论文解读] CADFusion: Text-to-CAD Generation Through Infusing Visual Feedback in LLMs
description: >-
  [ICML 2025][微软][文本到CAD+视觉反馈] 针对 CAD 的多模态性（参数序列+渲染视觉）与 many-to-one 渲染特性，提出 CADFusion——以 LLM 为骨干交替进行序列学习(SL)与视觉反馈(VF)两阶段：SL 用真值参数序列训练保证逻辑连贯，VF 奖励渲染后视觉更受偏好的序列、惩罚差的，让 LLM 学会视觉评价，兼顾两种信号提升 Text-to-CAD。
tags:
  - "ICML 2025"
  - "物理引导的3D生成与编辑"
  - "微软"
  - "Text-to-CAD"
  - "视觉反馈"
  - "强化学习"
  - "多模态"
  - "CADFusion"
---
# Text-to-CAD Generation Through Infusing Visual Feedback in Large Language Models (CADFusion)

**会议**: ICML 2025
**arXiv**: [2501.19054](https://arxiv.org/abs/2501.19054)
**代码**: [microsoft/CADFusion](https://github.com/microsoft/CADFusion)
**领域**: Text-to-CAD / 视觉反馈学习
**关键词**: Text-to-CAD, 视觉反馈, 序列学习, 强化学习, 多模态, many-to-one, LLM

## 一句话总结
微软提出 CADFusion——针对 CAD 固有的多模态性（参数序列 + 渲染视觉）和 many-to-one 渲染特性（不同参数序列可渲染成相同视觉），以 LLM 为骨干交替训练：序列学习（SL）阶段用真值参数序列训练保证逻辑连贯，视觉反馈（VF）阶段奖励渲染后视觉受偏好的序列、惩罚差的，让 LLM 学会"视觉上好不好"，两种信号交替平衡学习，提升 Text-to-CAD 质量。

## 背景与动机
CAD 模型天生多模态：参数序列（精确编辑/制造）+ 渲染视觉对象（实际使用）。且渲染是 many-to-one——不同参数序列能产生相同视觉对象。已有 Text-to-CAD 只用真值参数序列作监督（sequential signal），忽略了视觉信号。作者认为序列信号和视觉信号对训练都关键：序列保证逻辑正确，视觉保证"看起来对/可用"。

## 核心问题
如何同时利用序列信号（参数序列监督）和视觉信号（渲染质量反馈）训练 Text-to-CAD，兼顾逻辑连贯性与视觉偏好？

## 方法详解

### 整体框架
以 LLM 为骨干，两阶段交替训练：序列学习（SL）↔ 视觉反馈（VF）。

### 关键设计
1. **序列学习阶段（SL）**：用真值参数序列训练 LLM，使其生成逻辑连贯的参数序列（线/弧/圆→草图→拉伸）。
2. **视觉反馈阶段（VF）**：对生成的参数序列渲染成视觉对象，奖励渲染结果视觉上受偏好的序列、惩罚视觉差的——让 LLM 学会渲染对象如何被感知/评价。本质是引入视觉偏好的强化学习信号。
3. **交替训练**：SL 与 VF 在整个训练中交替，保证平衡学习、保留两种信号的好处（避免只优化一个而丢失另一个）。
4. **针对 many-to-one**：视觉反馈正好弥补纯序列监督的不足——多个等价视觉的参数序列都可被正向激励。

### 训练策略
SL（监督学习，真值序列）+ VF（奖励/惩罚，视觉偏好）交替。

## 实验关键数据

| 阶段 | 信号 | 作用 |
|---|---|---|
| SL | 真值参数序列 | 逻辑连贯性 |
| VF | 渲染视觉偏好（奖励/惩罚） | 视觉质量/可用性 |

定量与定性实验均显示性能提升（原文）。

### 要点
- 视觉反馈弥补了纯序列监督忽略的视觉维度。
- 交替训练平衡两种信号，避免灾难性遗忘。

## 亮点 / 我学到了什么
- **视觉反馈作为 RL 信号**：把"渲染后好不好看/好不好用"作为奖励，让 LLM 学视觉偏好——这与我做结构强度 DPO 的思路**几乎同构**（用 FEA 结果作奖励/偏好信号）。
- **many-to-one 洞察**：认识到参数序列→视觉是多对一，因此纯序列监督会过度约束；视觉信号允许等价解——对生成建模很重要。
- **交替训练防偏废**：SL/VF 交替而非分阶段固定，保证两种能力都保留。
- **可验证的偏好信号**：渲染是可执行验证的，反馈信号客观——这是 RL/DPO 能work的关键。

## 局限与展望
- 视觉偏好奖励模型的质量影响 VF 效果。
- 渲染过程的计算开销。
- 视觉好 ≠ 工程可行（尺寸精度、可制造性）仍需序列约束。

## 与相关工作的对比
- **vs Text2CAD/CAD-Llama**：那些只用序列监督，CADFusion 额外引入视觉反馈。
- **vs 纯 RL 生成**：CADFusion 用 SL 保证逻辑连贯，避免纯 RL 的不稳定。
- 与结构 DPO 工作同属"用可验证反馈信号优化生成"范式。

## 与我的研究方向的关联
- **高度相关**：CADFusion 的 SL+VF 交替训练，与我用 FEA 结构强度作反馈做 DPO 的思路直接呼应——只是它用视觉偏好、我用结构性能偏好。
- "渲染可验证反馈"→"FEA 可验证反馈"的迁移非常自然：把"渲染好不好看"换成"结构强不强"。
- many-to-one 洞察提醒我：多个设计方案可有相同结构性能，DPO 应关注性能等价类。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 视觉反馈注入 Text-to-CAD，交替训练
- 实验充分度: ⭐⭐⭐⭐ 定量定性验证
- 写作质量: ⭐⭐⭐⭐ ICML 标准
- 对我的价值: ⭐⭐⭐⭐⭐ VF 范式与我的结构反馈 DPO 直接同构

## 相关论文
- [\[ICML 2025\] CAD-Editor: A Locate-then-Infill Framework for Text-Based CAD Editing](cad_editor_a_locate_then_infill_framework_with_automated_training_data.md)
- [\[ICLR 2025\] FlexCAD: Unified and Versatile Controllable CAD Generation](../ICLR/flexcad_unified_and_versatile_controllable_cad_generation_with_fine.md)
