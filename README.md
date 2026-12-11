# 📚 3D 生成与编辑论文笔记

**5 分钟读懂一篇论文，一个仓库读懂物理引导的 3D 生成与编辑。**

- 📖 **91** 篇论文解读（B-rep / CAD 生成、仿真反馈对齐、结构强度优化、关节化建模）
- 🏛️ 覆盖 SIGGRAPH · CVPR · AAAI · ICLR · ICML · NeurIPS · ICCV · ECCV，以及 arXiv / ACM TOG / TMLR / 期刊
- 🔬 每篇含：一句话总结 · 背景与动机 · 核心问题 · 方法详解 · 实验关键数据 · 与相关工作对比 · 局限与展望
- 🔄 持续更新中

## 🌐 在线阅读

[**https://tky520.github.io/paper-notes3D/**](https://tky520.github.io/paper-notes3D/) · 支持全文搜索、标签聚合与移动端阅读

## 📊 会议覆盖

| 会议 | 来源 | 篇数 | 索引 |
|---|---|---|---|
| 🎨 SIGGRAPH | SIGGRAPH / SIGGRAPH Asia | 4 | [SIGGRAPH/index.md →](docs/物理引导的3D生成与编辑/SIGGRAPH/index.md) |
| 📷 CVPR | CVPR | 21 | [CVPR/index.md →](docs/物理引导的3D生成与编辑/CVPR/index.md) |
| 🤖 AAAI | AAAI | 3 | [AAAI/index.md →](docs/物理引导的3D生成与编辑/AAAI/index.md) |
| 🔬 ICLR | ICLR | 5 | [ICLR/index.md →](docs/物理引导的3D生成与编辑/ICLR/index.md) |
| 🧪 ICML | ICML | 5 | [ICML/index.md →](docs/物理引导的3D生成与编辑/ICML/index.md) |
| 🧠 NEURIPS | NeurIPS | 9 | [NEURIPS/index.md →](docs/物理引导的3D生成与编辑/NEURIPS/index.md) |
| 📹 ICCV | ICCV | 6 | [ICCV/index.md →](docs/物理引导的3D生成与编辑/ICCV/index.md) |
| 👁️ ECCV | ECCV | 1 | [ECCV/index.md →](docs/物理引导的3D生成与编辑/ECCV/index.md) |
| 📂 others | arXiv / ACM TOG / TMLR / 期刊 / 专题会议 | 37 | [others/index.md →](docs/物理引导的3D生成与编辑/others/index.md) |

## 🗂️ 研究领域

| 文件夹 | 领域 | 笔记数 |
|---|---|---|
| `物理引导的3D生成与编辑/` | 🧊 物理引导的 3D 生成与编辑 | 91 |

## 📂 目录结构

```
docs/
├── index.md                              # 站点首页（总索引）
└── 物理引导的3D生成与编辑/
    ├── index.md                          # 领域索引（会议分布 + 全部论文清单）
    ├── SIGGRAPH/
    │   ├── index.md                      # 会议索引（按年份聚合）
    │   ├── brepdiff_single_stage_b_rep_diffusion_model.md
    │   └── ...
    ├── CVPR/
    ├── AAAI/
    ├── ICLR/
    ├── ICML/
    ├── NEURIPS/
    ├── ICCV/
    ├── ECCV/
    └── others/                           # arXiv / ACM TOG / TMLR / 期刊 / 专题会议
scripts/
└── build.py                              # 由解读笔记一键生成 docs/ 与索引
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

- **v1.0.0**（2026-12-11）：首批 91 篇论文解读上线，来源为 ima 知识库导出的笔记（去重后 91 篇，覆盖 9 个会议/来源分类）

## 📄 License

本项目内容采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 授权。

- **署名** — 使用时请注明出处
- **非商业性使用** — 不得用于商业目的
- **相同方式共享** — 修改后须以相同协议分享
