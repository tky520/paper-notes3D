---
title: >-
  [论文解读] Objaverse: 带标注 3D 对象的宇宙
description: >-
  [CVPR 2023][数据集][Allen AI/UW] 大规模 3D 资产数据集 Objaverse 1.0：80 万+ 来自 Sketchfab、由 15 万+ 艺术家创作的 3D 模型，带描述、标签、动画，规模/类别/多样性全面超越既有 3D 库；通过四个应用（训练生成式 3D、LVIS 长尾分割、具身 AI 开放词汇导航、视觉模型鲁棒性 benchmark）展示潜力，是 3D 生成（含扩散模型）的关键数据基石。
tags:
  - "CVPR 2023"
  - "物理引导的3D生成与编辑"
  - "数据集"
  - "Objaverse"
  - "3D资产"
  - "文本描述"
  - "生成式3D"
  - "Allen AI"
  - "Sketchfab"
---
# Objaverse: A Universe of Annotated 3D Objects

**会议**: CVPR 2023 (Open Access)
**arXiv**: 原文未提供编号（CVPR 2023 Open Access 版本）
**代码**: [objaverse.allenai.org](https://objaverse.allenai.org)
**领域**: 数据集 / 3D 生成 / 具身 AI
**关键词**: Objaverse, 80万3D模型, Sketchfab, 文本描述, 大规模预训练, 生成式3D, 开放词汇, LVIS

## 一句话总结
Allen Institute for AI 与华盛顿大学发布 Objaverse 1.0——一个包含 **80 万+ 3D 模型**（由 15 万+ 艺术家创作）的大规模数据集，模型带自然语言描述、标签与动画，在规模、类别数、类内视觉多样性上全面超越既有 3D 库；作者用四个应用（训练生成式 3D 模型、提升 LVIS 长尾类别分割、训练具身 AI 开放词汇导航模型、构建视觉模型鲁棒性新 benchmark）展示其巨大潜力，成为 3D 生成（含扩散模型）的关键数据基础设施。

## 背景与动机
大规模数据语料（WebText、Wikipedia、Conceptual Captions、LAION 等）推动了 AI 的飞跃——GPT-3、CLIP、Stable Diffusion 都源于此。但一个显著空白是**3D 数据**：3D 视觉虽受关注、潜力巨大，但高保真 3D 模型数据集仍是中等规模、类别多样性有限。生成式 3D 模型训练用的 3D 资产最多几千量级，具身 AI 模拟器场景仅几十到上千。

图像/视频/语言的飞跃源于从人工整理转向"利用网络及其创作内容"。Objaverse 把同样的思路带到 3D：从 Sketchfab（3D 模型管理与分发平台）收集海量网络 3D 资产。

## 核心问题
如何构建一个规模足够大、类别与多样性足够丰富、且带丰富标注（描述/标签/动画）的 3D 数据集，以支撑数据饥渴的 3D 生成与具身 AI 模型？

## 方法详解

### 数据集构成
Objaverse 1.0 包含 **80 万+** 免费 3D 资产，来自 **15 万+** 艺术家，来源为 Sketchfab。资产类别极其多样：动物、人、车辆，以及大空间的室内/室外（可用于训练具身 agent）。每个对象带描述性 caption、标签、动画，metadata 丰富。

### 关键设计
1. **网络规模来源**：从 Sketchfab 收集，利用网络创作内容的力量，摆脱人工整理的规模限制。
2. **语义多样 + 高质量**：不仅在规模上超越，在类别数量与类内视觉多样性上也更强（图 1 展示了从凯迪拉克、吉他到披萨、宇航员的多样性）。
3. **丰富标注**：自然语言描述、标签、动画——支撑文本条件生成等多模态任务。
4. **四个应用验证**：
   - **训练生成式 3D 模型**：证明数据能驱动 3D 生成；
   - **提升 LVIS 长尾分割**：3D 数据改善 2D 长尾类别分割（GOL+CP3D：AP 从 27.7 提到 28.3，APr 21.4→21.8）；
   - **开放词汇对象导航**：训练具身 AI 模型；
   - **视觉模型鲁棒性 benchmark**：新的 3D 鲁棒性分析基准（如 CLIP 不同模型在随机/任意旋转下的 Top-1 差异分析）。

### 训练/使用策略
作为预训练数据支撑各类下游任务；数据可自由使用。

## 实验关键数据

**LVIS 长尾分割提升（GOL + CP3D 使用 3D 数据）**

| 方法 | AP | APr | APc | APf |
|---|---|---|---|---|
| RFS | 23.7 | 13.3 | 23.0 | 29.0 |
| EQLv2 | 25.5 | 17.7 | 24.3 | 30.2 |
| GOL | 27.7 | 21.4 | 27.7 | 30.4 |
| **GOL + CP3D** | **28.3** | **21.8** | **28.3** | **31.1** |

**视觉模型 3D 鲁棒性（随机旋转 vs 任意旋转 Top-1）**

| 模型 | 随机旋转 Top-1 | 任意旋转 Top-1 | ΔTop-1 |
|---|---|---|---|
| RN50 (OpenAI-400M) | 21.4% | 43.9% | 22.5% |
| ViT-L/14 (OpenAI-400M) | 29.1% | 52.3% | 23.2% |
| ViT-L/14 (LAION-400M) | 30.6% | 50.5% | 19.9% |
| ViT-L/14 (LAION-2B) | 32.9% | 52.1% | 19.2% |

### 要点
- 80 万+ 规模，比此前生成式 3D 训练用的几千资产提升两个数量级。
- 3D 数据确实能改善 2D 长尾任务（AP +0.6，APr +0.4）。
- 不同视觉模型在 3D 旋转下鲁棒性差异明显（ΔTop-1 17.8%–23.3%），揭示 2D 训练模型的 3D 脆弱性。

## 亮点 / 我学到了什么
- **把"网络规模数据"范式带到 3D**：Objaverse 之于 3D，类似 LAION 之于图像——数据规模跃迁往往催生模型能力跃迁（后续 Point-E、Shap-E、DreamFusion 等都受益）。
- **3D 数据反哺 2D 任务**：用 3D 资产提升 LVIS 长尾分割，说明 3D 提供的几何/视角信息能补充 2D 数据——跨模态数据价值。
- **多应用验证数据的通用价值**：不只发数据，还用四个截然不同的应用证明其广泛适用性——数据集论文的高标准范式。
- **3D 鲁棒性 benchmark 的洞察**：揭示 2D 视觉模型在 3D 旋转下的脆弱性，为多模态模型的 3D 理解研究指明方向。

## 局限与展望
- 模型质量与风格参差不齐（网络来源），需要筛选/清洗。
- 主要是渲染/网格模型，与工程 CAD 的参数化/B-Rep 表示不同——不适合直接做 CAD 生成。
- 文本描述由用户自由填写，质量与一致性有限。
- 后续 Objaverse-XL 进一步扩展到 1000 万+，说明 1.0 仍有规模提升空间。

## 与相关工作的对比
- **vs ShapeNet**：Objaverse 80 万+ vs ShapeNet ~5 万，类别与多样性远超，但 ShapeNet 有干净语义类别。
- **vs ABC**：Objaverse 是通用 3D 资产（渲染/网格），ABC 是参数化 CAD——前者适合通用 3D 生成，后者适合 CAD/几何学习；本知识库把两者都收录。
- **vs 3D-FRONT 等室内数据集**：Objaverse 覆盖更广，不限于室内。
- **vs 后续 Objaverse-XL**：XL 扩展到千万级，1.0 是奠基版本。

## 与我的研究方向的关联
- **3D 生成数据基石**：我关注的扩散模型 3D/CAD 生成（本知识库主题）很多工作用 Objaverse 做预训练或条件生成——理解它是理解"大规模 3D 生成"数据链路的一环。
- **与家具/工程 CAD 的边界**：Objaverse 含大量家具模型，但多为网格而非参数化 CAD——对我的家具结构优化，需 ABC/Fusion360 这类 CAD 数据而非 Objaverse 网格；但 Objaverse 可用于渲染/外观生成辅助。
- **多视角一致性启发**：Objaverse 的 3D 鲁棒性分析（多视角旋转）与我统一家具数据为 8 视角的工作相关——评估模型在多视角下的一致性。
- **数据规模化的启示**：Objaverse 证明网络规模数据可驱动 3D 生成飞跃，对我扩充 DSO-V2 家具数据集规模有方向性意义。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 首个网络规模 80 万+ 带标注 3D 数据集
- 实验充分度: ⭐⭐⭐⭐⭐ 四个应用 + 多个 benchmark + 与 SOTA 对比
- 写作质量: ⭐⭐⭐⭐ CVPR 标准，数据集与应用阐述完整
- 对我的价值: ⭐⭐⭐⭐ 3D 生成数据基石 + 多视角鲁棒性 + 规模化启示

## 相关论文
- [\[CVPR 2019\] ABC: A Big CAD Model Dataset](abc_a_big_cad_model_dataset_for_geometric_deep_learning.md)
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../others/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[arXiv 2025\] GenCAD: Image-Conditioned CAD Generation](../others/gencad_image_conditioned_computer_aided_design_generation_with.md)
