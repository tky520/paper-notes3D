# -*- coding: utf-8 -*-
"""按「解决什么问题」给论文聚类。

papers 里写的是笔记 slug 的**前缀**（保证唯一即可），build.py 会解析成完整 slug，
并校验全部论文每篇恰好归入一个簇（漏掉或重复都会直接报错）。
"""

CLUSTERS = [
    {
        "title": "B-rep 直接生成：如何同时保证拓扑有效与几何精确",
        "problem": "B-rep 的几何（曲面/曲线）与拓扑（面-边-顶点邻接）强耦合，直接生成容易产出无效实体；"
                   "而多阶段级联又会把误差逐级放大。",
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
        "problem": "如何把人的设计意图（文本、图像）映射成可编辑的命令序列，同时兼顾语义对齐与参数精度。",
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
        "problem": "LLM 直接写 CAD 代码（CadQuery / FeatureScript）容易「语法合法但几何错误」，"
                   "如何保证可执行、几何正确、尺寸精确。",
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
        "problem": "用户要的是「改一处、其余不动」，而生成模型重写整个序列会破坏未编辑区域的身份。",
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
        "problem": "现实输入是照片和扫描点云，如何还原成可编辑的参数化模型，而不是一堆稠密 mesh。",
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
        "problem": "如何从文本或单张图像快速生成高保真、带纹理的 3D 资产。",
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
        "problem": "生成器只优化外观，产出的物体在重力、接触、材料约束下站不住、用不了。",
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
        "problem": "多物体场景里，部件级的支撑/容纳/接触关系说不清，就会穿模、悬空。",
        "summary": "PhyScene3D 把场景生成重构成「人类式构建过程」：认知拓扑推理链做顺序放置，"
                   "物理感知去噪对齐把结果投影回物理可行流形，场景级碰撞率比参考数据降 40%；"
                   "PARSE 把语言介词与物体级场景图细化到部件级，用部件装配图（PAG）+ 空间配置求解器生成无碰撞场景，"
                   "并放出 PARSE-10K 数据集。共同点是：把「物体级关系」细化到「部件级接触图」，再转成可求解的几何约束。",
        "papers": ["physcene3d_", "parse_"],
    },
    {
        "title": "仿真加速：用代理模型替代昂贵求解器",
        "problem": "高保真 FEA / CFD 一次要几分钟到几小时，根本进不了「生成—评估—再生成」的循环。",
        "summary": "Point-DeepONet 用 PointNet 编码非参数点云 + DeepONet 融合载荷条件，直接预测位移场与 von Mises 应力场，"
                   "3 秒 vs 非线性 FEA 19 分钟（约 400×）；AeroAgent 的 AeroFormer 用 5 万 CFD 仿真训练几何引导 Transformer，"
                   "同时预测阻力系数、压力场、速度场，配合预算感知的 propose-evaluate-refine 循环把高保真 CFD 调用降 50–80%；"
                   "AIAA 的 Agentic CFD 用 MCP 服务器把自然语言翻译成 DAFoam 的几何/网格/仿真/优化命令。"
                   "意义在于：代理模型让「仿真打分」从离线标注变成在线闭环。",
        "papers": ["point_deeponet_", "aeroagent_", "agentic_ai_for_conversational"],
    },
    {
        "title": "结构分析与制造：几何 → 力学 → 修正闭环",
        "problem": "给定一个几何，如何自动找出结构弱点并修正，并且把制造过程的变形也考虑进去。",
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
        "problem": "生成出来的 3D 资产是刚体，没有运动结构，进不了仿真、机器人和数字孪生。",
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
        "problem": "CAD / 3D 生成长期受制于数据规模、标注质量与格式统一。",
        "summary": "ABC（100 万 CAD 模型，显式参数化曲线曲面）→ PartNet（2.6 万模型、57 万部件，层级实例标注）→ "
                   "Fusion 360 Gallery（8,625 条真实人类设计序列 + 交互式 Gym）→ Objaverse（80 万 3D 资产 + 文本描述）。"
                   "这四个是后续几乎所有工作的数据底座；2026 年的新数据集（CADFS 45 万、Zero-to-CAD 百万、PhysDB 15 万）"
                   "已经开始转向「程序化合成 + 自动标注」。",
        "papers": ["abc_", "partnet_", "fusion_360_gallery", "objaverse_"],
    },
    {
        "title": "通用基础方法（被上面各方向借用）",
        "problem": "这些工作本身不属于 3D，但决定了 3D 生成的能力上限。",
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
        "problem": "多阶段生成流程里偏好信号传不回早期阶段（阶段间不可微）；文本驱动风格化又慢又不准。",
        "summary": "Circular-DPO 构造「偏好反馈闭环」：先对最终资产做 DPO，再用优化后模型的输出重新构造偏好对训练前一阶段，"
                   "跨过不可微鸿沟，并加质量感知加权；X-Mesh 提出文本引导动态注意力（TDAM），让顶点属性预测更贴合目标文本、"
                   "收敛更快，同时补了 MIT-30 基准。这类「对齐/引导」技巧是把评价信号注入生成器的通用手段。",
        "papers": ["circular_dpo_", "x_mesh_"],
    },
    {
        "title": "综述与地图",
        "problem": "领域两年内爆发，需要一张能定位自己的地图。",
        "summary": "Advances in 3D Generation（2024，按「3D 表示 → 四大生成范式 → 数据集 → 应用 → 开放挑战」梳理）、"
                   "Large Language Models for CAD（ACM Computing Surveys 2026，六大应用方向 + 评估/数据集/工业映射）、"
                   "数据驱动的智能 CAD 研究综述（2026 中文版，从数据集、CAD 表示、正逆向工程梳理，"
                   "并明确指出 CAD 与 CAE 协同优化是未来趋势）。",
        "papers": ["advances_in_3d_generation", "large_language_models_for_computer_aided",
                   "data_driven_intelligent_cad_survey"],
    },
]
