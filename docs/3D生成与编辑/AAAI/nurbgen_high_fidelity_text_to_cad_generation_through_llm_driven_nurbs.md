---
title: >-
  [论文解读] NURBGen: High-Fidelity Text-to-CAD Generation through LLM-Driven NURBS Modeling
description: >-
  [AAAI 2026][NURBS+CAD生成][DFKI] 首个用 NURBS 从文本直接生成高保真 3D CAD 的框架：微调 LLM 把自由文本翻译为含 NURBS 曲面参数（控制点/节点向量/次数/有理权重）的 JSON，用 Python 直接转 B-Rep；提出混合表示（未修剪NURBS+解析基元）稳健处理修剪曲面/退化区域并降 token 复杂度；构建 partABC 子集+自动标注。
tags:
  - "AAAI 2026"
  - "3D生成与编辑"
  - "NURBS"
  - "B-Rep生成"
  - "DFKI"
  - "自由曲面"
  - "混合表示"
  - "partABC"
---
# NURBGen: High-Fidelity Text-to-CAD Generation through LLM-Driven NURBS Modeling

**会议**: AAAI 2026
**arXiv**: 见原文
**代码**: [SadilKhan/NURBGen](https://github.com/SadilKhan/NURBGen)
**领域**: Text-to-CAD / NURBS 曲面生成
**关键词**: NURBS, B-Rep, 高保真, 混合表示, 自由曲面, partABC, text-to-CAD

## 一句话总结
DFKI 提出 NURBGen——首个用非均匀有理 B 样条（NURBS）从文本直接生成高保真 3D CAD 的框架：微调 LLM 把自由文本翻译为含 NURBS 曲面参数（控制点、节点向量、次数、有理权重）的 JSON，用 Python 直接转 B-Rep；提出混合表示（未修剪 NURBS + 解析基元）稳健处理修剪曲面/退化区域并降低 token 复杂度；构建 partABC 子集并自动标注，几何保真与尺寸精度超以往方法。

## 研究背景与动机
**领域现状与现有痛点**：
从自然语言生成可编辑 3D CAD 仍有挑战：已有系统要么输出 mesh，要么依赖稀缺的设计历史数据。几乎所有 text-to-CAD 方法都基于设计历史表示（sketch + 拉伸等操作序列），表达能力受限、难覆盖自由曲面。作者想直接用 NURBS（CAD 工业中表达自由曲面的标准）来生成高保真 CAD。

**核心问题与本文思路**：
如何让 LLM 从文本生成由 NURBS 曲面构成的高保真、可编辑 B-Rep CAD，同时处理修剪曲面/退化区域并控制 token 复杂度？


## 方法详解

### 整体框架
自由文本 → 微调 LLM → NURBS 参数 JSON（控制点/节点向量/次数/有理权重）→ Python 转换 → B-Rep CAD 模型。

### 关键设计
1. **NURBS 参数化表示（核心）**：用 JSON 表达 NURBS 曲面参数，可直接转 B-Rep——高保真、可编辑、工业标准。
2. **混合表示**：结合未修剪 NURBS + 解析基元（analytical primitives），更稳健处理修剪曲面与退化区域，同时**降低 token 复杂度**（纯 NURBS 参数太长）。
3. **partABC 数据集**：从 ABC 数据集筛选单个 CAD 组件构成 partABC 子集，用自动标注 pipeline 生成详细 caption。
4. **微调 LLM**：把自由文本翻译为 NURBS JSON。

### 训练策略
在 partABC（带 caption）上微调 LLM 做文本→NURBS JSON 生成。

## 实验关键数据

| 项目 | 说明 |
|---|---|
| 表示 | NURBS 参数 JSON → B-Rep |
| 混合表示 | 未修剪NURBS + 解析基元 |
| 数据集 | partABC（ABC 组件子集 + 自动 caption） |
| 评估 | 几何保真、尺寸精度、专家评估 |

在多种 prompt 上超以往方法（几何保真与尺寸精度，专家评估确认）。

### 主实验

（详见下方表格与数据。）

### 消融实验

（本地笔记未记录具体消融数据。）

### 关键发现
- 混合表示是处理修剪曲面/降 token 复杂度的关键。
- NURBS 直接生成实现高保真自由曲面 CAD。

## 亮点与洞察
- **直接用 NURBS 的高保真路线**：区别于 sketch-extrude 序列，NURBS 能表达复杂自由曲面——这是 text-to-CAD 保真度的重要突破。
- **混合表示权衡 expressiveness 与效率**：纯 NURBS token 太长，混合解析基元降复杂度又保稳健——很实际的工程折中。
- **从 ABC 挖组件数据（partABC）**：把大 B-Rep 数据集拆成单组件并自动标注，扩充训练数据。
- **JSON 作为 LLM-CAD 接口**：结构化 JSON 表达几何参数，便于 LLM 生成与解析。

## 局限与展望
- 修剪曲面/退化区域仍是难点（混合表示缓解但未根除）。
- NURBS 参数长，复杂模型 token 开销大。
- 装配体、多组件场景未充分验证。

## 相关工作与启发
- **vs sketch-extrude 方法（CAD-Llama/Text2CAD）**：NURBGen 用 NURBS 直接生成 B-Rep，表达自由曲面能力更强。
- **vs SolidGen/BrepGen**：那些直接生成 B-Rep 但非文本驱动，NURBGen 是文本→NURBS→B-Rep。
- 代表"高保真自由曲面 text-to-CAD"新路线。

## 与我的研究方向的关联

NURBGen 用 LLM 把文本翻译成含 NURBS 曲面参数（控制点、节点向量、权重）的 JSON、直接转 B-Rep，是首个用 NURBS 做文本→高保真 CAD 的框架。对 CAD 生成，它代表「用参数曲线曲面原生表示生成自由曲面 CAD」这条线——比离散网格更适合工程；理解它的混合表示（未修剪 NURBS + 解析基元）对我做高质量 CAD 曲面生成很有价值。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个 NURBS text-to-CAD 框架
- 实验充分度: ⭐⭐⭐⭐ 专家评估+多prompt
- 写作质量: ⭐⭐⭐⭐ AAAI 标准
- 价值: ⭐⭐⭐⭐ 高保真B-Rep生成对我FEA链路有用

## 相关论文
- [\[TMLR 2023\] SolidGen: Autoregressive Model for Direct B-rep Synthesis](../others/solidgen_an_autoregressive_model_for_direct_b_rep_synthesis.md)
- [\[AAAI 2026\] ReCAD: RL Enhanced Parametric CAD Generation](recad_reinforcement_learning_enhanced_parametric_cad_model_generation.md)
