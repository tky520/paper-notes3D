# -*- coding: utf-8 -*-
"""按「解决什么问题」给论文聚类。

papers 里写的是笔记 slug 的**前缀**（保证唯一即可），build.py 会解析成完整 slug，
并校验全部论文每篇恰好归入一个簇（漏掉或重复都会直接报错）。
"""

CLUSTERS = [
    {
        "title": "B-rep 直接生成：如何同时保证拓扑有效与几何精确",
        "problem": "让模型产出精确连续几何的同时满足离散拓扑约束。",
        "summary": "趋势有三条。一是**表示收敛**：从早期分层多结构转向统一表示（单一 token / 单一潜在 / 连续场），减少级联误差与训练推理失配；表示路线也随之分化——有的把离散拓扑写成可微的连续场，有的保留原生参数曲面以维持 CAD 语义与可编辑性。"
                   "二是**拓扑合法性的保证位置出现分化**：一派让表示本身保证有效，一派先生成几何再把拓扑交给后处理推导（换取几何自由与可编辑），一派把拓扑与几何解耦、各用最适合的方法——三条路各有代价，不少工作横跨两条。"
                   "三是**目标从「有效率」升级为「生成即可用」**：早期比拼有效率与速度，近两年更关注可微约束、原生 CAD 语义、推理时扩展与跨模态编辑，为后续对齐与下游可用性铺路。",
        "limitation": "缺乏参数化构造历史（Construction History）和设计意图语义，导致无法像传统 CAD 建模那样进行基于特征、约束和参数的工程级编辑。",
        "papers": ["solidgen_", "brepgen_", "hola_", "brepgpt_", "brepdiff_", "dtgbrepgen_",
                   "b_rep_distance_functions", "brepgiff_", "autobrep_", "brepvgae_", "hifi_brep_",
                   "autoregressive_generation_with_b_rep", "tg_diff_",
                   "dualbrep_", "autoregressive_b_rep_shape_generation_with_parametric_surfaces_paracad",
                   "flatten_the_complex_", "brepforge_", "stitch_a_shape_",
                   "pp_brep_", "brepllm_"],
    },
    {
        "title": "文本 / 多模态 → 参数化 CAD 序列：如何让模型听懂设计意图",
        "problem": "使用命令序列有效地表示复杂的CAD模型。",
        "summary": "趋势有三条。一是**生成范式升级**：从自回归预测命令序列，转向用 LLM 理解设计意图、再生成序列或代码——LLM 的语义能力成为入口。"
                   "二是**表示下沉**：从粗糙的命令 token 转向图元级分词与原生 CAD 语义，突破预设操作集的表达力上限。"
                   "三是**条件扩展与数据规模化**：输入从文本扩展到图像/点云，输出趋向工业标准格式；数据靠合成标注与大规模程序集撑起，"
                   "但语义对齐仍依赖合成标注，「为什么这么设计」的设计意图几乎没人建模。",
        "limitation": "数据集稀缺、命令类型/参数种类有限，表达能力受限于预设操作集",
        "limitation_label": "存在的不足",
        "papers": ["deepcad_", "text2cad_", "cad_llama_", "text_to_cad_generation_through",
                   "cad_gpt_", "gencad_", "cad_tokenize", "cadmium_", "freecad_", "cadfs_", "img2cadseq_",
                   "learning_hierarchical_and_geometry_aware", "plan_then_act_", "pointer_cad_v2",
                   "pointer_cad_unifying"],
    },
    {
        "title": "让 LLM 写出能跑、几何正确的 CAD 代码",
                "problem": "使用python代码有效地表示复杂的CAD模型。",
        "summary": "趋势有三条。一是**从「一次生成」转向「执行—验证—反馈」闭环**：模型写出的程序由 CAD 内核执行、用几何与视觉反馈发现错误再迭代修正，"
                   "工具调用、自精化、多智能体分工（规划—编码—审查）都是这一思路的展开。"
                   "二是**监督信号从「像不像参考形状」转向「可执行 + 几何有效 + 参数精确」**：引入强化学习做几何奖励优化，"
                   "并让模型在生成时能引用 B-rep 图元（解决倒角圆角等需要选面选边的高级操作）。"
                   "三是**数据从人工标注转向自动合成**：用 agent 在带反馈的 CAD 环境里自举出大规模可执行程序，替代稀缺的人工标注与构造历史数据。",
        "limitation": "数据集稀缺、模型在预测时对细粒度特征的感知不足",
        "limitation_label": "存在的不足",
        "papers": ["cad_coder_text_to_cad", "cad_assistant_", "seek_cad_", "recad_", "nurbgen_",
                   "towards_high_fidelity_cad_generation", "cad_designer_", "multi_agent_cad_code",
                   "rlcad_", "gift_", "zero_to_cad_", "tracecad_", "multimat_"],
    },
    {
        "title": "CAD 编辑：如何只改该改的地方",
        "problem": "**让全局生成模型支持有界、局部、且不破坏未编辑部分身份与约束的修改**。",
        "summary": "趋势有三条。一是**编辑粒度不断下沉**：从序列级重写，到定位待改区域再局部填充，再到直接选中面/边等几何实体、"
                   "乃至在 B-Rep 潜在空间里编辑——编辑单元从整条命令序列细化到实体，甚至不再依赖构造历史（支持自由曲面）。"
                   "二是**「改一处、其余不变」的约束越来越显式**：用层级 mask、局部部件 mask、拓扑结构图、指针机制等手段锁定要改的位置，"
                   "保证未编辑部分身份不被破坏。"
                   "三是**评价标准从形状相似推进到尺寸精确**：早期只求形似，近两年开始要求参数与尺寸的工程级精确，"
                   "并让生成与多轮编辑统一进同一框架。",
        "limitation": "停留在单零件且编辑类型受预设操作集/数据覆盖限制",
        "limitation_label": "存在的不足",
        "papers": ["flexcad_", "geocad_", "cad_editor_", "cad_refiner_", "b_repler_"],
    },
    {
        "title": "逆向工程：照片 / 点云 → 可编辑 CAD",
        "problem": "从照片 / 点云逆向恢复可编辑的参数化 CAD 模型。",
        "summary": "趋势有三条。一是**输入从点云扩展到图像**：从早期依赖高质量扫描点云，转向单张图像、多视图图像直接重建。二是**输出从 B-rep 走向可执行程序**：既能输出水密 B-rep，也能直接生成 CadQuery 代码——后者可编辑、可验证、可读。三是**核心难点集中在两处**：合成训练数据与真实输入的域差距，以及参数解码成实体不可微——分别用几何编码器 + DPO、拓扑保持提取等手段应对。",
        "limitation": "真实数据缺 CAD 标注、合成到真实的域差距仍难跨；参数解码不可微，端到端优化受限",
        "limitation_label": "存在的不足",
        "papers": ["cadcrafter_", "caddreamer_", "partcad_", "cad_recode_", "brepgaussian_",
                   "cad_coder_an_open_source"],
    },
    {
        "title": "物理可行性与可用性：让生成结果真的能用",
        "problem": "让生成结果在物理上站得住、动得了、能承重。",
        "summary": "趋势有三条。一是**物理约束的注入方式逐步前移**：从生成后修正（test-time 优化），到训练时对齐（用仿真器打分做 DPO/RL），再到把物理属性作为生成条件——推理成本越来越低。二是**覆盖的物理性质不断扩展**：从单物体的稳定性，扩展到多物体场景的接触与支撑、结构强度与可制造性、以及关节运动学。三是**数据成为胜负手**：物理属性数据集、关节化资产数据集、场景接触数据集陆续出现，但四类物理性质各用各的评测，尚无统一基准。",
        "limitation": "四类物理性质各用各的评测，尚无统一基准；物理评估不可微，反馈信号难直接传回生成器",
        "limitation_label": "存在的不足",
        "papers": ["atlas3d_", "physically_compatible_", "dso_", "mechstyle_", "physx_3d_", "physforge_",
                   "physcene3d_", "parse_",
                   "stress_relief_", "worst_case_structural", "stochastic_structural", "field_optimization_",
                   "articulate_anything_", "lam_", "particulate_", "instruct_particulate_",
                   "sketch2arti_", "articad_", "articraft_"],
    },
    {
        "title": "3D 资产（mesh / 纹理）生成：如何又快又好看",
        "problem": "从文本或单张图像快速生成高保真、带纹理的 3D 资产。",
        "summary": "趋势有三条。一是**生成速度从慢到快**：从逐样本 SDS 优化（分钟级），转向多视图扩散 + 前馈重建，做到秒级出 mesh。二是**表示从分散走向统一**：从 mesh / NeRF / 3DGS 等分散表示，收敛到统一的结构化潜在（可解码成多种表示）。三是**生成进入基础模型阶段**：参数规模与分辨率不断上探，瓶颈从「质量」转向「可用性」——物理可行性、可编辑性、下游可用成为新的关注点。",
        "limitation": "主要优化外观质量，缺物理可用性与可编辑性；输出多为 mesh 而非可编辑 CAD",
        "limitation_label": "存在的不足",
        "papers": ["richdreamer_", "instantmesh_", "unique3d_", "structured_3d_latents",
                   "hunyuan3d_", "kiss3dgen_", "native_and_compact_structured_latents", "sketchfacegs_",
                   "text_image_conditioned"],
    },

    {
        "title": "仿真加速：用代理模型替代昂贵求解器",
        "problem": "用代理模型替代昂贵求解器，让物理评估能进生成闭环。",
        "summary": "趋势有三条。一是**用代理模型直接预测物理场**：以点云或几何为输入，同时预测位移场、应力场、压力场等，把分钟级的 FEA/CFD 压到秒级（约两个数量级加速）。二是**从单次预测走向预算感知的闭环**：propose-evaluate-refine 式迭代，把高保真求解器的调用次数降下来。三是**从专用模型走向自然语言接口**：用 agent / MCP 把自然语言翻译成仿真命令，降低使用门槛。",
        "limitation": "代理模型精度受训练分布限制，新几何/新工况泛化有限；缺统一基准",
        "limitation_label": "存在的不足",
        "papers": ["point_deeponet_", "aeroagent_", "agentic_ai_for_conversational"],
    },


    {
        "title": "数据集与基础设施",
        "problem": "为 CAD / 3D 生成提供大规模、带语义标注的数据底座。",
        "summary": "趋势有三条。一是**从人工采集到程序化合成**：早期靠人工整理（ABC、PartNet、Fusion 360 Gallery、Objaverse），近两年转向用 agent 在 CAD 环境里自动合成可执行程序与标注。二是**从几何到设计意图**：从只给 B-rep / mesh，到补上真实人类设计序列与多层级文本描述。三是**规模与操作覆盖同步扩张**：数据量从万级到百万级，操作类型从 sketch+extrude 扩展到布尔/倒角/圆角/放样等真实设计词汇。",
        "limitation": "现有数据集缺设计意图与构造历史；合成数据与真实分布存在域差距",
        "limitation_label": "存在的不足",
        "papers": ["abc_", "partnet_", "fusion_360_gallery", "objaverse_"],
    },
    {
        "title": "通用基础方法（被上面各方向借用）",
        "problem": "为 3D / CAD 生成提供通用基础能力（序列建模、图文对齐、离散表示、微调与对齐）。",
        "summary": "趋势有三条。一是**序列建模是基石**：Transformer 让 CAD 序列、B-rep token 化成为可能。二是**图文对齐提供条件**：CLIP 式的对比学习与 ControlNet 式的条件注入，让文本/图像成为可控生成的输入。三是**离散表示与高效适配**：VQ-VAE 的离散码本是 CAD token 化的基础，LoRA 与 DPO 让大模型以低成本完成领域适配与偏好对齐。",
        "limitation": "通用方法未针对异构几何结构设计，直接迁移到 CAD 数据需额外适配",
        "limitation_label": "存在的不足",
        "papers": ["attention_is_all_you_need", "learning_transferable_visual_models",
                   "neural_discrete_representation", "lora_", "direct_preference_optimization",
                   "adding_conditional_control"],
    },
    {
        "title": "生成对齐与风格化",
        "problem": "把评价信号回传到生成器各阶段，让生成结果对齐目标。",
        "summary": "趋势有三条。一是**偏好反馈闭环**：先用末端评价做 DPO，再用优化后的模型输出重新构造偏好对去训练前一阶段，跨过阶段间不可微的鸿沟。二是**文本引导的注意力机制**：让顶点属性预测更贴合目标文本、收敛更快。三是**补齐基准**：提出对应的小规模评测集，让这类方法可比较。",
        "limitation": "方法尚处早期（仅两篇），跨阶段对齐的稳定性与泛化未验证",
        "limitation_label": "存在的不足",
        "papers": ["circular_dpo_", "x_mesh_"],
    },
    {
        "title": "综述与地图",
        "problem": "梳理领域脉络，回答哪些问题已解决、哪些仍是空白。",
        "summary": "趋势有三条。一是**3D 生成综述**：按「表示 → 生成范式 → 数据集 → 应用 → 开放挑战」梳理。二是**LLM for CAD 综述**：归纳六大应用方向，并梳理评估、数据集与工业映射。三是**数据驱动的智能 CAD 综述**：从数据集、CAD 表示、正逆向工程切入，指出 CAD 与 CAE 协同优化是未来趋势。",
        "limitation": "现有综述多按方法/应用切分，缺从「问题出发」的梳理",
        "limitation_label": "存在的不足",
        "papers": ["advances_in_3d_generation", "large_language_models_for_computer_aided",
                   "data_driven_intelligent_cad_survey"],
    },
]
