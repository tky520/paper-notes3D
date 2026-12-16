---
title: >-
  [论文解读] CAD-Recode: Reverse Engineering CAD Code from Point Clouds
description: >-
  [ICCV 2025][CAD逆向工程][卢森堡大学] 把点云逆向工程为可执行 Python(CadQuery) 代码：用轻量点云投影器 + 预训练小 LLM 作解码器，把 sketch-extrude 序列表示为 Python 代码，在100万程序化生成数据上训练，在 DeepCAD/Fusion360/真实 CC3D 上大幅超越已有方法，输出代码可被现成 LLM 解读做编辑与问答。
tags:
  - "ICCV 2025"
  - "3D生成与编辑"
  - "逆向工程"
  - "点云"
  - "Python代码"
  - "CadQuery"
  - "预训练LLM"
  - "卢森堡大学"
---
# CAD-Recode: Reverse Engineering CAD Code from Point Clouds

**会议**: ICCV 2025
**arXiv**: 见原文（DOI:10.1109/ICCV51701.2025.00914）
**代码**: 见原文
**领域**: CAD 逆向工程 / 点云
**关键词**: CAD逆向工程, 点云, Python代码, CadQuery, 预训练LLM, 轻量投影器, 可解释

## 一句话总结
卢森堡大学提出 CAD-Recode——把点云逆向工程为可执行 Python（CadQuery）代码：将 sketch-extrude 序列表示为 Python 代码，利用预训练 LLM 对 Python 的掌握，用轻量点云投影器 + 相对小的 LLM 作解码器，在 100 万程序化生成数据上训练，在 DeepCAD/Fusion360/真实 CC3D 上大幅超越已有方法，且输出代码可被现成 LLM 解读实现 CAD 编辑与问答。

## 研究背景与动机
**领域现状与现有痛点**：
CAD 逆向工程旨在从 3D 扫描生成 CAD 模型（捕获形状且保留设计意图）。已有方法从点云预测 sketch-extrude 序列，但都受限于"方法专用的 CAD 表示 + 有限的手工数据集"（图1a）。作者想借预训练 LLM 对 Python 代码的广泛知识，用"代码表示 + 大模型解码 + 程序化大数据"三管齐下突破。

**核心问题与本文思路**：
如何把点云转译为可执行、可解释的 CAD Python 代码，并在多数据集上获得强泛化？


## 方法详解

### 整体框架
点云 → 轻量点云投影器（projector）→ 预训练 LLM 解码器 → Python 代码 → 执行重建 CAD 模型。

### 关键设计（三层贡献）
1. **CAD 序列表示**：把 CAD sketch-extrude 序列表示为 **Python 代码**（而非专用 token/图），执行即重建 CAD。
2. **网络设计**：利用预训练 LLM 对 Python 的掌握，用**相对小的 LLM 作解码器 + 轻量点云投影器**——轻量投影器把点云特征映射到 LLM 的 token 空间。
3. **训练数据集**：在 **100 万程序化生成的 CAD 序列**上训练，摆脱手工数据限制。
4. **可解释性**：Python 代码输出可被现成 LLM 解读，支持从点云做 CAD 编辑和 CAD 问答。

### 训练策略
程序化生成 100 万 CAD 序列（代码形式），训练投影器 + LLM 解码器从点云到代码。

## 实验关键数据

| 数据集 | 表现 |
|---|---|
| DeepCAD | 大幅超越已有方法 |
| Fusion360 | 大幅超越已有方法 |
| CC3D（真实世界） | 大幅超越已有方法 |
| 训练数据 | 100 万程序化 CAD 序列 |

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- Python 代码表示 + 预训练 LLM 带来强泛化（尤其真实 CC3D）。
- 轻量投影器有效连接点云与 LLM token 空间。

## 亮点与洞察
- **"用代码统一 CAD 表示"**：Python 代码既是可执行程序，又是 LLM 熟悉的语种——一石二鸟，让预训练 LLM 的知识可直接迁移。
- **轻量投影器 + 小 LLM**：不-trained-from-scratch，而是借 LLM 先验 + 轻量适配，高效且泛化好。
- **程序化大数据**：100 万程序生成数据摆脱手工标注瓶颈。
- **可解释性红利**：代码输出天然支持编辑/问答，一个模型多种用途。

## 局限与展望
- 代码仅覆盖 sketch-extrude，复杂操作受限。
- 点云噪声/不完整影响重建精度。
- 数字参数的精确性仍挑战。

## 相关工作与启发
- **vs 传统 CAD 逆向（专用表示）**：CAD-Recode 用通用 Python 代码 + LLM，泛化更强。
- **vs CAD-Coder**：CAD-Coder 图像→代码，CAD-Recode 点云→代码；都走"代码表示 + 预训练模型"。
- **vs Point2CAD 等**：CAD-Recode 强调 LLM 先验与可解释代码输出。

## 与我的研究方向的关联

CAD-Recode 把点云逆向成可执行 CadQuery 代码：借预训练 LLM 对 Python 的掌握，用轻量点云投影器 + 小 LLM 解码 sketch-extrude 序列。对 CAD 逆向工程，它代表「输出可执行 CAD 代码」这条路线——比输出网格/参数更可编辑；理解它的点云投影与代码表示，对我做「扫描→可编辑 CAD」很有帮助。

## 评分
- 新颖性: ⭐⭐⭐⭐ 点云→Python CAD代码 + LLM先验
- 实验充分度: ⭐⭐⭐⭐ 三数据集（含真实）大幅超越
- 写作质量: ⭐⭐⭐⭐ 清晰
- 价值: ⭐⭐⭐⭐ 代码表示+可解释对我数据处理有用

## 相关论文
- [\[ICCV 2025\] CAD-Assistant: Tool-Augmented VLLMs as Generic CAD Task Solvers](cad_assistant_tool_augmented_vllms_as_generic_cad_task_solvers.md)
- [\[ASME 2025\] CAD-Coder: An Open-Source VLM for CAD Code Generation](../others/cad_coder_an_open_source_vision_language_model_for_computer_aided.md)
