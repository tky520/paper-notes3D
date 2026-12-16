---
title: >-
  [论文解读] Stitch-A-Shape: 自底向上「缝合」生成 B-Rep
description: >-
  [SIGGRAPH 2025][中科院自动化所][B-rep生成] 首个显式分离拓扑模块与几何模块、直接联合建模二者的 B-rep 生成框架：用自底向上「缝合」表示（顶点→曲线→边界环→面），模仿 B-Rep 原生数据结构；几何模块定空间配置、拓扑模块建连接与内外环识别，支持自由曲面、开放曲面与复合实体。DeepCAD 上 COV 77.12%（BrepGen 73.87）、生成 0.021s（BrepGen 16.27s，约 775×）；ABC 上 COV 69.00 vs 57.92；还支持类条件生成与 B-Rep 自动补全。
tags:
  - "SIGGRAPH 2025"
  - "3D生成与编辑"
  - "B-rep生成"
  - "自底向上"
  - "缝合表示"
  - "拓扑几何解耦"
  - "中科院自动化所"
  - "自由曲面"
  - "BrepGPT同组"
---
# Stitch-A-Shape: Bottom-up Learning for B-Rep Generation

**会议**: SIGGRAPH 2025 (SIGGRAPH Conference Papers '25, Article 104, 12 pages)
**arXiv**: 原文未给出 arXiv 编号
**DOI**: [10.1145/3721238.3730661](https://doi.org/10.1145/3721238.3730661)
**代码**: 论文未给出
**作者**: Pu Li, Wenhao Zhang, Jinglu Chen, Dongming Yan（中科院自动化所 / 中国科学院大学）——BrepGPT 同组
**领域**: B-rep 生成 / 拓扑-几何联合建模 / CAD
**关键词**: Stitch-A-Shape, 自底向上缝合, bottom-up B-rep, 拓扑模块, 几何模块, chord-free cycle, 边界环识别, 内外环分类, N-sided surface filling, 自由曲面, 开放曲面, 复合实体

## 一句话总结
中科院自动化所（BrepGPT 同组）提出 Stitch-A-Shape——**首个显式分离拓扑模块与几何模块、直接联合建模二者的 B-rep 生成框架**：用自底向上「缝合」（stitching）表示模仿 B-Rep 原生数据结构，从顶点→曲线→边界环→面逐步装配；几何模块决定顶点/曲线/曲面控制点的空间配置，拓扑模块建立连接关系并识别外环/内环。不同于「只学其一、后处理恢复另一个」的既有方法，它能处理拓扑/几何歧义、开放曲面与复合实体。DeepCAD 上 COV **77.12%**（BrepGen 73.87）、MMD 1.00、Valid 64.9%，单样本生成 **0.021s vs BrepGen 16.27s（约 775×）**；ABC 上 COV 69.00 vs 57.92，还支持类条件生成与 B-Rep 自动补全。

## 研究背景与动机
**领域现状与现有痛点**：
B-rep 是现代 CAD 描述 3D 形状的主要格式，但因其「连续几何 + 离散拓扑」的混合本质，深度学习生成一直很难。既有直接 B-rep 生成方法各有侧重：
- **SolidGen**：主攻拓扑学习，几何靠 CAD 先验后恢复，且依赖固定的曲线/曲面类别，用自回归指针网络；
- **BrepGen**：先学几何表示，再通过节点去重重建拓扑，用级联扩散，主要限于闭合流形。

两者都是「只学拓扑或只学几何、靠后处理补另一半」。Stitch-A-Shape 的出发点是：**显式分离并联合学习拓扑与几何**，各模块各自聚焦、可解释性更强，同时支持自由曲面、开放曲面与复合实体，并大幅提速（除顶点生成外，其余阶段用前馈网络）。

**核心问题与本文思路**：
如何设计一个网络友好的 B-rep 表示与生成框架，既能同时建模离散拓扑与连续几何、处理拓扑/几何歧义与非流形结构（开放曲面、复合实体），又能显著超越级联扩散的推理效率？


## 方法详解

### Bottom-up B-Rep 表示（核心）
把 B-rep 形式化为 M=(V, E, C, F)：V 为 3D 顶点集，E 为顶点连接（拓扑边），C 为边的几何曲线嵌入，F 为面集（含边界 wire 与曲面几何）。
- **拓扑结构**：图 G=(V, E)，从中提取 **chord-free cycles（无弦环）** Γ，再识别用于构造面的边界环 Ω，分为外环 Ω⁺ 与内环 Ω⁻（内环归属最近包含它的外环，用最小有向包围盒判断）。
- **几何结构**：边 e_ij 经映射 φ 变成曲线 ζ_ij（每条边均匀采样 t 点）；多条曲线拼成 wire ψ(ω)；面 f_i=(外环 wire, 内环 wires, 曲面控制点 p_s)，控制点取自原曲面参数中心 (u_mid, v_mid) 的采样位置。

### Stitching Pipeline（缝合流程）
顶点集 V → 学习连接得边集 E → 构造拓扑图 G → 提取 chord-free cycles → 识别 boundary loops → 分外环/内环 → 曲线几何映射得 C → 基于外环采样点预测面控制点 → 构造面集 F → 用 pythonOCC（OpenCASCADE 的 Python 绑定）合成最终 B-rep。

### 几何模块（三个 Transformer）
1. **顶点生成**：Transformer decoder，顶点按 z-y-x 字典序排序展平为 1D 序列，用 `<EOS>` 支持变长；每坐标为 6-bit 量化值，输出坐标类别分布、teacher forcing 训练；同时生成主顶点与用于消歧的辅助顶点。
2. **曲线几何**：Transformer encoder 学映射 φ，每条边采 8 点，预测每点的空间偏移（Δx,Δy,Δz）把直线边弯成曲线；4 层 pre-norm Transformer block，MSE 损失。
3. **面几何**：以拓扑模块输出的外环为输入做 N-sided surface filling，环上采 t 点，预测从环几何中心到面控制点的单个三维偏移；结构与曲线网络类似但只输出一个 offset。

### 拓扑模块（三个判别器）
1. **顶点连接**：Transformer encoder 编码顶点为 H_v，对所有 i<j 的顶点对拼接特征，MLP + sigmoid 预测每条候选边概率；因 B-rep 连接极稀疏，用加权二元交叉熵平衡正负样本。
2. **边界环识别**：对每个 chord-free cycle 采样 t 点，Transformer 二分类器判断哪些 cycle 应保留为 boundary loop（替代不可靠的「按环长度贪心」策略，尤其在歧义场景）。
3. **内外环分类**：与环识别同结构，判断每个 boundary loop 是内环还是外环。

### 训练与数据
- 数据集：DeepCAD、ABC、Furniture B-Rep（10 类家具）；沿用 BrepGen 数据划分，过滤顶点数超限（DeepCAD/ABC >64、Furniture >128）与有歧义的样本，测试集不过滤。
- 实现：4× RTX A6000，PyTorch；顶点生成 18 层 self-attention，连接处理 12 层，其余 4 层，8 heads，Adam，gradient clip 1.0。
- 除顶点生成网络外，其余网络作为「判别器」使用；对比实验不用 auto-decoder；环识别默认用贪心算法。

## 实验关键数据

**无条件生成（Table 1，MMD/JSD ×10²）**

| 数据集 | 方法 | COV↑% | MMD↓ | JSD↓ | Novel↑% | Unique↑% | Valid↑% |
|---|---|---|---|---|---|---|---|
| DeepCAD | DeepCAD | 65.46 | 1.29 | 1.67 | 87.4 | 89.3 | 46.1 |
| DeepCAD | SolidGen | 71.03 | 1.08 | 1.31 | 99.1 | 96.2 | 60.3 |
| DeepCAD | BrepGen | 73.87 | 1.04 | 1.28 | **99.8** | 99.7 | 62.9 |
| DeepCAD | **Ours** | **77.12** | **1.00** | **1.23** | 97.4 | **99.8** | **64.9** |
| ABC | BrepGen | 57.92 | 1.35 | 3.69 | **99.7** | 99.4 | **48.2** |
| ABC | **Ours** | **69.00** | **1.24** | **2.00** | 93.9 | **99.3** | 46.8 |

DeepCAD 上 COV 比此前 SOTA 提升 4.4%，ABC 上提升 19.1%，MMD/JSD 均更优；Novel 略低但仍具竞争力，Unique/Valid 与 BrepGen 相当并优于 SolidGen（ABC 的 Valid 46.8 略低于 BrepGen 48.2）。

**生成效率（Table 2，秒/sample，RTX A6000）**

| 数据集 | 方法 | 几何 | 拓扑 | 后处理 | 总计 |
|---|---|---|---|---|---|
| DeepCAD | BrepGen | 1.611 | 12.928 | 1.731 | 16.270 |
| DeepCAD | **Ours** | 0.011 | 0.006 | 0.004 | **0.021** |
| ABC | BrepGen | 4.722 | 8.795 | 1.459 | 14.976 |
| ABC | **Ours** | 0.011 | 0.006 | 0.006 | **0.023** |

约 **775×（DeepCAD）/ 651×（ABC）** 加速——对大规模 CAD 生成或实时交互意义重大。

**其他能力**：类条件生成（10 类家具，用 learned class embedding 作 sequence start）；B-Rep 自动补全（输入 partial faces 补成完整 B-rep）；定性上比 BrepGen 更能表达曲线/曲面、能生成含 singular vertices 的模型。

**失败案例**：非水密形状、自相交曲面、控制点有限导致的曲面过度变形/不合理。

## 亮点与洞察
1. **显式分离拓扑与几何模块**：不再是「学一个、猜另一个」，而是各自建模块、联合优化——各模块更聚焦、可解释性更强，这是它对 BrepGen/SolidGen 的核心差异。
2. **自底向上「缝合」贴合原生数据结构**：顶点→曲线→环→面，用 chord-free cycle + 学习式环识别/内外环分类来建拓扑，比「按环长度贪心」更鲁棒；这种「表示贴合数据固有层级」的设计能给生成带来先天约束。
3. **前馈判别器换掉级联扩散 → 775× 提速**：只有顶点生成是自回归/生成式，其余都是前馈判别网络，推理极快——效率提升对 CAD 生成的实用化（实时交互、大规模生成）是关键。
4. **支持开放曲面与复合实体**：突破了 BrepGen 的 closed-manifold 限制，能处理屋顶（开曲面）、家具（多组件复合实体），泛化面更广。
5. **歧义验证做得很扎实**：专门造 toy dataset 验证同顶点集对应多拓扑、同 wireframe 对应多面配置、同端点对应多曲线、同环对应多曲面——直面 B-rep 生成的本质困难。

## 局限与展望
- 六网络架构虽可解释，但带来误差传播与架构开销；
- 顶点两两连接预测随顶点数平方增长，限制大规模模型效率；
- 拓扑模块不保证结果一定水密、无自相交（Valid 未达 100%）；
- 面表示只用 boundary loop + 单个控制点，难捕捉复杂曲面，可能过度变形；
- 生成能力主要靠顶点网络，后续网络本质是判别式——完全生成式 pipeline 有望进一步提升。

## 相关工作与启发
- **vs SolidGen（拓扑为主 + CAD 先验补几何）**：Stitch-A-Shape 联合建模拓扑与几何、支持自由曲面，不依赖固定曲线/曲面类别；
- **vs BrepGen（几何为主 + 节点去重补拓扑，级联扩散）**：显式分离两模块、前馈判别器替代级联扩散，COV 更高（DeepCAD 77.12 vs 73.87、ABC 69.00 vs 57.92）、快约 775×，且支持开放曲面/复合实体；
- **vs BrepGPT（同组后续）**：后者用 Voronoi Half-Patch 把 B-rep 拍成统一局部单元、单阶段自回归，而 Stitch-A-Shape 是分级缝合、顶点阶段自回归其余前馈。

## 与我的研究方向的关联
Stitch-A-Shape 对 CAD 生成与编辑的价值在「拓扑-几何显式解耦」：把离散拓扑（哪些面/边相连、内外环）与连续几何（顶点/曲线/曲面控制点）分开建模，让编辑可以精准作用于一侧——比如只改几何控制点做形状微调、或只改环结构做拓扑重设计，而不互相干扰。它的自底向上缝合表示与面级控制点为「改一个面、其余不动」的局部编辑提供了天然粒度；支持自由曲面与复合实体，也让它能覆盖更真实的工业 CAD 件。局限正好点出后续方向：面表示只有单控制点、拓扑不保证水密——这正是更精细曲面表示与有效性约束可以改进的地方。

## 评分
8.5/10 — 拓扑-几何解耦 + 缝合表示 + 前馈加速的组合很有辨识度，效率提升惊人、实验与歧义验证扎实；局限在六网络误差传播、顶点对平方复杂度与有效性保证不足。

## 相关论文
- [BrepGPT: Voronoi Half-Patch 单阶段自回归 B-rep 生成](../others/brepgpt_autoregressive_b_rep_generation_with_voronoi_half_patch.md)
- [BrepGen: 结构化潜在几何的 B-rep 扩散生成](brepgen_a_b_rep_generative_diffusion_model_with_structured_latent.md)
- [SolidGen: 直接 B-rep 合成的自回归模型](../others/solidgen_an_autoregressive_model_for_direct_b_rep_synthesis.md)
- [HoLa: 整体潜在表示的 B-rep 生成](hola_b_rep_generation_using_a_holistic_latent_representation.md)
- [Flatten the Complex: k-Cell 粒子联合 B-rep 生成](flatten_the_complex_joint_b_rep_generation_via_compositional_k_cell.md)
