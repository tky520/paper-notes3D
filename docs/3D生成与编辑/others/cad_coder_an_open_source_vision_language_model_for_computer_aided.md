---
title: >-
  [论文解读] CAD-Coder: An Open-Source Vision-Language Model for CAD Code Generation
description: >-
  [ASME 2025/MIT][开源VLM+CAD] MIT 开源 CAD-Coder——在自建 163K+ 图文-代码对数据集 GenCAD-Code 上微调的视觉语言模型，直接从视觉输入生成可编辑 CadQuery Python 代码，100% 语法合法率、3D 实体相似度最高，超越 GPT-4.5、Qwen2.5-VL-72B，且对真实图像和未见操作有一定泛化。
tags:
  - "ASME 2025"
  - "3D生成与编辑"
  - "MIT"
  - "开源VLM"
  - "CadQuery"
  - "CAD代码生成"
  - "GenCAD-Code"
  - "图像到CAD"
---
# CAD-Coder: An Open-Source Vision-Language Model for Computer-Aided Design Code Generation

**会议**: ASME 2025（arXiv 2025）
**arXiv**: [2505.14646](https://arxiv.org/abs/2505.14646)
**代码**: [anniedoris/CAD-Coder](https://github.com/anniedoris/CAD-Coder)
**领域**: VLM / CAD 代码生成
**关键词**: 开源VLM, CadQuery代码, 图像到CAD, GenCAD-Code, 可编辑CAD, 泛化

## 一句话总结
MIT 开源 CAD-Coder——在自建 163K+ CAD 模型图像-代码对数据集 GenCAD-Code 上微调的视觉语言模型，直接从视觉输入生成可编辑的 CadQuery Python 代码，达到 100% 语法合法率与最高的 3D 实体相似度，超越 GPT-4.5、Qwen2.5-VL-72B 等 SOTA VLM，并对真实图像和未见过的 CAD 操作展现一定泛化。

## 研究背景与动机
**领域现状与现有痛点**：
高效创建精确、可编辑的 3D CAD 模型对工程设计至关重要，但手工流程耗时且需大量专业经验。已有 AI CAD 生成模型受限于：CAD 操作表示不完整、无法泛化到真实世界图像、输出精度低。尤其"从零训练的 CAD 专用模型"缺乏基础模型的广泛视觉/上下文知识，难以处理偏离训练分布的输入或未见过的操作。作者要走"微调开源 VLM 生成 CAD 代码"的路线。

**核心问题与本文思路**：
如何用微调的开源 VLM 从视觉输入可靠地生成可编辑、高精度、可泛化的 CAD 代码（CadQuery Python）？


## 方法详解

### 整体框架
视觉输入 X_v + 查询提示 X_q → 微调的 VLM → CadQuery Python 代码 → 执行 → 3D CAD 模型。

### 关键设计
1. **开源 VLM 微调**：以通用视觉语言基础模型为起点，针对 CAD 代码生成微调，继承广泛视觉/上下文知识。
2. **GenCAD-Code 数据集（核心贡献）**：自建 163K+ CAD 模型图像与 CadQuery 代码对，作为微调数据。
3. **代码形式输出**：生成 CadQuery Python（而非专用序列），天然可编辑、可执行、可读。
4. **泛化设计**：让模型处理真实世界图像、执行微调时未见过的 CAD 操作。

### 训练策略
在 GenCAD-Code 上对 VLM 做代码生成微调。

## 实验关键数据

| 指标 | CAD-Coder | 对比 |
|---|---|---|
| 语法合法率 | **100%** | 超越基线 |
| 3D 实体相似度 | 最高 | 超越 GPT-4.5、Qwen2.5-VL-72B |
| 真实图像泛化 | 成功生成 | 定性验证 |
| 未见过操作 | 可执行 | 定性验证 |
| 数据集规模 | 163K+ 图文-代码对 | GenCAD-Code |

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 100% 语法合法率说明代码形式输出 + 代码微调 VLM 的可靠性。
- 对真实图像和未见操作的泛化，是从零训练 CAD 模型难以做到的。

## 亮点与洞察
- **开源可复现**：CAD-Coder 开源 + 数据集开源，推动领域可复现研究。
- **代码即表示**：用 CadQuery Python 作输出，比专用命令序列更易读、通用、可执行。
- **VLM 微调胜过超大闭源模型**：领域微调让开源 VLM 在 CAD 代码生成上超越 GPT-4.5、Qwen2.5-VL-72B——垂直领域微调的价值。
- **泛化到真实图像**：这是落地应用的关键（用户拍照即可生成 CAD）。

## 局限与展望
- 依赖 GenCAD-Code 覆盖的操作范围，超复杂特征仍受限。
- 真实图像到精确参数的映射仍有误差。
- 装配体、多零件场景未充分验证。

## 相关工作与启发
- **vs GenCAD**：GenCAD 是自研自回归+对比+扩散架构，CAD-Coder 是微调开源 VLM 输出代码，路线不同。
- **vs CAD-GPT/Text2CAD**：CAD-Coder 强调开源+代码形式（CadQuery）+真实图像泛化。
- 代表"通用基础模型微调做 CAD"路线，与"专用架构从零训练"路线相对。

## 与我的研究方向的关联

这篇 CAD-Coder（开源 VLM 版）在 16.3 万图像-代码对上微调，直接从视觉生成可编辑 CadQuery 代码、100% 语法合法率，超越 GPT-4.5 等。对 CAD 生成，它证明「专用数据微调的 VLM」能在图像→CAD 代码上超越通用大模型；理解它的数据构建与代码表示，对我做图像驱动的 CAD 逆向与生成很有参考价值。

## 评分
- 新颖性: ⭐⭐⭐⭐ 开源VLM+代码生成CAD，数据集贡献大
- 实验充分度: ⭐⭐⭐⭐ 多基线对比+泛化测试
- 写作质量: ⭐⭐⭐⭐ 清晰
- 价值: ⭐⭐⭐⭐ 开源VLM微调范式强借鉴

## 相关论文
- [\[arXiv 2024\] GenCAD: Image-Conditioned CAD Generation](gencad_image_conditioned_computer_aided_design_generation_with.md)
- [\[arXiv 2026\] Zero-to-CAD: Agentic Synthesis of CAD Programs](zero_to_cad_agentic_synthesis_of_interpretable_cad_programs_at_million.md)
