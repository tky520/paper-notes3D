---
title: >-
  3D生成与编辑 · AAAI 论文汇总 · 8 篇论文解读
description: >-
  8 篇 AAAI（AAAI）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、实验关键数据与局限展望。
tags:
  - "AAAI"
  - "3D生成与编辑"
  - "论文解读"
  - "论文笔记"
item_list:
  - u: "scenefabric_compiling_language_into_executable_dynamic_scenes/"
    t: "SceneFabric: Compiling Language into Executable Dynamic Scenes"
  - u: "tracecad_trace_guided_repair_for_agentic_cad_generation/"
    t: "TraceCAD: Trace-Guided Repair for Agentic CAD Generation"
  - u: "cad_rl_from_intent_to_execution_multimodal_chain_of_thought/"
    t: "CAD-RL: From Intent to Execution — Multimodal Chain-of-Thought Reinforcement Learning for Precise CAD Code Generation"
  - u: "densicrafter_physically_constrained_generation_and_fabrication_of_self/"
    t: "DensiCrafter: Physically-Constrained Generation and Fabrication of Self-Supporting Hollow Structures"
  - u: "nurbgen_high_fidelity_text_to_cad_generation_through_llm_driven_nurbs/"
    t: "NURBGen: High-Fidelity Text-to-CAD Generation through LLM-Driven NURBS Modeling"
  - u: "recad_reinforcement_learning_enhanced_parametric_cad_model_generation/"
    t: "ReCAD: Reinforcement Learning Enhanced Parametric CAD Model Generation with Vision-Language Models"
  - u: "cad_gpt_synthesising_cad_construction_sequence_with_spatial_reasoning/"
    t: "CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning-Enhanced Multimodal LLMs"
  - u: "mamba_cad_state_space_model_for_3d_computer_aided_design_generative/"
    t: "Mamba-CAD: State Space Model For 3D Computer-Aided Design Generative Modeling"
item_total: 8
---

# 🤖 AAAI

**3D生成与编辑** · **8** 篇论文解读 · AAAI

📌 **同领域跨会议浏览：** [🎨 SIGGRAPH (17)](../SIGGRAPH/index.md) · [📷 CVPR (26)](../CVPR/index.md) · [🔬 ICLR (10)](../ICLR/index.md) · [🧪 ICML (7)](../ICML/index.md) · [🧠 NeurIPS (13)](../NeurIPS/index.md) · [📹 ICCV (7)](../ICCV/index.md) · [👁️ ECCV (3)](../ECCV/index.md) · [📂 others (26)](../others/index.md)

## 全部论文（8 篇）

### 命令序列生成 { #c2 }

<span class="pn-year">2025</span> · **[CAD-GPT: Synthesising CAD Construction Sequence with Spatial Reasoning-Enhanced Multimodal LLMs](cad_gpt_synthesising_cad_construction_sequence_with_spatial_reasoning.md)** : 上海交大提出 CAD-GPT——空间推理增强的多模态大模型，接受单张图像或文本描述生成 CAD 建造序列；核心创新是"3D 建模空间机制"，把 3D 空间位置和草图平面旋转角用空间展开机制映射到 1D 语言特征空间、并把 2D 草图坐标离散到平面空间，从而精确确定空间起点、草图朝向和 2D 坐标，整体超越现有 SOTA。

<span class="pn-year">2025</span> · **[Mamba-CAD: State Space Model For 3D Computer-Aided Design Generative Modeling](mamba_cad_state_space_model_for_3d_computer_aided_design_generative.md)** : 复旦提出 Mamba-CAD——针对工业 CAD 零件"细粒度复杂、需要更长的参数化序列才能定义"这一瓶颈（DeepCAD 平均序列长仅 15、含大量长方体圆柱体），用 **Mamba 状态空间模型**而非 Transformer 建编码器—解码器，以 CAD 序列重建做自监督预训练（Compress Block 把特征从 256 维压到 64 维使隐表示可被 GAN 学），再冻结编码器、用一维潜空间 WGAN 生成假隐表示、最后经冻结的解码器还原为参数化 CAD 序列；配套构建 **77,078 个 CAD 模型**的新数据集（过滤 DeepCAD 短序列 + 用 Onshape FeatureScript 解析 ABC 工业模型，平均序列长 **38**、最大 **128**），重建任务命令准确率 **99.96%**、参数准确率 **99.93%**、无效率降至 **5.41%**、长度 ≥60 的有效序列比例 **85.18%**（DeepCAD 51.82%），随机生成有效序列平均长 **36.75**、JSD **4.28**（DeepCAD 8.93），消融显示把 Mamba 换成 Transformer 会使有效平均长从 38.91 掉到 26.93。

### LLM 生成代码 { #c3 }

<span class="pn-year">2027</span> · **[SceneFabric: Compiling Language into Executable Dynamic Scenes](scenefabric_compiling_language_into_executable_dynamic_scenes.md)** : 上海交大与中科院软件所提出 SceneFabric——针对动态场景生成"演化语义是隐式的、无法独立检查与验证"的表示鸿沟，提出**不训练任何模型**，把自然语言编译成 **Scene Evolution Program（SEP）**这一显式可执行表示（场景结构：实体 / 空间属性 / 物理属性；场景演化：语义事件 / 持续状态 / 状态转换 / 行为控制器 / 终止条件），再由**混合逻辑—物理运行时**通过"事件提升"（把物理接触提升为符号事件）与"动作下降"（把符号行为下降为物理动作）执行，并产出结构化执行轨迹供轨迹引导的批评器自我修正；在 SceneFabric-Bench（120 场景 6 类）上完整执行成功 **110/120**，比最强基线 Scene Language 的 **63/120 高 39.2 个百分点**，反事实编辑 36/36 全对，并揭示**视觉合理的场景经常违反可执行语义**。

<span class="pn-year">2027</span> · **[TraceCAD: Trace-Guided Repair for Agentic CAD Generation](tracecad_trace_guided_repair_for_agentic_cad_generation.md)** : TraceCAD 用持久执行轨迹定位可执行 CAD 程序的缺陷，在依赖区域内试补丁并验证几何保留，在 DeepCAD 派生的 1K 文本测试集上把 IoU 从最强对比基线的 0.3610 提高到 0.3837。

<span class="pn-year">2026</span> · **[CAD-RL: From Intent to Execution — Multimodal Chain-of-Thought Reinforcement Learning for Precise CAD Code Generation](cad_rl_from_intent_to_execution_multimodal_chain_of_thought.md)** : 提出 CAD-RL——针对"把人类设计意图翻译成可执行 CAD 代码"需要**逻辑推理、语法正确、数值精确**三重能力，而通用 VLM 三样都不足的问题，用**多模态 CoT Cold Start 冷启动 + 目标驱动 RL 后训练**两段式：冷启动让模型学会"设计意图 → 长程推理 → CadQuery 代码"的两段式生成格式；RL 阶段用三个任务专属奖励——**可执行性奖励作为乘法门控**（代码跑不起来则几何与语义奖励全部屏蔽）× 几何准确度奖励（体积 IoU）× 外部评估奖励（GPT-4o 评功能语义），再配三项稳定化策略（Trust Region Stretch 放宽 PPO clip 边界到 0.6/1.8 防止过早收敛、Precision Token Loss 对数值参数 token 加权、Overlong Filtering 把截断样本从奖励计算中直接剔除）；在配套发布的 **ExeCAD 数据集（16,540 例）**上，结构化设计语言输入下达到 **IoU 78.7%、Mean CD 15.21、Median CD 0.63、可执行率 98.83%**（对照 CAD-Coder 的 70.4 / 29.63 / 1.02 / 95.44），自然语言输入下 IoU 72.3%、可执行率 99.63%。

<span class="pn-year">2026</span> · **[NURBGen: High-Fidelity Text-to-CAD Generation through LLM-Driven NURBS Modeling](nurbgen_high_fidelity_text_to_cad_generation_through_llm_driven_nurbs.md)** : DFKI 提出 NURBGen——首个用非均匀有理 B 样条（NURBS）从文本直接生成高保真 3D CAD 的框架：微调 LLM 把自由文本翻译为含 NURBS 曲面参数（控制点、节点向量、次数、有理权重）的 JSON，用 Python 直接转 B-Rep；提出混合表示（未修剪 NURBS + 解析基元）稳健处理修剪曲面/退化区域并降低 token 复杂度；构建 partABC 子集并自动标注，几何保真与尺寸精度超以往方法。

<span class="pn-year">2026</span> · **[ReCAD: Reinforcement Learning Enhanced Parametric CAD Model Generation with Vision-Language Models](recad_reinforcement_learning_enhanced_parametric_cad_model_generation.md)** : 复旦大学提出 ReCAD——用强化学习引导预训练大模型（PLM）从多模态输入生成精确参数化 CAD：仅靠简单功能接口（如点坐标）就能涌现复杂 CAD 操作（阵列复制、镜像）；先用参数化代码微调 VLM 获得基础生成能力，再提出"以参数化代码作引导"的 RL 策略增强推理，并用层次化基元学习在统一奖励（几何精度+语义保真）下渐进习得结构化组合技能，在 text/image-to-CAD 达 SOTA，图像到 CAD 的平均 Chamfer 距离从 73.47 降到 29.61（分布内）、272.06 降到 80.23（分布外）。

### 物理可行性 { #c6 }

<span class="pn-year">2026</span> · **[DensiCrafter: Physically-Constrained Generation and Fabrication of Self-Supporting Hollow Structures](densicrafter_physically_constrained_generation_and_fabrication_of_self.md)** : 中科大与 IDEA 提出 DensiCrafter——针对 3D 生成模型只管外观、不管能不能造、能不能站住的问题，把 TRELLIS 生成的粗体素网格重新解释为**连续密度场**并在其上做可微优化：三个**免仿真**的物理约束损失（质心对齐底部支撑区质心 / 最大化底部接触面积 / 降低质心高度）加一个质量正则，在受限优化域内挖掉内部材料、保留原始外表面，再从密度场分出实体与空腔、用 TRELLIS 重建外表面 + Marching Cubes 提取内表面拼成可打印的中空结构；text-to-3D 上**减重 43%、直立成功率升至 92.7%、平均倾角降到 5.48°**，几何保真几乎无损（F-score 0.9988、CD 0.0081），生成只比 TRELLIS 慢约 4.8 秒而比 Atlas3D 的逐对象仿真快约 60 倍，且**无架构改动即可插进 TRELLIS / DSO / DPO**。
