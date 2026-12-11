---
title: >-
  [论文解读] TG-Diff: 耦合离散拓扑扩散与拓扑条件几何扩散的 B-rep 生成
description: >-
  [arXiv 2026][拓扑-几何扩散][中科院/KAUST] 轻量两阶段 B-rep 生成：以"面中心"表示拓扑（仅面及其邻接，天然缓解面/边/顶点分别生成的不一致），D3PM 离散扩散生成面邻接 + 轻量 DiT 条件潜在扩散生成面 latent，几何以拓扑为引导更稳定；82.18M 参数/2.2GFLOPs 下 DeepCAD Valid 85.6%、COV 77.9%、JSD 1.07 全面超 DTGBrepGen/BrepDiff，拓扑有效率 99.8%。
tags:
  - "arXiv 2026"
  - "3D生成与编辑"
  - "B-rep生成"
  - "离散扩散D3PM"
  - "拓扑几何耦合"
  - "面中心表示"
  - "中科院"
  - "KAUST"
  - "轻量"
---
# TG-Diff: Coupling Discrete Topology Diffusion and Topology-conditioned Geometry Diffusions for B-Rep Generation

**会议**: arXiv 2026 (arXiv:2607.21928v1)
**arXiv**: [2607.21928](https://arxiv.org/abs/2607.21928)
**代码**: 论文摘要未明确给出
**领域**: B-rep 生成 / 离散扩散 / 拓扑-几何耦合
**关键词**: TG-Diff, D3PM, 离散拓扑扩散, 拓扑条件几何扩散, 面中心表示, DiT, 轻量, 中科院

## 一句话总结
中国科学院大学与 KAUST 提出 TG-Diff——轻量两阶段 B-rep 生成框架，通过解耦拓扑与几何建模实现高效高质量生成：不同于把拓扑表示为顶点/边/面及其关系，TG-Diff **仅用"面集合 + 面邻接关系"表示拓扑**（面中心表示，天然缓解分别生成的面/边/顶点间的几何-拓扑不一致）；用 D3PM 离散扩散生成面邻接（避免自回归的慢推理），用轻量 DiT 条件潜在扩散生成面 latent（拓扑引导几何、更稳定）；仅 82.18M 参数/2.2GFLOPs，DeepCAD 上 Valid 85.6%、COV 77.9%、JSD 1.07 全面超 DTGBrepGen/BrepDiff，拓扑有效率 99.8%。

## 背景与动机
B-rep 是 CAD 标准格式。现有生成方法（BRepGen、DTGBrepGen、BrepDiff 等）多把拓扑表示为顶点、边、面及其关系，分别生成后再组装——这带来几何与拓扑的不一致，且推理慢（自回归）或计算重。

TG-Diff 的洞察：能否用更简洁的"面中心"拓扑表示（只关心面及其邻接），边和顶点从面邻接后处理推导——从源头减少不一致，并让扩散模型更轻量。

## 核心问题
如何用更简洁的拓扑表示简化 B-rep 生成？如何用离散扩散高效生成拓扑、条件扩散生成几何，并让两者耦合而非分离？

## 方法详解

### 整体框架（两阶段）
1. **拓扑阶段**：D3PM（Discrete Diffusion Model）生成面邻接关系（离散二元采样，快）；
2. **几何阶段**：轻量 DiT 条件潜在扩散生成面 latent（以拓扑为引导）；
3. **后处理**：从带编码的相邻面推导边和顶点，形成最终水密 B-rep。

### 关键设计
1. **面中心拓扑表示（核心）**：拓扑仅表示为面集合 + 面邻接关系——相比"顶点+边+面+关系"的复杂表示，天然避免分别生成的不一致，简化生成。
2. **D3PM 离散扩散**：拓扑生成用离散扩散做高效二元采样——避免自回归方法的慢推理。
3. **拓扑条件的几何扩散**：面 latent 生成用条件潜在扩散 + 轻量 DiT，面邻接引导几何生成更稳定，结构完整性更强。
4. **拓扑-几何耦合**：拓扑作为几何生成的条件（而非完全独立），两阶段解耦但耦合引导——兼顾稳定与灵活。
5. **轻量高效**：82.18M 参数、2.2GFLOPs，计算足迹小。

### 训练/推理
在 DeepCAD/ABC 子集上训练两阶段扩散；推理时先生成拓扑再条件生成几何，后处理得 B-rep。

## 实验关键数据

**方法对比（拓扑表示/架构/几何阶段/是否拓扑条件）**

| 方法 | 拓扑表示 | 拓扑架构 | 几何阶段数 | 拓扑条件 |
|---|---|---|---|---|
| BRepGen | N/A | N/A | 4 | × |
| DTGBrepGen | 面/边/顶点邻接 | 自回归 | 4 | ✓ |
| BrepDiff | N/A | N/A | 1 | × |
| HoLa | N/A | N/A | 1 | × |
| **Ours** | **面邻接** | **D3PM** | **1** | **✓** |

**DeepCAD-0-30（COV↑/MMD↓/JSD↓/Valid↑/CC↑）**

| 方法 | COV%↑ | MMD(10⁻²)↓ | JSD(10⁻²)↓ | Valid%↑ | CC%↑ |
|---|---|---|---|---|---|
| DeepCAD | 71.1 | 1.19 | 1.70 | 63.1 | 8.8 |
| BRepGen | 71.7 | 1.34 | 1.95 | 50.5 | 9.1 |
| DTGBrepGen | 73.9 | 1.10 | 1.32 | 75.6 | 11.4 |
| BrepDiff | 73.5 | 1.14 | 1.41 | 59.3 | 9.4 |
| **TG-Diff** | **77.9** | **1.03** | **1.07** | **85.6** | **12.6** |

**ABC-0-50**：TG-Diff COV 74.3、MMD 1.17、JSD 1.13、Valid 61.4%，全面领先。

**拓扑有效率**：TG-Diff 99.8%（DeepCAD）/96.5%（ABC），超 DTGBrepGen 97.5%/86.8%。

**效率**：82.18M 参数、2.2GFLOPs，运行效率优于对手。

### 要点
- Valid 85.6%（DeepCAD），超 DTGBrepGen 75.6%、BRepGen 50.5%。
- COV 77.9、JSD 1.07 全面最优。
- 拓扑有效率 99.8%，面中心表示 + D3PM 极可靠。
- 轻量：82.18M 参数、2.2GFLOPs。

## 亮点 / 我学到了什么
- **"表示简化 → 问题简化"**：面中心拓扑表示（只管面+邻接，边/顶点后处理推导）从源头减少几何-拓扑不一致——选对表示，很多复杂性自动消失。
- **离散扩散 D3PM 替代自回归**：拓扑生成用离散扩散，高效二元采样，避免自回归慢推理——为新问题选对生成范式。
- **解耦但耦合引导**：两阶段（拓扑/几何）解耦，但几何以拓扑为条件——既简化各阶段，又保证一致性，比完全独立更优。
- **轻量的力量**：82M 参数全面超越更大的模型——方法设计（表示+耦合）比堆参数更重要。

## 局限与展望
- 在更小的子集（DeepCAD-0-30/ABC-0-50）上评估，全量数据泛化待验证。
- 面中心表示对复杂拓扑（T-junction、多面共享边）的推导能力未充分说明。
- Valid 85.6% 仍非 100%（BR-DF）。
- Uniqueness 36.2%（DeepCAD）相对较低（但拓扑 unique 96.5% 高）——几何多样性有提升空间。

## 与相关工作的对比
- **vs DTGBrepGen（解耦+自回归拓扑）**：TG-Diff 用 D3PM + 面中心表示，Valid 85.6 vs 75.6、COV 77.9 vs 73.9，且更轻。
- **vs BRepGen/DTGBrepGen（4 阶段）**：TG-Diff 几何仅 1 阶段，更简洁。
- **vs BrepDiff/HoLa（无拓扑条件）**：TG-Diff 拓扑引导几何更稳定。
- **vs BR-DF（100% 有效）**：TG-Diff Valid 85.6% 较低，但输出原生 B-rep 结构。

## 与我的研究方向的关联
- **拓扑有效率 99.8% → 可网格化**：面中心表示 + D3PM 生成极可靠的拓扑，对我的 fTetWild 网格化链路有价值——拓扑正确是网格划分成功的关键。
- **轻量 → 本地训练**：82M 参数、2.2GFLOPs 适合我本地部署逐步调试——符合我的硬件与研究习惯。
- **面中心表示 → 家具结构分析**：家具 B-rep 可视为面 + 邻接，边/顶点推导——对我从 CAD 模型提取家具结构（哪些面组成腿/面/撑）有借鉴。
- **拓扑-几何耦合 → 结构-参数耦合**：我在 DSO-v2 中"结构拓扑 + 尺寸参数"的解耦与耦合，与 TG-Diff 的拓扑-几何耦合思路一致——解耦建模但耦合引导。

## 评分
- 新颖性: ⭐⭐⭐⭐⭐ 面中心拓扑表示 + D3PM 离散扩散 + 拓扑条件几何扩散
- 实验充分度: ⭐⭐⭐⭐⭐ 多指标 + 方法对比 + 拓扑有效率 + 效率
- 写作质量: ⭐⭐⭐⭐ arXiv/期刊论文，方法对比表清晰
- 对我的价值: ⭐⭐⭐⭐⭐ 高拓扑有效率 + 轻量 + 结构-参数耦合，契合我的本地研究与 FEA 链路

## 相关论文
- [\[arXiv 2025\] DTGBrepGen: Decoupling Topology and Geometry](dtgbrepgen_a_novel_b_rep_generative_model_through_decoupling_topology.md)
- [\[TMLR 2023\] SolidGen: Direct B-rep Synthesis](solidgen_an_autoregressive_model_for_direct_b_rep_synthesis.md)
- [\[TOG 2024\] BrepGen: B-rep Generative Diffusion Model](../SIGGRAPH/brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [\[SIGGRAPH 2025\] BrepDiff: Single-Stage B-rep Diffusion Model](../SIGGRAPH/brepdiff_single_stage_b_rep_diffusion_model.md)
