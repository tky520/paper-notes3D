---
title: >-
  [论文解读] Atlas3D: 面向仿真与制造的物理约束自支撑 Text-to-3D
description: >-
  [NeurIPS 2024][物理约束3D生成][UCLA/Chenfanfu Jiang组] 针对 SDS 类 text-to-3D 只顾视觉真实、生成物体在重力/接触/摩擦下会倾倒的问题，提出 Atlas3D：可微分仿真损失 + 物理启发正则，作为现有框架的 refinement 或后处理模块，生成能自立(self-supporting)的 3D 模型。TRD 0.060 vs Magic3D 0.389；用户研究中稳定数 3–4/8 vs baseline 0–1/8；扰动角 0.08 下稳定率 0.40 vs 0.23。
tags:
  - "NeurIPS 2024"
  - "物理引导的3D生成与编辑"
  - "物理约束生成"
  - "自支撑"
  - "可微分仿真"
  - "SDS"
  - "Text-to-3D"
  - "3D打印"
  - "UCLA"
---
# Atlas3D: Physically Constrained Self-Supporting Text-to-3D for Simulation and Fabrication

**会议**: NeurIPS 2024
**arXiv**: [2405.18515](https://arxiv.org/abs/2405.18515)
**代码**: 项目页见论文（UCLA Chenfanfu Jiang 组）
**领域**: 物理约束 3D 生成 / 可微分仿真 / Text-to-3D
**关键词**: Atlas3D, self-supporting, standability, differentiable simulation, SDS, 接触与摩擦, 3D 打印, MPM

## 一句话总结
UCLA Chenfanfu Jiang 组提出 Atlas3D——把**可微分仿真损失 + 物理启发正则**注入现有 SDS 类 text-to-3D 框架（作为 refinement 或后处理模块），让生成模型满足重力、接触、摩擦下的稳定性，产出可自立（self-supporting）的 3D 资产，无需支撑即可 3D 打印、可直接在 ABD 等仿真器中稳定站立。TRD 0.060（Magic3D 0.389），用户研究稳定数 3–4/8（baseline 0–1/8），且不牺牲文本对齐（CLIP 25.36 vs 25.78）。

## 背景与动机
扩散/SDS 驱动的 text-to-3D（DreamFusion、Magic3D 等）已能生成视觉逼真的形状与外观，但**普遍缺乏物理感知**：生成物体放进物理仿真器或直接 3D 打印时往往倾倒。而"能自立"是真实人造物（手办、玩具、家具）的默认属性，在具身 AI、机器人交互、游戏、家庭打印中是硬性需求——不稳定的模型必须人工筛选、后处理或加支撑，成本很高。

现有物理约束尝试有明显缺口：LLM 做室内布局/家具摆放（Yang 等）、PhyScene 的碰撞与可达性约束只处理"不碰撞"这类简单空间约束；Mezghanni 等用 Bullet 标注训练神经稳定性预测器、Wang 等用 CFD 算车辆阻力引导流线型生成——都是**间接**引入仿真，预测器与真实物理之间存在误差放大，且不可端到端优化几何。

## 核心问题
如何在**不重写生成框架**的前提下，让 text-to-3D 生成的几何满足重力、接触、摩擦下的静力稳定性，且保持视觉/文本质量不退化？

## 方法详解

### 整体思路
Atlas3D 定位为一个**可插拔模块**：既可嵌入生成过程做 refinement，也可对已有生成结果做 post-processing。核心是在 SDS 损失之外，增加一个**基于可微分仿真的稳定性损失**，外加物理启发正则项。

### 关键设计
1. **可微分仿真稳定性损失（核心）**：
   - 借可微分物理仿真对生成的几何做"放置—释放"测试，让重力、接触、摩擦真正参与梯度回传；
   - 直接优化几何本身（而非训练一个稳定性预测器再间接引导），避免代理模型的误差。
2. **物理启发正则**：
   - 与仿真损失配合，约束接触区域、质量分布等，抑制优化过程中的病态解（例如把物体压扁、钻地）。
3. **与 SDS 兼容**：
   - 作为 refinement / post-processing 两种模式接入，不要求替换底层 text-to-3D 骨干；
   - 视觉项（SDS/CLIP）与物理项联合优化，追求"好看且站得住"。

### 评估协议
- 在 MuJoCo/ABD 等仿真器中做"落地释放"测试，统计稳定率与倾倒角；
- 引入 **TRD（Toppling Rate/Distance 类指标）** 衡量倾倒；
- 用扰动角 θ_max（0–0.08）测试鲁棒性；
- GPT-4o Elo + 用户研究评估视觉偏好，CLIP 分数评估文本对齐。

## 实验关键数据

**物理鲁棒性（扰动角 θ_max 下的稳定率）**

| 扰动角 θ_max | 0 | 0.01 | 0.02 | 0.04 | 0.08 |
|---|---|---|---|---|---|
| w/ stability loss | 1 | 1 | 0.99 | 0.69 | **0.40** |
| w/o stability loss | 1 | 0.97 | 0.71 | 0.62 | 0.23 |

> 大扰动下优势最明显：θ=0.02 时 0.99 vs 0.71，说明稳定性损失带来的是**鲁棒裕度**而非仅在理想条件下站住。

**与 Magic3D 的视觉/物理综合对比**

| Metrics | Ours (Atlas3D) | Magic3D |
|---|---|---|
| TRD ↓ | **0.060** | 0.389 |
| CLIP ↑ | 25.356 | 25.781 |
| Elo (GPT-4o) ↑ | 970.774 | 1029.226 |

> TRD 大幅下降（约 85%），CLIP 基本持平——物理稳定性提升几乎不牺牲文本对齐；GPT-4o Elo 略低，反映"稳"与"好看"仍有轻微权衡。

**用户研究（8 个物体，稳定计数）**

| 方法 | Broccoli | Egg | Horse | Kangaroo | Konan | Mannequin | Snowboarding | Ultraman |
|---|---|---|---|---|---|---|---|---|
| Baseline | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| Ours | 3 | 4 | 3 | 4 | 4 | 4 | 3 | 4 |

> Baseline 几乎全倒，Atlas3D 让多数物体稳定站立。真实 3D 打印与 ABD 仿真中同样验证。

## 亮点 / 我学到了什么
- **物理约束应作为可插拔模块**：不重写生成器，而是以 refinement/post-processing 方式注入——工程落地成本极低，这个"模块化解耦"思路非常值得借鉴。
- **可微分仿真 vs 稳定性预测器**：直接让仿真参与梯度，避免训练代理预测器带来的误差累积；代价是必须依赖可微分仿真器。
- **鲁棒性要主动测**：θ_max 扰动实验揭示"静态能站"与"抗扰能站"是两回事——评估协议本身也是贡献。
- **物理指标与视觉指标要一起报**：TRD 改善但 Elo 略降，诚实地暴露了权衡，比只报单一指标更有说服力。

## 局限与展望
- 依赖可微分仿真器，速度慢、数值稳定性受限（DSO 论文正是针对这点提出用非可微分仿真反馈训练生成器）。
- 面向"站立稳定"这一较窄的物理属性，不涉及材料力学强度、受力变形、运动学。
- 用户研究仍有一定主观性；8 个物体的规模偏小。
- 3D 打印验证以展示为主，缺大规模定量打印成功率统计。

## 与相关工作的对比
- **vs Magic3D/SDS 类**：Atlas3D 加入物理稳定性约束，TRD 0.060 vs 0.389，视觉基本不退化。
- **vs PhyScene / LLM 布局**：后者只处理碰撞/可达性等简单空间约束，Atlas3D 处理重力—接触—摩擦的连续物理。
- **vs 神经稳定性预测器（Mezghanni 等）**：Atlas3D 直接可微分仿真，不引入代理预测误差。
- **vs DSO（后续工作）**：DSO 用非可微分仿真打分 + DPO/DRO 微调生成器，训练后推理零额外成本；Atlas3D 仍需在测试时做仿真优化。

## 与我的研究方向的关联
- **直接对应我的"生成—仿真—优化"链路**：Atlas3D 的"可微分仿真损失注入生成"与我在 DSO-v2 中用 fTetWild + CalculiX 做结构强度反馈、优化家具几何的链路是同一范式，差别在它用可微分 MPM、我用 FEA 求解器。
- **模块化解耦思路**：把物理约束做成 refinement/post-processing 模块，对我的"生成模型 + 结构优化器"两阶段 pipeline 有直接工程价值——可以不动 TRELLIS，只在几何后处理阶段接结构优化。
- **鲁棒性评估启发**：我在评估家具结构时也应加入"扰动/偏载"测试（如不同载荷位置、地面倾斜），而不是只看单一工况下的最大应力。
- **C3D4 / CalculiX 的定位**：Atlas3D 用可微分仿真换梯度，我用的 CalculiX 是非可微求解器——这恰好引出 DSO 的解决思路（用仿真分数做偏好/奖励对齐），是我后续 DPO 数据 pipeline 的关键参考。

## 评分
- 新颖性: ⭐⭐⭐⭐ 可微分仿真损失 + 物理正则做自支撑 text-to-3D，模块可插拔
- 实验充分度: ⭐⭐⭐⭐ 扰动鲁棒性 + 用户研究 + 仿真/打印双重验证
- 写作质量: ⭐⭐⭐⭐ NeurIPS 2024，物理与视觉指标并列呈现
- 对我的价值: ⭐⭐⭐⭐⭐ 与"生成+结构仿真优化"范式高度同构，是我方法的直接前身参照

## 相关论文
- [\[ICCV 2025\] DSO: Aligning 3D Generators with Simulation Feedback](../ICCV/dso_aligning_3d_generators_with_simulation_feedback_for_physical.md)
- [\[NeurIPS 2024\] Physically Compatible 3D Object Modeling from a Single Image](physically_compatible_3d_object_modeling_from_a_single_image.md)
- [\[NeurIPS 2025\] PhysX-3D: Physical-Grounded 3D Asset Generation](physx_3d_physical_grounded_3d_asset_generation.md)
- [\[ICCV 2023\] ControlNet: Adding Conditional Control to Diffusion Models](../ICCV/adding_conditional_control_to_text_to_image_diffusion_models_controlnet.md)
