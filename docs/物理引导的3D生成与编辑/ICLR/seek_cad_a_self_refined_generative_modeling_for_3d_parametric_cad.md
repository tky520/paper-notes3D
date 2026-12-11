---
title: >-
  [论文解读] Seek-CAD: 基于 DeepSeek 本地推理的自精化参数化 CAD 生成
description: >-
  [ICLR 2026][训练自由][复旦大学] 首个用本地部署 DeepSeek-R1-32B-Q4 做 CAD 参数化生成的 training-free 框架：结合视觉反馈与 CoT 自精化——把初始 CAD 渲染成逐步透视图，VLM 结合 DeepSeek-R1 的 CoT 评估，反馈回 R1 迭代修正；提出 SSR(Sketch-Sketch特征-Refinement)三元范式数据集。CD 0.1811、IoGT 0.8095、G-Score 4.06，超 3D-PreMise/CADCodeVerify。
tags:
  - "ICLR 2026"
  - "物理引导的3D生成与编辑"
  - "DeepSeek-R1"
  - "训练自由"
  - "自精化"
  - "CoT"
  - "视觉反馈"
  - "SSR数据集"
  - "复旦大学"
---
# Seek-CAD: A Self-Refined Generative Modeling for 3D Parametric CAD Using Local Inference via DeepSeek

**会议**: ICLR 2026
**arXiv**: [2505.17702](https://arxiv.org/abs/2505.17702)
**代码**: 论文摘要未给出
**领域**: CAD 生成 / 训练自由 / 推理时自纠错
**关键词**: Seek-CAD, DeepSeek-R1, training-free, 自精化, CoT, 视觉反馈, RAG, SSR 数据集, 本地推理

## 一句话总结
复旦大学团队提出 Seek-CAD——首个用本地部署的 DeepSeek-R1-32B-Q4 做 CAD 参数化模型生成的 training-free 框架：不像微调方法，也不像依赖 GPT-4o 的训练自由方法（缺少 CoT 机制），它把 R1 的推理链引入 CAD 生成，并设计**视觉 + CoT 双重反馈的自精化闭环**——把初始 CAD 渲染成逐步透视图序列，VLM 结合 R1 生成的 CoT 评估模型，再把反馈回灌 R1 进行下一轮修正；同时提出基于 SSR（Sketch, Sketch-based feature, Refinements）三元设计范式的新数据集。CD 0.1811、IoGT 0.8095、G-Score 4.06，全面超越 3D-PreMise 与 CADCodeVerify。

## 背景与动机
CAD 参数化模型（设计历史）编码了 3D 模型的设计逻辑，其命令/参数序列可被快速编辑修改，但手工构建耗时，制约工业自动化。LLM 生成 CAD 有两条路：
- **微调方法**：需大量数据与算力，灵活性差；
- **训练自由（training-free）方法**：直接用强 LLM（如 GPT-4o），灵活高效，但**缺少利用 CoT 的机制**，限制了在需要复杂推理的 CAD 任务上的潜力。

DeepSeek-R1 的出现带来了强的推理（CoT）能力。Seek-CAD 想回答：能否用本地部署的 R1、不训练不微调，靠推理 + 自纠错做出高质量 CAD 生成？

## 核心问题
如何在 training-free 设置下，利用 LLM 的 CoT 推理能力生成高质量 CAD 参数化模型？如何设计反馈机制，让模型能"看图自查 + 迭代改进"，而不依赖一次性生成？

## 方法详解

### 整体框架
Seek-CAD 以本地部署的 DeepSeek-R1-32B-Q4 为骨干，配合 RAG（从本地 CAD 代码库检索）与自精化闭环：
1. R1 基于文本 + RAG 检索生成初始 CAD 参数化模型（CadQuery 代码）；
2. 把初始模型**渲染成逐步透视图序列**（step-wise perspective images）；
3. VLM 结合 R1 生成的对应 CoT，评估渲染结果并给出反馈；
4. 反馈回灌 R1，驱动下一轮修正，循环迭代。

### 关键设计
1. **本地 DeepSeek-R1 + training-free**：不训练、不微调，直接用本地 R1-32B-Q4 做骨干，兼顾数据隐私与部署灵活性，并首次把 R1 的 CoT 引入 CAD。
2. **视觉 + CoT 双重反馈自精化**：这是核心创新——不只看代码，而是把 CAD 渲染成多步透视图让 VLM"看图"，同时保留 R1 的推理链，两者结合形成更可靠的评估反馈。
3. **RAG 增强**：用检索增强从本地 CAD 代码库获取参考，弥补 training-free 缺乏领域知识的问题。
4. **SSR 数据集**：提出基于 SSR（Sketch 草图 / Sketch-based feature 基于草图的特征 / Refinements 精化）三元设计范式的新数据集，涵盖广泛 CAD 命令，贴合工业应用，且适合 LLM 生成。

### 训练/推理策略
完全 training-free；通过多轮 refine round 迭代改进（实验显示 refine round 0→1 提升明显，2 轮后趋于饱和甚至 Pass@2 下降）。

## 实验关键数据

**自精化轮次影响**

| Refine Round | Pass@2↑ | CD↓ | HD↓ | IoGT↑ | G-Score↑ |
|---|---|---|---|---|---|
| 0 | 0.77 | 0.2275 | 0.6194 | 0.6183 | 3.1401 |
| 1 | 0.72 | 0.1979 | 0.5566 | 0.7226 | 3.5185 |
| 2 | 0.55 | 0.1966 | 0.5548 | 0.7347 | 3.5314 |

> 几何质量（CD/HD/IoGT/G-Score）随精化持续提升，但 Pass@2 下降——说明精化让结果更"收敛"于更优但更集中的解。

**消融（不同配置 A–H，节选）**

| 配置 | Pass@1↑ | CD↓ | IoGT↑ | G-Score↑ |
|---|---|---|---|---|
| B | 0.44 | 0.2295 | 0.6287 | 3.5896 |
| D | 0.67 | 0.1961 | 0.7036 | 3.7761 |
| **H（完整）** | **0.68** | **0.1923** | **0.7451** | **3.8409** |

**反馈有效性（Helpful/Useless）**

| Helpful (Yes) | Useless (Unsure) |
|---|---|
| 67/374 → 88.2% | 59 → 11.8% |

> 反馈中 88.2% 是有帮助的，验证了视觉+CoT 反馈的质量。

**与基线对比（最终）**

| 方法 | CD↓ | HD↓ | IoGT↑ | G-Score↑ | Novel↑ |
|---|---|---|---|---|---|
| 3D-PreMise | 0.2079 | 0.5823 | 0.7375 | 3.3192 | 48.89% |
| CADCodeVerify | 0.2035 | 0.5745 | 0.7531 | 3.6452 | 51.18% |
| **Seek-CAD** | **0.1811** | **0.5231** | **0.8095** | **4.0604** | 54.78% |

**生成长度与质量关系**：短序列 [0,30] 的 CD 0.1898/G-Score 3.93 优于长序列 [71,∞) 的 CD 0.2093/G-Score 3.11，但 Novelty 随长度上升（56%→69%）——质量与多样性权衡。

### 要点
- 全面超基线：CD 0.1811 vs 3D-PreMise 0.2079，IoGT 0.8095 vs 0.7375，G-Score 4.06 vs 3.32。
- 自精化有效：refine 1 轮 IoGT 从 0.6183 → 0.7226（+10 点），G-Score 3.14→3.52。
- 反馈质量高：88.2% 的反馈被判为 Helpful，说明 VLM+CoT 评估可靠。
- 训练自由：无需微调即达此效果，部署灵活性与数据效率优势明显。

## 亮点 / 我学到了什么
- **training-free + CoT 的可行性证明**：证明本地强推理模型（R1）无需微调就能做专业 CAD 生成，且推理链（CoT）是关键——这为"没有大域名训练数据也能做领域生成"提供了路径。
- **"渲染成图让 VLM 看"的多模态自纠错**：把抽象的代码/参数变成可视化图像再评估，是一种通用且有效的自我检查策略——模型"看"自己的输出往往比"读"代码更容易发现几何错误。
- **视觉 + CoT 双通道反馈**：不只是渲染图，还保留 CoT 推理链，两种信号互补，反馈 88.2% helpful——多模态反馈设计值得借鉴。
- **SSR 范式的结构化数据设计**：把 CAD 命令组织成 Sketch→Sketch 特征→Refinement 的三元结构，贴合工业设计流程，也便于 LLM 分阶段生成。

## 局限与展望
- Pass@2 随精化轮次下降（0.77→0.55），说明精化提升质量但牺牲多样性/通过的样本数，需要权衡。
- 依赖本地部署 32B 模型（Q4 量化），推理成本与延迟仍高，难以实时交互。
- 反馈有效性 88.2% 意味着仍有约 12% 无用反馈，VLM 评估的可靠性有提升空间。
- 长序列生成质量下降，复杂模型的生成能力受限。

## 与相关工作的对比
- **vs 3D-PreMise / CADCodeVerify**：均为 training-free 或验证类方法，Seek-CAD 的 CD/IoGT/G-Score 全面领先。
- **vs GPT-4o 类 training-free**：引入 CoT + 自精化，弥补了纯 GPT 方法缺推理机制的短板。
- **vs 微调方法（CAD-LLaMA 等）**：无需训练数据/算力，灵活性更高，但绝对指标可能仍略逊于专用微调模型。
- **vs LAM（同为 agent 自纠错）**：LAM 靠多模型分工 + Checker，Seek-CAD 靠单 R1 + 视觉/CoT 反馈，是无训练路线的代表。

## 与我的研究方向的关联
- **training-free 路线对数据稀缺场景有价值**：我在 DSO-v2 家具数据上若面临标注瓶颈，Seek-CAD 的"强推理模型 + RAG + 自纠错"提供了一个不依赖大规模微调的备选方案。
- **渲染→视觉反馈闭环 → 结构自检查**：我可以把家具 CAD 渲染成多视图，让 VLM 结合结构常识检查（腿是否等长、是否稳定），再把反馈回灌生成模型——这与我关注的"生成→仿真→反馈"闭环一致。
- **SSR 范式对接家具设计阶段**：家具设计同样是"草图轮廓→拉伸成体→精修（倒角/开孔）"，SSR 三元范式可直接映射到家具建模流程。
- **本地部署 R1 的隐私/可控性**：我的研究数据涉及个人文件（D 盘 study2），本地推理避免数据外传，符合数据敏感性要求。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个 DeepSeek-R1 training-free CAD 生成 + 视觉/CoT 双反馈自精化
- 实验充分度: ⭐⭐⭐⭐ 多轮精化 + 消融 A-H + 反馈有效性 + 基线对比
- 写作质量: ⭐⭐⭐⭐ ICLR 标准，反馈机制阐述清晰
- 对我的价值: ⭐⭐⭐⭐ training-free + 视觉反馈闭环 + 数据稀缺应对，契合我的研究约束

## 相关论文
- [\[CVPR 2026\] LAM: Language Articulated Object Modelers](../CVPR/lam_language_articulated_object_modelers.md)
- [\[ICLR 2026\] CAD-Tokenizer: Modality-Specific Tokenization](cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)
- [\[ICML 2026\] GIFT: Bootstrapping Image-to-CAD via Geometric Feedback](../ICML/gift_bootstrapping_image_to_cad_program_synthesis_via_geometric_feedback.md)
- [\[CVPR 2026\] CAD-Refiner: Unified Framework for CAD Generation and Editing](../CVPR/cad_refiner_a_unified_framework_for_cad_generation_and_iterative_editing.md)
