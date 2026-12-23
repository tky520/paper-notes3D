# -*- coding: utf-8 -*-
"""按「解决什么问题」给论文聚类。

papers 里写的是笔记 slug 的**前缀**（保证唯一即可），build.py 会解析成完整 slug，
并校验全部论文每篇恰好归入一个簇（漏掉或重复都会直接报错）。
"""

CLUSTERS = [
    {
        "title": "综述",
        "group": "综述与方法",
        "short": "综述",
        "problem": "梳理领域脉络，回答哪些问题已解决、哪些仍是空白。",
        "summary": "趋势有三条。一是**3D 生成综述**：按「表示 → 生成范式 → 数据集 → 应用 → 开放挑战」梳理。二是**LLM for CAD 综述**：归纳六大应用方向，并梳理评估、数据集与工业映射。三是**数据驱动的智能 CAD 综述**：从数据集、CAD 表示、正逆向工程切入，指出 CAD 与 CAE 协同优化是未来趋势。",
        "limitation": "现有综述多按方法/应用切分，缺从「问题出发」的梳理",
        "limitation_label": "存在的不足",
        "papers": ["advances_in_3d_generation", "large_language_models_for_computer_aided",
                   "data_driven_intelligent_cad_survey", "ai_driven_generation_of_3d_cad_models_a_survey"],
    },
    {
        "title": "B-rep 直接生成：如何同时保证拓扑有效与几何精确",
        "group": "表示与生成",
        "short": "B-rep 直接生成",
        "problem": "让模型产出精确连续几何的同时满足离散拓扑约束。",
        "summary": "趋势有三条。一是**表示收敛**：从早期分层多结构转向统一表示（单一 token / 单一潜在 / 连续场），减少级联误差与训练推理失配；表示路线也随之分化——有的把离散拓扑写成可微的连续场，有的保留原生参数曲面以维持 CAD 语义与可编辑性。"
                   "二是**拓扑合法性的保证位置出现分化**：一派让表示本身保证有效，一派先生成几何再把拓扑交给后处理推导（换取几何自由与可编辑），一派把拓扑与几何解耦、各用最适合的方法——三条路各有代价，不少工作横跨两条。"
                   "三是**目标从「有效率」升级为「生成即可用」**：早期比拼有效率与速度，近两年更关注可微约束、原生 CAD 语义、推理时扩展与跨模态编辑，为后续对齐与下游可用性铺路。"
                   "四是**多模态终于接进 B-rep**：CMT 用级联 MAR（先生成边、再以已生成边为条件生成曲面）显式捕获「边勾勒曲面」先验，"
                   "并用一个 cross-attention 拓扑预测器直接从紧凑 token 预测边-曲面邻接矩阵（256 个模型仅 0.038s，比 Point2CAD 后处理快 4200 倍），"
                   "配套发布带点云/文本/14 视图标注的 mmABC（1,353,251 个 B-rep）——此前这簇清一色单模态，多模态 + B-rep 是真空。"
                   "五是**「只需点级监督」打开百万级数据**：DreamCAD 把形状表示为 C0 连续的有理 Bézier 曲面片并做可微 tessellation，"
                   "于是 CAD 生成可以在无标注 3D 网格上训练；C0 连续用 flood-fill 去掉内部四边形、相邻片共享边界点来**结构化保证**而非几何优化，"
                   "配套 CADCap-1M（1100 万条 GPT-5 描述），ABC 点云条件 F1 92.12、文本条件 GPT 偏好 85.62%。"
                   "六是**表示本身的对称性问题被提出来**：SO3brep 指出 CAD 零件不以规范朝向存储，而世界系 B-rep 网络在旋转下会崩"
                   "（UV-Net 在 SolidLetters 上从 97.36 掉到 9.22），不变方案（LRF）又丢掉面间相对朝向——"
                   "首个在面邻接图上做 SO(3) 等变消息传递的 B-rep 网络用 Wigner D 矩阵 + Clebsch-Gordan 张量积解决了它，且参数量最少、标注稀缺时优势最大。",
        "limitation": "缺乏参数化构造历史（Construction History）和设计意图语义，导致无法像传统 CAD 建模那样进行基于特征、约束和参数的工程级编辑；有效率仍未饱和（级联 MAR 也只有 70% Valid），逐 token 自回归推理与高质量拓扑之间存在成本权衡；可微 tessellation 路线只到几何一步，完整拓扑恢复仍是开放问题；等变方法目前只到逐面预测，无法表达随输入旋转而旋转的量（如零件装配变换）",
        "papers": ["solidgen_", "brepgen_", "hola_", "brepgpt_", "brepdiff_", "dtgbrepgen_",
                   "b_rep_distance_functions", "brepgiff_", "autobrep_", "brepvgae_", "hifi_brep_",
                   "autoregressive_generation_with_b_rep", "tg_diff_",
                   "dualbrep_", "autoregressive_b_rep_shape_generation_with_parametric_surfaces_paracad",
                   "flatten_the_complex_", "brepforge_", "stitch_a_shape_",
                   "pp_brep_", "brepllm_", "abc_",
                   "cmt_a_cascade_mar_with_topology_", "dreamcad_scaling_multi_modal_cad",
                   "so_3_equivariant_learning_on_cad"],
    },
    {
        "title": "文本 / 多模态 → 参数化 CAD 序列：如何让模型听懂设计意图",
        "group": "表示与生成",
        "short": "命令序列生成",
        "problem": "使用命令序列有效地表示复杂的CAD模型。",
        "summary": "趋势有三条。一是**生成范式升级**：从自回归预测命令序列，转向用 LLM 理解设计意图、再生成序列或代码——LLM 的语义能力成为入口。"
                   "二是**表示下沉**：从粗糙的命令 token 转向图元级分词与原生 CAD 语义，突破预设操作集的表达力上限。"
                   "三是**条件扩展与数据规模化**：输入从文本扩展到图像/点云，输出趋向工业标准格式；数据靠合成标注与大规模程序集撑起，"
                   "但语义对齐仍依赖合成标注，「为什么这么设计」的设计意图几乎没人建模。"
                   "四是**序列长度成为新瓶颈**：工业零件细粒度复杂，需要更长的参数化序列才能定义，而 Transformer 的二次复杂度与既有数据集偏短偏简"
                   "（DeepCAD 平均长 15、最大 60）共同限制了这一簇的上限——Mamba-CAD 换用状态空间模型并把 ABC 用脚本反解成长序列，"
                   "把有效序列平均长从 27.78 抬到 36.75、长度≥60 的有效序列比例从 51.82% 抬到 85.18%。"
                   "五是**监督表示的粒度成为被研究的变量**：Intent2CAD 指出社区长期默认「原始 primitive 轨迹是唯一诚实的监督」是错的——"
                   "在基础模型、数据划分、文本指令与解码配置完全一致的前提下，只把目标代码从低层操作改写成语义特征（rect/slot/fillet/array）"
                   "与显式参数关系，无效率就从 2.39% 降到 0.22%、API 恢复达 99.96%，零样本意图保持编辑成功率从 41.80% 抬到 92.50%——"
                   "「代码长什么样」直接决定模型学到的是结构还是形状。",
        "limitation": "数据集稀缺、命令类型/参数种类有限，表达能力受限于预设操作集；序列长度受 Transformer 二次复杂度与数据集长度上限双重限制；BRep 里的 fillet/chamfer 等常用命令难以反解回参数化序列；语义提升只覆盖一组保守可恢复的特征，长尾工程特征仍留在 primitive 层，且语义与参数关系的暴露不等于完整约束系统",
        "limitation_label": "存在的不足",
        "papers": ["deepcad_", "text2cad_", "cad_llama_", "text_to_cad_generation_through",
                   "cad_gpt_", "gencad_", "cad_tokenize", "cadmium_", "freecad_",
                   "plan_then_act_", "pointer_cad_v2",
                   "pointer_cad_unifying", "fusion_360_gallery",
                   "mamba_cad_", "intent2cad_how_semantic_parametr"],
    },
    {
        "title": "让 LLM 写出能跑、几何正确的 CAD 代码",
        "group": "表示与生成",
        "short": "LLM 生成代码",
                "problem": "使用python代码有效地表示复杂的CAD模型。",
        "summary": "趋势有五条。一是**从「一次生成」转向「执行—验证—反馈」闭环**：模型写出的程序由 CAD 内核执行、用几何与视觉反馈发现错误再迭代修正，"
                   "工具调用、自精化、多智能体分工（规划—编码—审查）都是这一思路的展开。"
                   "二是**监督信号从「像不像参考形状」转向「可执行 + 几何有效 + 参数精确」**：引入强化学习做几何奖励优化，"
                   "并让模型在生成时能引用 B-rep 图元（解决倒角圆角等需要选面选边的高级操作）。"
                   "三是**数据从人工标注转向自动合成**：用 agent 在带反馈的 CAD 环境里自举出大规模可执行程序，替代稀缺的人工标注与构造历史数据。"
                   "四是**评测维度从「能执行」深入到「装配正确」**：新一代基准开始直接测量组件对应、连通性、接口类型与接口间隙，把多组件装配的正确性从形状相似度里剥出来。"
                   "五是**从「形状正确」推进到「装配体站得住」**：多组件场景显式建模配合关系与接口，把配合类型、容差、连通性变成生成与验收的硬门禁，"
                   "并把视觉评审与几何验证解耦为独立批评器——「程序能跑」进一步收敛为「装配体物理上说得通」。"
                   "六是**从「代码能跑」到「语义演化可执行」**：SceneFabric 把场景演化从程序与视觉帧里抽出来做成独立的显式表示层（实体/空间属性/物理属性 + 语义事件/持续状态/状态转换/行为控制器/终止条件），"
                   "由逻辑—物理混合运行时通过事件提升与动作下降执行，完整执行成功率比最强基线高 39.2 个百分点——同 LLM 同后端、只差一层中间表示就掉近 30 点，收益来自表示而非模型能力。"
                   "七是**数值精度被单独拎出来**：CAD-RL 用 CoT 冷启动 + RL 后训练，把「可执行性」设为乘性门控（代码跑不通则几何与语义奖励全部屏蔽）、"
                   "对尺寸类 token 单独加权，结构化输入下 IoU 78.7% / 可执行率 98.83%，但仍有 21.3% 体积不重合——尺寸精度仍是公开难题。",
        "limitation": "数据集稀缺、模型在预测时对细粒度特征的感知不足；对多组件装配的结构与接口语义建模仍然薄弱；配合关系仍需人工指定或额外标注，mate 基元库覆盖有限；依赖 CAD 内核与仿真器做门禁也抬高了使用门槛；外部评估奖励普遍依赖大模型打分，既有 evaluator 偏差也缺与人工评分的相关性分析",
        "limitation_label": "存在的不足",
        "papers": ["cad_coder_text_to_cad", "cad_assistant_", "seek_cad_", "recad_", "nurbgen_",
                   "towards_high_fidelity_cad_generation", "cad_designer_", "multi_agent_cad_code",
                   "rlcad_", "gift_", "zero_to_cad_", "tracecad_", "multimat_", "cadfs_",
                   "learning_hierarchical_and_geometry_aware", "muse_benchmarking",
                   "procedura_", "scenefabric_", "cad_rl_from_intent_to_execution_mu"],
    },
    {
        "title": "CAD 编辑：如何只改该改的地方",
        "group": "编辑与逆向",
        "short": "CAD 编辑",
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
        "group": "编辑与逆向",
        "short": "逆向工程",
        "problem": "从照片 / 点云逆向恢复可编辑的参数化 CAD 模型。",
        "summary": "趋势有四条。一是**输入从点云扩展到图像**：从早期依赖高质量扫描点云，转向单张图像、多视图图像直接重建。二是**输出从 B-rep 走向可执行程序**：既能输出水密 B-rep，也能直接生成 CadQuery 代码——后者可编辑、可验证、可读。三是**核心难点集中在两处**：合成训练数据与真实输入的域差距，以及参数解码成实体不可微——分别用几何编码器 + DPO、拓扑保持提取等手段应对。四是**评测终于有了统一的尺子**：跨数据源、跨模态、跨指标的统一基准开始出现，把「各方法自报数字互不可比」的问题摆上台面，并暴露出模型排名随指标与模态翻转、专用模型遇模态偏移即崩等规律。",
        "limitation": "真实数据缺 CAD 标注、合成到真实的域差距仍难跨；参数解码不可微，端到端优化受限；缺少跨数据集、跨模态的统一评测协议，各方法自报的 CD / IoU 来自不同采样与对齐策略，彼此不可比",
        "limitation_label": "存在的不足",
        "papers": ["cadcrafter_", "caddreamer_", "partcad_", "cad_recode_", "brepgaussian_",
                   "cad_coder_an_open_source", "img2cadseq_", "cadbench_"],
    },
    {
        "title": "物理可行性与可用性：让生成结果真的能用",
        "group": "物理与资产",
        "short": "物理可行性",
        "problem": "让生成结果在物理上站得住、动得了、能承重。",
        "summary": "趋势有三条。一是**物理反馈从生成后修正走向训练时对齐与条件注入**：从 test-time 优化，到用仿真器打分做 DPO/RL，再到把物理属性作为生成条件——推理成本越来越低。二是**仿真加速让物理评估进得了闭环**：用代理模型直接预测位移/应力/压力场，把分钟级 FEA/CFD 压到秒级，并从单次预测走向预算感知的 propose-evaluate-refine 闭环，甚至用 agent/MCP 把自然语言翻译成仿真命令。三是**评价信号回传与数据成为胜负手**：用偏好反馈闭环（Circular-DPO）与文本引导注意力（X-Mesh）把末端评价跨阶段回传到生成器，同时物理属性、关节化与场景接触数据集陆续出现；但各类性质各用各的评测，尚无统一基准。"
                   "四是**物理约束的表达方式开始被重新审视**：DensiCrafter 指出物理约束**不必经过仿真器**——把 TRELLIS 的体素输出解释为连续密度场，"
                   "用质心对齐支撑区 / 最大化底部接触面积 / 降低质心高度三个**解析且可微**的代理量表达自支撑，再加质量正则挖空内部材料，"
                   "text-to-3D 减重 43%、稳定率升至 92.7%、F-score 0.9988 几乎无损，比 Atlas3D 的逐对象仿真快约 60 倍；"
                   "且它把「外表面不可动」写进**受限优化域**而非损失权重，并可无架构改动叠在 TRELLIS / DSO / DPO 之后——"
                   "「物理约束是训练时的损失、还是推理时的修正」正在分化出两条互补路线。",
        "limitation": "四类物理性质各用各的评测，尚无统一基准；物理评估不可微，反馈信号难直接传回生成器；代理模型精度受训练分布限制、新工况泛化有限；对齐/风格化方法尚处早期；物理约束的解析代理量目前只覆盖刚体自支撑，弹性/柔性、接触、摩擦、多体耦合仍需真仿真",
        "limitation_label": "存在的不足",
        "papers": ["atlas3d_", "physically_compatible_", "dso_", "mechstyle_", "physx_3d_", "physforge_",
                   "physcene3d_", "parse_",
                   "stress_relief_", "worst_case_structural", "stochastic_structural", "field_optimization_",
                   "articulate_anything_", "lam_", "particulate_", "instruct_particulate_",
                   "sketch2arti_", "articad_", "articraft_", "partnet_",
                   "circular_dpo_", "x_mesh_",
                   "point_deeponet_", "aeroagent_", "agentic_ai_for_conversational",
                   "densicrafter_physically_constrained"],
    },
    {
        "title": "3D 资产（mesh / 纹理）生成：如何又快又好看",
        "group": "物理与资产",
        "short": "3D 资产生成",
        "problem": "从文本或单张图像快速生成高保真、带纹理的 3D 资产。",
        "summary": "趋势有三条。一是**生成速度从慢到快**：从逐样本 SDS 优化（分钟级），转向多视图扩散 + 前馈重建，做到秒级出 mesh。二是**表示从分散走向统一**：从 mesh / NeRF / 3DGS 等分散表示，收敛到统一的结构化潜在（可解码成多种表示）。三是**生成进入基础模型阶段**：参数规模与分辨率不断上探，瓶颈从「质量」转向「可用性」——物理可行性、可编辑性、下游可用成为新的关注点。",
        "limitation": "主要优化外观质量，缺物理可用性与可编辑性；输出多为 mesh 而非可编辑 CAD",
        "limitation_label": "存在的不足",
        "papers": ["richdreamer_", "instantmesh_", "unique3d_", "structured_3d_latents",
                   "hunyuan3d_", "kiss3dgen_", "native_and_compact_structured_latents", "sketchfacegs_",
                   "text_image_conditioned", "objaverse_"],
    },



    {
        "title": "通用基础方法（被上面各方向借用）",
        "group": "综述与方法",
        "short": "通用基础方法",
        "problem": "为 3D / CAD 生成提供通用基础能力（序列建模、图文对齐、离散表示、微调与对齐）。",
        "summary": "趋势有三条。一是**序列建模是基石**：Transformer 让 CAD 序列、B-rep token 化成为可能。二是**图文对齐提供条件**：CLIP 式的对比学习与 ControlNet 式的条件注入，让文本/图像成为可控生成的输入。三是**离散表示与高效适配**：VQ-VAE 的离散码本是 CAD token 化的基础，LoRA 与 DPO 让大模型以低成本完成领域适配与偏好对齐。",
        "limitation": "通用方法未针对异构几何结构设计，直接迁移到 CAD 数据需额外适配",
        "limitation_label": "存在的不足",
        "papers": ["attention_is_all_you_need", "learning_transferable_visual_models",
                   "neural_discrete_representation", "lora_", "direct_preference_optimization",
                   "adding_conditional_control"],
    },

]

# 簇大类的展示顺序（首页「会议 × 年份」卡片里按这个顺序分组展示）
CLUSTER_GROUP_ORDER = ["综述与方法", "表示与生成", "编辑与逆向", "物理与资产"]
