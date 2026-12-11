---
title: >-
  [论文解读] CADmium: 微调代码语言模型实现文本驱动序列 CAD 设计
description: >-
  [TMLR 2026][代码LLM微调][Mila/Ansys] 把文本到 CAD 重构为纯文本到文本任务：用 GPT-4.1 为 17.6 万 CAD 模型生成类人高质量描述，微调 Qwen2.5-Coder（LoRA）从描述生成 JSON 格式 CAD 序列；提出基于球形度/平均曲率/Euler 特征的几何拓扑新指标。Arc F1 从 0（Text2CAD）提到 0.22-0.92，水密率 90%+，系统验证代码 LLM 做序列 CAD 的可行性。
tags:
  - "TMLR 2026"
  - "物理引导的3D生成与编辑"
  - "代码LLM"
  - "Qwen2.5-Coder"
  - "LoRA微调"
  - "JSON表示"
  - "几何拓扑指标"
  - "GPT-4.1标注"
  - "Mila"
---
# CADmium: Fine-Tuning Code Language Models for Text-Driven Sequential CAD Design

**会议**: TMLR 2026 (Transactions on Machine Learning Research, 01/2026)
**arXiv**: 原文未提供编号（TMLR 2026）
**代码**: [github.com/chandar-lab/CADmium](https://github.com/chandar-lab/CADmium)
**领域**: CAD 生成 / 代码 LLM 微调 / 评估指标
**关键词**: CADmium, 代码LLM, Qwen2.5-Coder, LoRA, JSON表示, GPT-4.1 标注, 球形度, Euler 特征, 水密性

## 一句话总结
Chandar Research Lab、Mila 与 Ansys 提出 CADmium——把文本到 CAD 重构为**纯文本到文本**任务：用 GPT-4.1 基于构造序列 + Blender 多视图渲染为 176,017 个 CAD 模型生成自然且几何精确的类人描述，再用 LoRA 微调 Qwen2.5-Coder 从自然语言生成 JSON 格式的 CAD 序列；因简单指标无法反映生成质量，提出基于球形度、平均曲率、Euler 特征的几何拓扑指标。Arc F1 从 Text2CAD 的 0.00 提升到 0.22–0.92，水密率 90%+，系统验证代码 LLM 做序列 CAD 的可行性与有效性。

## 背景与动机
CAD 是工程设计制造的核心，但建模仍是耗时的人工任务。现有自动化方法多用小型 transformer + 手工 CAD 序列表示，鲜有工作利用大语言模型的潜力。随着代码 LLM（如 Qwen2.5-Coder）的进步，把它们用于序列 CAD 生成成为可能。

同时，CAD 生成的评估是个难题：简单指标（CD/F1）常无法反映真实质量——一个形状对但拓扑错误、非水密的模型工程上不可用。CADmium 想同时解决"怎么用代码 LLM 做文本 CAD 生成"和"怎么更好评估生成质量"。

## 核心问题
如何充分用好代码 LLM 做文本条件的序列 CAD 生成？如何构建大规模高质量文本-CAD 配对数据？如何设计能反映几何与拓扑质量 richer 的评估指标？

## 方法详解

### 整体框架（图 1）
CADmium pipeline：
1. 收集 CAD 模型的构造序列（minimal JSON 格式）+ 用 Blender 渲染多视图（最多 10 张）；
2. GPT-4.1 基于这些生成自然流畅又几何精确的描述；
3. 用 LoRA 微调 Qwen2.5-Coder，输入描述、输出 JSON 格式 CAD 序列；
4. 评估时用几何拓扑指标。

### 关键设计
1. **文本到文本的纯粹重构**：把 CAD 生成完全当作 text-to-text——输入自然语言描述，输出 JSON 序列，充分发挥代码 LLM 的结构化输出能力。
2. **大规模高质量数据（176K）**：用 GPT-4.1 + 构造序列 + 多视图渲染生成类人描述， scale 到 176,017 个模型，解决配对数据稀缺。
3. **JSON 格式 CAD 序列**：用 JSON 表示 CAD 构造（part/coordinate_system/sketch/face/loop/line/extrusion 等），结构清晰、代码 LLM 擅长。
4. **几何拓扑新指标**：基于**球形度（sphericity）、平均曲率（mean curvature）、Euler 特征（Euler characteristic）**设计指标，提供比 CD/F1 更丰富的结构洞察——捕捉拓扑与水密性等工程关键属性。
5. **LoRA 微调**：高效微调 Qwen2.5-Coder，提供多个规模（1.5B/3B/7B/14B）。

### 训练策略
LoRA 微调 Qwen2.5-Coder；在合成数据（GPT-4.1 描述）与人工标注数据上都做了实验验证。

## 实验关键数据

**与 Text2CAD 对比（在人工标注数据上）**

| 指标 | Text2CAD | Qwen-2.5 Coder 14B (CADmium) |
|---|---|---|
| IR(%)↓ | 1.57 | 6.28 |
| Line F1↑ | 0.67 | 0.69 |
| Arc F1↑ | **0.00** | **0.22** |
| Circle F1↑ | 0.31 | **0.61** |
| Extrusion F1↑ | 0.84 | **0.89** |
| CD mean↓ | 221.42 | 205.46 |
| Watertightness(%)↑ | 95.74 | 83.80 |
| EECM↑ | 0.66 | 0.68 |
| DMCD(×10³)↓ | 13.39 | **8.42** |
| SD mean(×10²)↓ | 14.78 | **7.02** |

> CADmium 在 Arc/Circle/Extrusion F1 和距离指标（DMCD/SD）上明显更强，但 IR 与水密性略逊 Text2CAD。

**模型规模缩放（1.5B→14B）**

| 指标 | 1.5B | 3B | 7B | 14B |
|---|---|---|---|---|
| IR(%)↓ | 11.86 | 8.51 | 5.93 | **3.33** |
| Line F1↑ | 0.90 | 0.91 | 0.91 | **0.92** |
| Arc F1↑ | 0.70 | 0.74 | 0.73 | **0.78** |
| Circle F1↑ | 0.87 | 0.91 | 0.89 | **0.92** |
| Extrusion F1↑ | 0.98 | 0.98 | 0.98 | **0.99** |
| CD median↓ | 0.31 | 0.24 | 0.27 | **0.23** |
| Watertightness(%)↑ | 90.38 | 90.31 | 90.54 | **90.78** |
| EECM↑ | 0.87 | 0.89 | 0.88 | **0.89** |

> 规模增大，各指标稳步提升（IR 11.86%→3.33%，Arc F1 0.70→0.78）——代码 LLM 规模效应明显。

### 要点
- 代码 LLM 可行性：Qwen2.5-Coder 微调后 Arc/Circle F1 远超 Text2CAD（0.22 vs 0.00，0.61 vs 0.31）。
- 规模效应清晰：1.5B→14B 全指标单调改善，说明代码 LLM 是有效路线。
- 新指标的必要性：Text2CAD 水密率 95.74% 高于 CADmium 83.80%，但 CD/SD 更差——单看 F1/CD 会误判，几何拓扑指标补充了结构视角。
- GPT-4.1 数据生成 pipeline 是规模化的关键（176K）。

## 亮点 / 我学到了什么
- **text-to-text 的纯粹性**：把 CAD 生成完全归约到文本生成，用成熟的 LLM 基础设施（LoRA + 代码 LLM）解决，工程简洁且可扩展——"把新问题归约到已解决问题"是务实的好策略。
- **代码 LLM 天然适合结构化 CAD**：Qwen2.5-Coder 对 JSON 结构的理解能力，让 Arc/Circle 等曲线元素生成远胜专用小模型（Text2CAD Arc F1=0）。
- **评估指标的反思很有价值**：指出 CD/F1 的局限，引入球形度/平均曲率/Euler 特征——提醒我们"指标定义什么是好"，工程可用性（水密、拓扑）必须纳入评估。
- **规模效应的系统验证**：1.5B→14B 的单调改善，为"继续放大代码 LLM"提供了明确依据。

## 局限与展望
- 人工标注数据上 IR 6.28% 高于 Text2CAD 1.57%，水密率也较低——可靠性仍不如专用方法。
- 合成数据（GPT-4.1 描述）与真实描述的分布差异（domain gap）可能影响泛化。
- JSON 表示冗长，序列长、推理成本较高。
- 新指标（球形度/Euler）虽丰富，但与工程可用性（可制造性、可仿真性）的对应仍需验证。

## 与相关工作的对比
- **vs Text2CAD（专用小模型）**：Arc/Circle/Extrusion F1 更高，但 IR/水密率略逊——代码 LLM 表达力强但可靠性稍弱。
- **vs CAD-Tokenizer（表示创新）**：CADmium 用通用 JSON + 代码 LLM，CAD-Tokenizer 用专属 token + VQ-VAE，前者靠规模后者靠表示。
- **vs CADmium 在 Pointer-CAD v2 对比中**：作为基线，几何精度被 Pointer-CAD v2 大幅超越（Arc 精度 5.61 vs 68.53）——量化/精度问题仍在。
- **vs GPT-4/Claude 通用 LLM**：CADmium 微调后在 CAD 指标上更专、更可控。

## 与我的研究方向的关联
- **几何拓扑指标对我评估家具生成有直接价值**：球形度/平均曲率/Euler 特征/水密率，比我常用的 CD/F1 更能判断家具模型是否"结构合理、可网格化"——尤其水密性是 fTetWild 四面体网格化的前提。
- **水密率 → 可仿真性筛选**：CADmium 水密率 90%+，提醒我在 DSO-V2 家具数据 pipeline 中必须检查水密性，非水密模型无法做可靠的 FEA。
- **代码 LLM 规模效应的启示**：我在处理家具 CAD 生成时，若用代码 LLM 路线，增大规模（至 14B）能稳定改善 Arc/Circle 等曲线元素——影响家具圆角/应力集中细节。
- **GPT-4.1 自动标注 pipeline**：可扩展为我的家具数据自动描述生成，缓解人工标注瓶颈（我正合并 train/test、统一 8 视角）。

## 评分
- 新颖性: ⭐⭐⭐⭐ 首个系统验证代码 LLM 微调做序列 CAD + 几何拓扑新指标
- 实验充分度: ⭐⭐⭐⭐⭐ 两数据集 + 规模缩放 + 消融 + 新指标
- 写作质量: ⭐⭐⭐⭐ TMLR 标准，指标设计阐述严谨
- 对我的价值: ⭐⭐⭐⭐⭐ 水密性/拓扑指标 + 代码LLM规模效应 + 自动标注，直击我的可仿真性评估

## 相关论文
- [\[ICLR 2026\] CAD-Tokenizer: Modality-Specific Tokenization](../ICLR/cad_tokenize_towards_text_based_cad_prototyping_via_modality_specific.md)
- [\[ECCV 2026\] Pointer-CAD v2: Dimension-Aware Parametric Precision](../ECCV/pointer_cad_v2_plan_then_construct_cad_generation_with_dimension_aware.md)
- [\[CVPR 2026\] CADFS: A Big CAD Program Dataset and Framework](../CVPR/cadfs_a_big_cad_program_dataset_and_framework_for_computer_aided.md)
- [\[NeurIPS 2024\] Text2CAD: Generating Sequential CAD Models](../NEURIPS/text2cad_generating_sequential_cad_models_from_beginner_to_expert.md)
