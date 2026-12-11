---
title: >-
  [论文解读] Large Language Models for Computer-Aided Design: A Survey
description: >-
  [ACM CSUR 2026][LLM+CAD][综述] 首篇系统梳理 LLM 与 CAD 交叉的综述，归纳六大应用方向（数据生成/CAD代码生成/参数化CAD生成/图像生成/模型评估/文本生成），覆盖 27 篇代码生成、20 篇参数化生成工作，并给出数据集、评估与工业落地全景。
tags:
  - "arXiv 2025"
  - "物理引导的3D生成与编辑"
  - "ACM Computing Surveys 2026"
  - "大语言模型"
  - "CAD"
  - "综述"
  - "CAD代码生成"
  - "参数化CAD"
  - "VLM"
---
# Large Language Models for Computer-Aided Design: A Survey

**会议**: ACM Computing Surveys 2026（58卷9期，Article 225）
**arXiv**: [ arXiv 链接见原文](https://github.com/lichengzhanguom/LLMs-CAD-Survey-Taxonomy)
**代码**: [LLMs-CAD-Survey-Taxonomy](https://github.com/lichengzhanguom/LLMs-CAD-Survey-Taxonomy)
**领域**: CAD / 大语言模型
**关键词**: LLM, CAD, CAD代码生成, 参数化CAD, VLM, 文本驱动设计

## 一句话总结
首篇系统梳理 LLM 与 CAD 交叉的综述，在介绍 CAD 工业价值与 LLM 基础（token/上下文/decoder-only Transformer/微调/对齐/prompting）后，归纳出六大应用方向并做分类统计，配套 CAD 评估方法、数据集、工业领域映射与未来方向，是我所在方向（可编辑 CAD 生成）的核心参考地图。

## 背景与动机
LLM（ChatGPT、DeepSeek 等）在各领域快速渗透，CAD 是工业设计与 3D 建模的行业标准和基石（建筑、汽车、制造、3D打印），现代设计复杂度不断提升，LLM 有潜力大幅自动化和简化 CAD 工作流。但截至成稿，**没有任何综述系统梳理过 LLM×CAD 的交叉**——本文填补这一空白。作者来自墨尔本大学与南洋理工，发表于 ACM CSUR。

## 核心问题
如何为"LLM 赋能 CAD"建立一个清晰的知识体系：涵盖 CAD 的工业意义、LLM 基础、LLM 在 CAD 中的应用分类、CAD 评估方法、数据模态与模型使用趋势、数据集来源、工业落地领域，以及未来方向？

## 方法详解（综述，此节梳理其核心 Taxonomy）

### 整体框架
九大章节：Introduction → CAD in Industry → Foundations of LLMs → Mainstream LLMs（闭源GPT/PaLM/Gemini + 开源LLaMA/DeepSeek）→ **Applications（核心）** → CAD Evaluation → Analysis and Discussion → Future Directions → Conclusion。

### 关键设计：六大应用方向（本文核心贡献）
1. **数据生成（Data Generation, 14篇）**：用 LLM 合成/增强 CAD 训练数据。
2. **CAD 代码生成（27篇，最多）**：把 prompt（可选图像）输入 VLM/LLM 生成 CAD 代码（如 CadQuery/FreeCAD 脚本），执行→若不合法则迭代修正→与 GT 计算相似度，低于阈值则继续优化。代表 CAD-GPT、CAD-Llama、CAD-Coder。
3. **参数化 CAD 生成（20篇）**：prompt + 可选图像（冻结图像编码器提特征）→ 可训练 VLM/LLM → 生成参数化数据 → 解析成 3D CAD 模型。代表 FlexCAD、GeoCAD。
4. **图像生成（1篇）**：LLM 驱动的设计图/渲染图生成。
5. **模型评估（Model Evaluation）**：用 LLM 当评委，评估生成 CAD 的质量、语义合理性。
6. **文本生成（Text Generation）**：CAD 程序的语义注释、文档生成（如 CADTalk）。

### 关键设计：CAD 评估
系统梳理 CAD 评估方法——代码可执行率、Chamfer/IoU、参数准确性、语义一致性、F1（如 CAD-F1/IR-F1），并指出评估不一致（Evaluation Inconsistency）是开放挑战之一。

## 实验关键数据

综述的"数据"是其统计与对比表：

| 应用方向 | 工作数量 |
|---|---|
| Data Generation | 14 |
| **CAD Code Generation** | **27** |
| Parametric CAD Generation | 20 |
| Image Generation | 1 |

-mainstream LLM 对比（Table 1/2，节选）：

| 模型 | 参数量 | Tokens | 年份 | 特点 |
|---|---|---|---|---|
| GPT-4o | 200B | — | 2024 | 全模态（文/图/音/视频） |
| LLaMA-3 | 70B | 15T | 2024 | 长上下文、推理增强 |
| LLaMA-4 | 109B | 40T | 2025 | 千万级上下文、多模态+MoE |
| DeepSeek-V3 | 671B | 14.8T | 2024 | 旗舰 MoE |
| DeepSeek-R1 | 70B | — | 2025 | 强化指令微调 |

Table 5 把 SOTA 研究映射到具体工业领域（室内设计、AEC 合规检查、时尚纺织设计等）。

### 消融实验要点
无消融。"Open Challenges"归纳：多模态对齐（Multimodal Alignment）、评估不一致、数据质量、以及 AEC 建筑合规检查、室内/家居设计、特定数据格式生成等落地场景。

## 亮点 / 我学到了什么
- **首篇 LLM×CAD 综述**，且分类体系（六大应用）已成为该子领域的通用组织方式。
- **"代码生成 vs 参数化生成"的清晰二分**：前者生成可执行脚本（CadQuery 等），后者直接生成参数序列/数据，两条技术路线对应不同的评估方式与代表工作。
- **CAD 代码生成的闭环范式**：prompt→生成代码→执行→相似度检查→迭代修正，这个"自我修正循环"是 LLM 做 CAD 的核心工程套路。
- **评估方法是短板也是机会**：LLM 当评委 + CAD 专用几何指标（F1/IoU）的结合尚不成熟。

## 局限与展望
- CAD 代码生成与参数化生成的评估指标不统一，横向对比困难。
- 3D 数据稀缺 + 质量参差，制约 LLM 训练。
- 多模态（文本+图像+3D）对齐仍是开放问题。
- 覆盖到 2025 年初，后续工作（如检索增强 CAD、Agentic CAD）未纳入。

## 与相关工作的对比
- **vs 3D Generation Survey**：本篇聚焦 CAD（工程模型、参数化、可编辑），前者聚焦 3D 内容（视觉、Mesh/NeRF），两者表示与评估体系完全不同。
- **vs 单篇 CAD 生成论文（CAD-Llama/CAD-GPT/FlexCAD）**：本篇提供的是全局分类地图，把具体方法定位到六大方向中。

## 与我的研究方向的关联
- **极致相关**——我的核心方向就是"自回归模型驱动的可编辑 CAD 生成"，本文的 CAD 代码生成（27篇）与参数化生成（20篇）两大主力方向正是我知识库的主体。
- 六大应用分类可直接作为我文献体系的主干；"代码生成 vs 参数化生成"二分帮我梳理 DeepCAD/SkexGen（序列）与 CAD-Llama/CAD-GPT（代码）的路线差异。
- 评估不一致的痛点，与我做结构强度 DPO 数据 pipeline 时关心的"可验证奖励/仿真反馈"高度呼应——FEA 仿真正是一种客观评估信号。

## 评分
- 新颖性: ⭐⭐⭐⭐ 首篇 LLM×CAD 综述，分类体系有开创性
- 实验充分度: ⭐⭐⭐⭐⭐ 统计全面，多表多图，覆盖工业落地
- 写作质量: ⭐⭐⭐⭐⭐ ACS 级别，结构严谨
- 对我的价值: ⭐⭐⭐⭐⭐ 我的研究方向的骨架性文献

## 相关论文
- [\[ICLR 2025\] FlexCAD: Unified and Versatile Controllable CAD Generation](../ICLR/flexcad_unified_and_versatile_controllable_cad_generation_with_fine.md)
- [\[CVPR 2025\] CAD-Llama: Leveraging LLMs for Parametric 3D CAD Generation](../CVPR/cad_llama_leveraging_large_language_models_for_computer_aided_design.md)
