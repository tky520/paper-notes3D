# -*- coding: utf-8 -*-
"""按「解决什么问题」给论文聚类。

papers 里写的是笔记 slug 的**前缀**（保证唯一即可），build.py 会解析成完整 slug，
并校验全部论文每篇恰好归入一个簇（漏掉或重复都会直接报错）。
"""

CLUSTERS = [
    {
        "title": "B-rep 直接生成：如何同时保证拓扑有效与几何精确",
        "problem": "【共同前提】只有直接生成 B-rep，产出才是 CAD 内核能接受、可继续编辑的实体——mesh/点云再像也不是 CAD。【确切缺口】B-rep 是「连续参数几何 + 离散拓扑约束」的异构体：生成模型擅长拟合连续分布，而拓扑合法性是硬约束（每条边恰属两个面、环必须闭合），**离散约束无法靠拟合分布自然满足**，只能事后用不可微后处理硬修——这正是有效率长期上不去的根因。所以这条线在解：**如何让模型在产出连续几何的同时满足离散拓扑约束**。",
        "summary": "演进脉络很清楚：SolidGen(2023) 用指针网络逐步生成 → BrepGen(2024) 首个扩散模型，"
                   "用「节点复制」隐式编码拓扑 → 2025 年集体转向统一/单阶段表示（HoLa 整体潜在、"
                   "BrepGPT 的 Voronoi 半面片、BrepDiff 单阶段扩散、AutoBrep 统一 token）→ "
                   "2026 年卷有效率与速度（BrepARG 整体 token 序列 Valid 87.6%、TG-Diff 拓扑有效率 99.8%、"
                   "HiFi-BRep 把有效性约束做成可微目标、BrepVGAE 统一图自编码、BR-DF 用距离函数做到 100% 成功率、"
                   "BrepGiff 用 GAT 扩散生成 >100 面的复杂件）。SIGGRAPH 2026 这批则把表示路线进一步分化："
                   "DualBrep 双场连续表示（SDF+UDF 共享潜在 + Flow Matching，可微、免序列误差累积）、"
                   "ParaCAD 原生参数曲面 token + 全局求交（保 CAD 语义与可编辑性）、"
                   "Flatten the Complex 把层级拍平为无序 k-cell 粒子 + Rectified Flow（支持推理时扩展）、"
                   "BrepForge 分解「高熵线框自回归 + 边界条件几何精修」、Stitch-A-Shape 自底向上「缝合」并显式分离拓扑/几何模块（前馈判别器替代级联扩散，快约 775×）。"
                   "共识是表示从「分层多结构」收敛到「单一 token / 单一潜在」、拓扑有效性从后处理搬进训练目标，"
                   "而 2026 的新分支是让表示保留原生 CAD 语义或可微性，为「生成即可用 / 可对齐」铺路。"
                   "遗留问题是几乎都在 DeepCAD/ABC 上比，自由曲面、真实工业件与跨数据集泛化仍是空白。",
        "papers": ["solidgen_", "brepgen_", "hola_", "brepgpt_", "brepdiff_", "dtgbrepgen_",
                   "b_rep_distance_functions", "brepgiff_", "autobrep_", "brepvgae_", "hifi_brep_",
                   "autoregressive_generation_with_b_rep", "tg_diff_",
                   "dualbrep_", "autoregressive_b_rep_shape_generation_with_parametric_surfaces_paracad",
                   "flatten_the_complex_", "brepforge_", "stitch_a_shape_",
                   "pp_brep_", "brepllm_"],
    },
    {
        "title": "文本 / 多模态 → 参数化 CAD 序列：如何让模型听懂设计意图",
        "problem": "【共同前提】把 CAD 表示成命令序列（「CAD 即语言」），既能用自回归模型生成，又天然保留参数化可编辑性——改参数即改形状。【确切缺口】两层错配：一是**语义模糊 vs 参数精确**——文本/图像给的是高层意图、缺精确数值，而序列要求精确坐标与合法语法；二是**没有「设计意图—CAD」配对数据**——CAD 文件本身不记录「为什么这么设计」，所以这条线大量工作其实是在造/合成这种对齐数据。",
        "summary": "DeepCAD(2021) 奠定「CAD 即语言」的自回归范式 → Text2CAD(2024) 用 LLM 造多层级文本标注解决数据稀缺 → "
                   "2025 年全面 LLM 化：CAD-Llama（SPCC 表示 + 指令微调）、CADFusion（视觉反馈与序列学习交替训练）、"
                   "CAD-GPT（3D 空间推理机制）、GenCAD（对比学习 + 扩散先验）→ 2026 年下沉到表示与分词底层"
                   "（CAD-Tokenizer 图元级 token）、代码 LLM 微调（CADmium）、多模态统一输入（FreeCAD）、"
                   "数据规模化（CADFS 45 万 FeatureScript）；SIGGRAPH 2026 的 Img2CADSeq 把「图像→CAD」做成"
                   "三级层次码本（轮廓优先于细节）+ 点云桥 + InfoNCE 跨模态对齐 + VQ-Diffusion，"
                   "直接输出工业标准 STEP，并放出 CAD-220K 与真实打印件数据集 PrintCAD。"
                   "遗留问题是语义对齐仍依赖合成标注，「为什么这么设计」的设计意图几乎没人建模。",
        "papers": ["deepcad_", "text2cad_", "cad_llama_", "text_to_cad_generation_through",
                   "cad_gpt_", "gencad_", "cad_tokenize", "cadmium_", "freecad_", "cadfs_", "img2cadseq_",
                   "learning_hierarchical_and_geometry_aware", "plan_then_act_"],
    },
    {
        "title": "让 LLM 写出能跑、几何正确的 CAD 代码",
                "problem": "【共同前提】用 LLM 写 CadQuery/FeatureScript，图的是它的**预训练先验**——在海量代码上见过 Python 语法、CAD 库 API 与几何常识，这是从零训练的专用模型拿不到的。"
                   "【确切缺口一：先验强在语法、弱在几何】CAD-Coder 已能做到 **100% 语法合法率**（写对 Python 不是问题），但 FutureCAD 的 SFT 基线 **IR 仍有 42.67%**、"
                   "同类 CADFusion/CAD-LLaMA 高达 46–50%——近一半程序能跑通语法却生成不出有效实体，卡点是**几何语义而非代码语法**：模型不会选对几何实体（FutureCAD 靠 BReGround 把「主体法兰与点之间的过渡区边」这类自然语言 grounding 到 B-rep 图元，"
                   "IR 才降到 1.01%），也算不准精确参数。【确切缺口二：系统性忽略 CAD 的细腻度特征】即便程序能跑、实体有效，产出也常是「形状对但细节丢」——模型退守到 sketch+extrude 这类基本操作，"
                   "倒角、圆角、放样、扫掠、抽壳、自由曲面这些体现工程细腻度的特征被整体略过。三层成因：① **数据层**——带序列的数据集操作范围本就有限（DeepCAD 178K、Fusion 360 Gallery 8.6K、"
                   "CAD-Recode ~1M 都主要 sketch+extrude，缺倒角/圆角/布尔等真实设计词汇，Zero-to-CAD 正是为补这个缺口）；② **载体层**——参数化序列**在表示上就表达不了**依赖 B-rep 图元的高级操作（图元不在设计历史里，"
                   "FutureCAD 指出真实 CAD 系统里这类操作要从瞬时 B-rep 中显式选图元）；③ **度量层**——IoU/CD 对细节不敏感（Pointer-CAD v2 指出 IoU 是钝感指标，"
                   "TraceCAD 也发现图像输入 IoU 更高而 CD/HD 更差，说明轮廓与局部细节未必同时改善），于是丢细节的产出照样拿高分，问题长期被掩盖。所以这条线真正在解的是：**如何用执行/几何反馈把「会写 Python」变成「写出的程序几何正确」，"
                   "并让产出保有真实工程设计的细腻度而非退化为基本操作拼装**。",
        "summary": "共同解法是「执行—验证—反馈」闭环：CAD-Assistant（工具增强 VLM + FreeCAD 解释器迭代）、"
                   "Seek-CAD（DeepSeek-R1 的 CoT + 渲染图视觉反馈自精化）、CAD-Coder（SFT + GRPO 几何奖励）、"
                   "ReCAD（RL 让模型涌现阵列/镜像等复杂操作）、FutureCAD（用自然语言 grounding 到 B-Rep 图元，"
                   "解决倒角圆角选面问题）、GIFT（把几何反馈自举成训练数据，推理算力降 80%）、"
                   "CAD-Factory（规划-编码-审查多智能体）、CAD Designer（对话澄清 + 知识库）、"
                   "RLCAD（RL 训练 Gym）、NURBGen（NURBS 参数化）、Zero-to-CAD（agentic 合成百万级程序）。"
                   "共识是奖励从「像不像 GT」转向「可执行 + 几何有效」，训练数据从人工标注转向 agent 自合成。",
        "papers": ["cad_coder_text_to_cad", "cad_assistant_", "seek_cad_", "recad_", "nurbgen_",
                   "towards_high_fidelity_cad_generation", "cad_designer_", "multi_agent_cad_code",
                   "rlcad_", "gift_", "zero_to_cad_", "tracecad_", "multimat_"],
    },
    {
        "title": "CAD 编辑：如何只改该改的地方",
        "problem": "【共同前提】参数化 CAD 的全部价值就在「可编辑」，编辑能力是 CAD 生成的必要一环。【确切缺口】**全局生成范式与局部编辑需求的错配**：生成模型是整条序列/整个形状一起重写的，而编辑要求「改一处、其余保持身份」；且 CAD 的构造历史会让改动级联——改一个草图尺寸，下游所有特征跟着变。所以这条线在解：**如何让全局生成模型支持有界、局部、且不破坏未编辑部分身份与约束的修改**。",
        "summary": "FlexCAD（层级感知 mask，任意粒度可控）→ GeoCAD（局部部件 mask + 几何指令）→ "
                   "CAD-Editor（locate-then-infill + 自动合成编辑指令数据）→ CAD-Refiner（把生成与多轮编辑统一进一个框架，"
                   "用拓扑结构图做约束）→ Pointer-CAD（指针机制选面/边，使倒角圆角成为可能）→ "
                   "Pointer-CAD v2（取消参数量化、Plan-Then-Construct，把评价标准推到「尺寸精确」）→ "
                   "B-repLer（不需要构造历史，直接在 B-Rep 潜在空间编辑，支持自由曲面）。"
                   "路线是从「序列级重写」→「定位 + 局部填充」→「实体级指针选择」→「潜在空间直接编辑」。",
        "papers": ["flexcad_", "geocad_", "cad_editor_", "cad_refiner_", "pointer_cad_unifying",
                   "pointer_cad_v2", "b_repler_"],
    },
    {
        "title": "逆向工程：照片 / 点云 → 可编辑 CAD",
        "problem": "【共同前提】现实中的设计意图只以**非参数化形式**存在（照片、扫描件），而 CAD 工作流要的是参数化模型，逆向工程是绕不开的入口。【确切缺口】从连续观测恢复符号结构的**不可微性**：图像/点云是稠密无结构的连续数据，CAD 是符号化 + 离散拓扑，中间的求交、缝合、布尔都不可微，梯度传不回去；加上真实数据没有 CAD 标注，只能合成训练、真实测试，域差距难跨。",
        "summary": "CADCrafter（合成数据训练、真实图像测试，用几何编码器跨越域差距 + DPO 解决解码不可微）、"
                   "CADDreamer（单图 → 图元感知多视图扩散 → 拓扑保持提取出水密 B-rep）、"
                   "PartCAD（点云 → 部件感知潜表示 + 非自回归解码）、"
                   "CAD-Recode（点云 → 可执行 CadQuery 代码）、CAD-Coder（ASME 版，图像 → CadQuery，100% 语法合法）。"
                   "两个共同难点：合成数据与真实图像的域差距、参数解码成实体的不可微性。",
        "papers": ["cadcrafter_", "caddreamer_", "partcad_", "cad_recode_", "brepgaussian_",
                   "cad_coder_an_open_source"],
    },
    {
        "title": "3D 资产（mesh / 纹理）生成：如何又快又好看",
        "problem": "【共同前提】**借 2D 先验**——3D 训练数据稀缺，但 2D 图像/视频数据海量，2D 扩散模型里已有几何与外观的强先验，不必从零学 3D。【确切缺口】2D 先验是**视角无关、缺乏 3D 一致性**的：同一物体不同视角会各自「合理」却互相矛盾。所以这条线在解：**如何把 2D 先验提升成 3D 一致的资产，而不依赖稀缺的 3D 训练数据**——共识路径是「2D 扩散先验 → 原生 3D 结构化潜在」。",
        "summary": "RichDreamer（法线-深度扩散先验补几何细节）→ InstantMesh / Unique3D（多视图扩散 + 前馈重建，秒级出 mesh）→ "
                   "TRELLIS（SLAT 统一结构化潜在，2B 参数，可解码成 NeRF/3DGS/mesh）→ "
                   "Hunyuan3D 2.0（开源 DiT + 纹理合成）与 Kiss3DGen（复用 2D 扩散、不需要 3D 数据）→ "
                   "TRELLIS 2（O-Voxel 场无关表示，4B 参数，1536³，约 1 分钟）与 TIGON（文本-图像双条件互补）。"
                   "共识是「2D 扩散先验 → 原生 3D 结构化潜在」，生成已进入基础模型阶段；"
                   "瓶颈从「质量」转到「可用性」——这正是物理那条线的起点。",
        "papers": ["richdreamer_", "instantmesh_", "unique3d_", "structured_3d_latents",
                   "hunyuan3d_", "kiss3dgen_", "native_and_compact_structured_latents", "sketchfacegs_",
                   "text_image_conditioned"],
    },
    {
        "title": "物理引导的物体生成：让生成结果真的能用",
        "problem": "【共同前提】生成模型的训练目标（分布拟合 / 人类偏好）与物理现实**根本不是一回事**——「看起来像」不等于「能用」。【确切缺口】物理评估**不可微**：仿真器（接触、碰撞、有限元）给的是标量分数或失败信号，梯度传不回生成器。所以这条线在解：**如何在不可微的物理评估下，把物理可行性注入生成器**——三条路是 test-time 优化、训练时对齐、把物理属性当生成条件。",
        "summary": "Atlas3D（可微仿真损失 + SDS，test-time 优化）与 Physically Compatible 3D（把静力平衡作为硬约束）"
                   "代表第一代「生成后修正」；DSO 换成非可微仿真器打分 + DPO/DRO 微调生成器，推理零额外成本、"
                   "稳定率 85.1%→99.0%；MechStyle 用 FEA 应力掩码约束风格化区域；"
                   "PhysX-3D 把物理属性（尺度/材料/affordance/运动学）做成数据集与双分支生成；"
                   "PhysForge 让 VLM 当「物理架构师」出蓝图、再用 KineVoxel 注入几何与关节。"
                   "趋势是从「生成后优化」→「训练时对齐」→「物理属性作为生成条件」，数据（PhysXNet / PhysDB）成为胜负手。",
        "papers": ["atlas3d_", "physically_compatible_", "dso_", "mechstyle_", "physx_3d_", "physforge_"],
    },
    {
        "title": "场景与布局的物理一致性",
        "problem": "【共同前提】单个物体物理可行，不等于多物体场景可行——场景要满足支撑、容纳、接触等物体间关系。【确切缺口】**物体级关系表达不了部件级接触**：「杯子在桌上」说不清杯底与桌面如何支撑，穿模和悬空都发生在部件级。所以这条线在解：**如何把物体级关系细化到部件级接触图，再转成可求解的几何约束**。",
        "summary": "PhyScene3D 把场景生成重构成「人类式构建过程」：认知拓扑推理链做顺序放置，"
                   "物理感知去噪对齐把结果投影回物理可行流形，场景级碰撞率比参考数据降 40%；"
                   "PARSE 把语言介词与物体级场景图细化到部件级，用部件装配图（PAG）+ 空间配置求解器生成无碰撞场景，"
                   "并放出 PARSE-10K 数据集。共同点是：把「物体级关系」细化到「部件级接触图」，再转成可求解的几何约束。",
        "papers": ["physcene3d_", "parse_"],
    },
    {
        "title": "仿真加速：用代理模型替代昂贵求解器",
        "problem": "【共同前提】物理仿真很贵（一次几分钟到几小时），进不了「生成—评估—再生成」的闭环，所以需要把它变成可在线调用的评估器。【确切缺口】**昂贵的 PDE 求解与可微/秒级前馈预测之间的落差**：代理模型要同时保住精度和速度，才能把仿真从「离线标注工具」变成「在线可微评估器」。",
        "summary": "Point-DeepONet 用 PointNet 编码非参数点云 + DeepONet 融合载荷条件，直接预测位移场与 von Mises 应力场，"
                   "3 秒 vs 非线性 FEA 19 分钟（约 400×）；AeroAgent 的 AeroFormer 用 5 万 CFD 仿真训练几何引导 Transformer，"
                   "同时预测阻力系数、压力场、速度场，配合预算感知的 propose-evaluate-refine 循环把高保真 CFD 调用降 50–80%；"
                   "AIAA 的 Agentic CFD 用 MCP 服务器把自然语言翻译成 DAFoam 的几何/网格/仿真/优化命令。"
                   "意义在于：代理模型让「仿真打分」从离线标注变成在线闭环。",
        "papers": ["point_deeponet_", "aeroagent_", "agentic_ai_for_conversational"],
    },
    {
        "title": "结构分析与制造：几何 → 力学 → 修正闭环",
        "problem": "【共同前提】设计必须满足力学与制造约束，而传统流程是「人设计 → 仿真验证 → 失败 → 手动改」的漫长循环。【确切缺口】**如何把这个循环自动化**：自动找出结构弱点、自动修正，并把制造过程的变形也纳入考量——难点在于高保真分析本身很贵，且修正会改变几何、需要重新验证。",
        "summary": "Stress Relief(2012) 用轻量求解器 + 中轴检测高应力区，再用掏空/加厚/插支撑迭代修正，应力降 49–79%；"
                   "Worst-case(2013) 免去人工指定载荷，直接求「最容易出事的最坏载荷分布」；"
                   "Stochastic(2016) 用随机有限元算失败概率并嵌入拓扑优化；"
                   "Field Optimization(2026) 把增减材混合制造的工艺规划从体素改成连续场优化，并显式加入变形约束，"
                   "制造时间估计降 68.3%。这条线是「几何→力学→修正」闭环的奠基，也是结构强度方向数据 pipeline 的方法学来源。",
        "papers": ["stress_relief_", "worst_case_structural", "stochastic_structural",
                   "field_optimization_"],
    },
    {
        "title": "关节化：让静态 3D 动起来",
        "problem": "【共同前提】仿真、机器人、数字孪生需要的是**带运动学结构**的资产，而生成模型产出的是刚体。【确切缺口】运动学是**符号化、离散的结构信息**（关节类型、轴、父子层级），而 3D 生成输出是连续几何——**如何从连续几何中推断出符号运动结构**（与逆向工程同构），且 URDF 这类标注极其稀缺。",
        "summary": "Articulate-Anything(2025) 让 VLM 生成可编译进仿真器的代码，配 actor-critic 自纠错，"
                   "PartNet-Mobility 成功率 8.7%→75%；LAM 走纯代码生成路线（77.1% 成功率）；"
                   "Particulate 是首个前馈关节化模型，秒级完成（此前方法要 10 分钟级）；"
                   "Instruct-Particulate 改成以运动学规格为条件，配 15 万异构数据；"
                   "Sketch2Arti 用草图交互指定运动；ArtiCAD 用多 Agent + Connector 在设计阶段就定好装配关系；"
                   "Articraft 用 SDK + agent harness 让现成 LLM 写程序造铰接资产，并放出 Articraft-10K。"
                   "趋势是从「逐物体优化」→「前馈秒级」，从「专用模型」→「LLM 写程序」。",
        "papers": ["articulate_anything_", "lam_", "particulate_", "instruct_particulate_",
                   "sketch2arti_", "articad_", "articraft_"],
    },
    {
        "title": "数据集与基础设施",
        "problem": "【共同前提】深度生成模型的能力上限由数据决定，而 CAD 模型天然缺失**设计意图信息**（文本描述、构造历史、语义标注）。【确切缺口】**如何规模化获得/合成带语义标注的 CAD 数据**——早期靠人工采集整理，2026 年转向程序化合成 + 自动标注。",
        "summary": "ABC（100 万 CAD 模型，显式参数化曲线曲面）→ PartNet（2.6 万模型、57 万部件，层级实例标注）→ "
                   "Fusion 360 Gallery（8,625 条真实人类设计序列 + 交互式 Gym）→ Objaverse（80 万 3D 资产 + 文本描述）。"
                   "这四个是后续几乎所有工作的数据底座；2026 年的新数据集（CADFS 45 万、Zero-to-CAD 百万、PhysDB 15 万）"
                   "已经开始转向「程序化合成 + 自动标注」。",
        "papers": ["abc_", "partnet_", "fusion_360_gallery", "objaverse_"],
    },
    {
        "title": "通用基础方法（被上面各方向借用）",
        "problem": "【共同前提】这些方法本身不属于 3D，但决定了 3D 生成的能力上限（序列建模、图文对齐、离散表示、参数高效微调、偏好对齐）。【确切缺口】它们提供的是**通用能力**，而 3D/CAD 的数据是异构几何结构——**如何把这些通用能力适配到异构几何数据上**，是各方向共同的前置工作。",
        "summary": "Transformer（序列建模基石，CAD 序列与 token 化都靠它）、CLIP（图文对齐，提供文本/图像条件）、"
                   "VQ-VAE（离散表示，CAD 与 B-rep 的 token 化基础）、LoRA（参数高效微调，是 DSO 等对齐工作的标配）、"
                   "DPO（把 RLHF 化简成二元分类损失，DSO / CADCrafter / Circular-DPO 的共同基础）、"
                   "ControlNet（零卷积给扩散模型加空间条件）。",
        "papers": ["attention_is_all_you_need", "learning_transferable_visual_models",
                   "neural_discrete_representation", "lora_", "direct_preference_optimization",
                   "adding_conditional_control"],
    },
    {
        "title": "生成对齐与风格化",
        "problem": "【共同前提】生成流程是分阶段的，而评价只能在最终输出上做（几何好不好、像不像目标文本）。【确切缺口】**评价信号传不回早期阶段**——阶段间不可微，偏好只能打在末端；文本引导又慢又不精确。所以这条线在解：如何把末端评价信号回传到生成器的各个阶段。",
        "summary": "Circular-DPO 构造「偏好反馈闭环」：先对最终资产做 DPO，再用优化后模型的输出重新构造偏好对训练前一阶段，"
                   "跨过不可微鸿沟，并加质量感知加权；X-Mesh 提出文本引导动态注意力（TDAM），让顶点属性预测更贴合目标文本、"
                   "收敛更快，同时补了 MIT-30 基准。这类「对齐/引导」技巧是把评价信号注入生成器的通用手段。",
        "papers": ["circular_dpo_", "x_mesh_"],
    },
    {
        "title": "综述与地图",
        "problem": "【共同前提】领域两年内爆发式增长，单看论文已经难以判断技术脉络与自己的位置。【确切缺口】**缺少一张能定位自己的地图**：现有综述或按表示/范式切分、或按应用切分，缺少从「问题出发」的梳理，因此难以回答「哪些问题已被解决、哪些仍是空白」。",
        "summary": "Advances in 3D Generation（2024，按「3D 表示 → 四大生成范式 → 数据集 → 应用 → 开放挑战」梳理）、"
                   "Large Language Models for CAD（ACM Computing Surveys 2026，六大应用方向 + 评估/数据集/工业映射）、"
                   "数据驱动的智能 CAD 研究综述（2026 中文版，从数据集、CAD 表示、正逆向工程梳理，"
                   "并明确指出 CAD 与 CAE 协同优化是未来趋势）。",
        "papers": ["advances_in_3d_generation", "large_language_models_for_computer_aided",
                   "data_driven_intelligent_cad_survey"],
    },
]
