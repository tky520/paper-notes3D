# 📚 3D 生成与编辑论文笔记

**5 分钟读懂一篇论文，一个仓库读懂 3D 生成与编辑。**

- 📖 **117** 篇论文解读（B-rep / CAD 生成、仿真反馈对齐、结构强度优化、关节化建模）
- 🏛️ 覆盖 SIGGRAPH · CVPR · AAAI · ICLR · ICML · NeurIPS · ICCV · ECCV，以及 arXiv / TMLR / 期刊
- 🔬 每篇含：一句话总结 · 背景与动机 · 核心问题 · 方法详解 · 实验关键数据 · 与相关工作对比 · 局限与展望
- 🔄 持续更新中

## 🌐 在线阅读

[**https://tky520.github.io/paper-notes3D/**](https://tky520.github.io/paper-notes3D/) · 支持全文搜索、标签聚合与移动端阅读

## 📊 会议覆盖

| 会议 | 来源 | 篇数 | 索引 |
|---|---|---|---|
| 🎨 SIGGRAPH | SIGGRAPH / SIGGRAPH Asia / ACM TOG | 17 | [SIGGRAPH/index.md →](docs/3D生成与编辑/SIGGRAPH/index.md) |
| 📷 CVPR | CVPR | 26 | [CVPR/index.md →](docs/3D生成与编辑/CVPR/index.md) |
| 🤖 AAAI | AAAI | 8 | [AAAI/index.md →](docs/3D生成与编辑/AAAI/index.md) |
| 🔬 ICLR | ICLR | 10 | [ICLR/index.md →](docs/3D生成与编辑/ICLR/index.md) |
| 🧪 ICML | ICML | 7 | [ICML/index.md →](docs/3D生成与编辑/ICML/index.md) |
| 🧠 NeurIPS | NeurIPS | 13 | [NeurIPS/index.md →](docs/3D生成与编辑/NeurIPS/index.md) |
| 📹 ICCV | ICCV | 7 | [ICCV/index.md →](docs/3D生成与编辑/ICCV/index.md) |
| 👁️ ECCV | ECCV | 3 | [ECCV/index.md →](docs/3D生成与编辑/ECCV/index.md) |
| 📂 others | arXiv / TMLR / 期刊 / 专题会议 | 26 | [others/index.md →](docs/3D生成与编辑/others/index.md) |

## 🗂️ 研究领域

| 文件夹 | 领域 | 笔记数 |
|---|---|---|
| `3D生成与编辑/` | 🧊  3D 生成与编辑 | 117 |

## 📂 目录结构

```
docs/
├── index.md                              # 站点首页（总索引）
└── 3D生成与编辑/
    ├── index.html                        # 旧总览页的跳转桩（指向首页，避免旧链接 404）
    ├── 问题与方法.md                     # 逐篇：核心问题 × 解决方法对照表（仅站内搜索可达）
    ├── 问题聚类.md                       # 9 个聚焦的问题簇（问题 / 趋势 / 局限；入口：首页「9 个聚焦问题」）
    ├── _conf_nav.json                    # 顶栏会议导航清单（由 hooks/conference_nav.py 注入）
    ├── SIGGRAPH/
    │   ├── index.md                      # 会议索引（按问题簇聚合）
    │   ├── brepdiff_single_stage_b_rep_diffusion_model.md
    │   └── ...
    ├── CVPR/
    ├── AAAI/
    ├── ICLR/
    ├── ICML/
    ├── NeurIPS/
    ├── ICCV/
    ├── ECCV/
    └── others/                           # arXiv / TMLR / 期刊 / 专题会议
scripts/
├── build.py                              # 由解读笔记一键生成 docs/ 与索引
└── clusters.py                           # 9 个问题簇的定义与校验
hooks/
└── conference_nav.py                     # MkDocs hook：注入顶栏会议导航
```

## 📄 笔记格式

每篇笔记的 YAML front matter 含 `title` / `description` / `tags`（会议年份 + 领域 + 关键词），正文结构统一：

```markdown
**会议** / **arXiv** / **项目页** / **领域** / **关键词**

## 一句话总结
## 背景与动机
## 核心问题
## 方法详解
## 实验关键数据
## 与相关工作的对比
## 亮点 / 我学到了什么
## 局限与展望
## 与我的研究方向的关联
## 相关论文
```

## 🛠️ 本地构建

```bash
pip install -r requirements.txt
mkdocs serve          # 本地预览 http://127.0.0.1:8000
mkdocs build          # 生成 site/
```

笔记源文件（ima 知识库导出的全文与解读笔记）放在本地 `相关论文/` 目录，已被 `.gitignore` 忽略；新增或修改笔记后运行：

```bash
python scripts/build.py    # 重新生成 docs/ 与全部索引，并自动重写笔记间的相对链接
```

## 🔄 更新日志

- **v1.5.0**（2026-12-23）：117 篇（新增 4 篇）——**CMT**（ICCV 2025，级联 MAR + 拓扑预测器的多模态 B-rep 生成，配 mmABC 130 万）、**DreamCAD**（ECCV 2026，可微参数曲面 + 可微 tessellation，只需点级监督，配 CADCap-1M 1100 万描述）、**SO3brep**（NeurIPS 2026，B-rep 面邻接图上的 SO(3) 等变消息传递）、**Intent2CAD**（NeurIPS 2026，语义-参数化监督粒度如何塑造 text-to-CAD，配 IntentCAD-100K）；ICCV 6→7、ECCV 2→3、NeurIPS 11→13
- **v1.4.1**（2026-12-23）：更正三篇论文的会议归属——**PhysForge**（arXiv → ICML 2026）、**PhyScene3D**（arXiv → ICML 2026）、**TIGON / Text-Image Conditioned 3D Generation**（arXiv → CVPR 2026），随迁入对应会议索引（CVPR 25→26、ICML 5→7、others 29→26），旧 `others/` 路径留跳转桩
- **v1.4.0**（2026-12-23）：113 篇（新增 4 篇 AAAI 论文）——**DensiCrafter**（AAAI 2026，物理约束空心结构生成，进物理可行性簇）、**SceneFabric**（AAAI 2027，语言编译成可执行动态场景，进 LLM 生成代码簇）、**Mamba-CAD**（AAAI 2025，Mamba 状态空间模型做参数化 CAD 序列生成，进命令序列生成簇）、**CAD-RL**（AAAI 2026，CoT 冷启动 + RL 后训练写 CadQuery 代码，发布 ExeCAD 数据集，进 LLM 生成代码簇）；AAAI 4→8 篇
- **v1.3.1**（2026-12-22）：DTGBrepGen 会议归属更正为 **CVPR 2025**（原按 arXiv 2025 归在 others），随迁入 CVPR 索引（CVPR 24→25、others 30→29），旧 `others/` 路径留跳转桩；本轮其余新增条目（CLIP / VQ-VAE / LoRA）此前已收录
- **v1.3.0**（2026-12-21）：109 篇（新增 PROCEDURA 程序化配合装配智能体、CADBENCH 多模态 CAD 程序生成基准，均为 ICLR 2027）
- **v1.2.0**（2026-12-17）：107 篇（新增 MUSE 多组件 text-to-CAD 评测基准）；首页与会议索引页取消按年份切分，改为「会议 → 聚焦的问题簇」；顶栏改为「首页 + 各会议 + 全部会议∨」，与 papernotes.org 一致；桌面端隐藏左侧主导航栏，页面目录移到正文左边，正文加宽到 930px（移动端保留抽屉导航）；侧边栏平铺为「首页 + 各会议」，去掉「3D生成与编辑」分组（两个汇总页改由首页按钮进入）；移除「3D生成与编辑」总览页（会议分布表 + 全部论文清单，内容并入首页，旧链接跳转到首页）；配色与字体对齐 papernotes.org（主色 `#2b2d42`、强调色 `#7c4dff`、系统字体栈）
- **v1.1.0**（2026-12-16）：新增「逐篇问题与方法」「问题聚类」两页
- **v1.0.0**（2026-12-11）：首批 91 篇（ima 知识库导出去重）+ 2026-12 新增 5 篇 SIGGRAPH 2026 B-rep/CAD 生成论文解读，共 105 篇，覆盖 9 个会议/来源分类

## 📄 License

本项目内容采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 授权。

- **署名** — 使用时请注明出处
- **非商业性使用** — 不得用于商业目的
- **相同方式共享** — 修改后须以相同协议分享
