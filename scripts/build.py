#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从「相关论文/解读笔记」生成 GitHub 仓库的 docs/ 站点结构。

用法:
    python scripts/build.py

输入:  相关论文/解读笔记/<知识库>/*.md   (从 ima 知识库导出并解读后的笔记)
输出:  docs/3D生成与编辑/<会议>/*.md + 各层级 index.md
       README.md / mkdocs.yml / .github/workflows/deploy.yml 等
"""
import os
import re
import sys
import html
import shutil
import urllib.parse
import collections

from clusters import CLUSTERS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "相关论文", "解读笔记")
DOCS = os.path.join(ROOT, "docs")
TOPIC = "3D生成与编辑"
CARD_MAX = 12  # 首页每张会议卡片最多列出的论文数
TOPIC_DIR = os.path.join(DOCS, TOPIC)

CONFS = ["SIGGRAPH", "CVPR", "AAAI", "ICLR", "ICML", "NeurIPS", "ICCV", "ECCV", "others"]
CONF_EMOJI = {
    "SIGGRAPH": "🎨", "CVPR": "📷", "AAAI": "🤖", "ICLR": "🔬", "ICML": "🧪",
    "NeurIPS": "🧠", "ICCV": "📹", "ECCV": "👁️", "others": "📂",
}
CONF_SHORT = {
    "SIGGRAPH": "SIGGRAPH / Asia / ACM TOG", "CVPR": "CVPR", "AAAI": "AAAI", "ICLR": "ICLR",
    "ICML": "ICML", "NeurIPS": "NeurIPS", "ICCV": "ICCV", "ECCV": "ECCV",
    "others": "arXiv / TMLR / 期刊等",
}
CONF_DESC = {
    "SIGGRAPH": "SIGGRAPH / SIGGRAPH Asia / ACM TOG",
    "CVPR": "CVPR", "AAAI": "AAAI", "ICLR": "ICLR", "ICML": "ICML",
    "NeurIPS": "NeurIPS", "ICCV": "ICCV", "ECCV": "ECCV",
    "others": "arXiv / TMLR / 期刊 / 专题会议",
}

# 文件名中的会议前缀（长的排前面，避免 "ACM TOG" 被截成 "ACM"）
VENUE_PREFIXES = [
    "SIGGRAPH Asia", "SIGGRAPH", "siggraph", "ACM TOG", "TOG", "CVPR", "NeurIPS", "NIPS",
    "ICCV", "ICLR", "ICML", "AAAI", "ECCV", "arXiv", "arxiv", "TMLR", "SCF",
    "AIAA SciTech", "Neural Networks", "ACM MM", "ASME", "CAD",
    "计算机辅助设计与图形学学报",
]
VENUE_DISPLAY = {"siggraph": "SIGGRAPH", "arxiv": "arXiv", "NIPS": "NeurIPS", "TOG": "ACM TOG"}
VENUE_TO_CONF = {
    "SIGGRAPH Asia": "SIGGRAPH", "SIGGRAPH": "SIGGRAPH", "siggraph": "SIGGRAPH",
    "ACM TOG": "SIGGRAPH", "TOG": "SIGGRAPH",
    "CVPR": "CVPR", "NeurIPS": "NeurIPS", "NIPS": "NeurIPS",
    "ICCV": "ICCV", "ICLR": "ICLR", "ICML": "ICML", "AAAI": "AAAI", "ECCV": "ECCV",
}
# 中文标题的手工 slug
MANUAL_SLUG = {"数据驱动的智能 CAD 研究综述": "data_driven_intelligent_cad_survey"}


# ---------------------------------------------------------------- 解析工具
def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def split_front_matter(txt):
    m = re.match(r"^---\n(.*?)\n---\n?", txt, re.S)
    if not m:
        return "", txt
    return m.group(1), txt[m.end():]


def fm_field(fm, key):
    m = re.search(r"^%s:[ \t]*>-?[ \t]*\n((?:[ \t]{2,}.*\n?)+)" % key, fm, re.M)
    if m:
        return " ".join(x.strip() for x in m.group(1).strip().split("\n")).strip()
    m = re.search(r"^%s:[ \t]*(.+)$" % key, fm, re.M)
    return m.group(1).strip() if m else ""


def fm_tags(fm):
    block = re.search(r"^tags:[ \t]*\n((?:[ \t]*-[ \t]*.+\n?)+)", fm, re.M)
    if not block:
        return []
    return [t.strip().strip('"').strip("'") for t in re.findall(r"^[ \t]*-[ \t]*(.+)$", block.group(1), re.M)]


def parse_filename(fn):
    """2025-ICCV-DSO Aligning ... .md -> (2025, 'ICCV', 'DSO Aligning ...')"""
    stem = re.sub(r"\.pdf\.md$|\.md$", "", fn)
    m = re.match(r"^(\d{4})-(.+)$", stem)
    if not m:
        return "", "", stem
    year, rest = m.group(1), m.group(2)
    for v in VENUE_PREFIXES:
        if rest.startswith(v + "-"):
            return year, v, rest[len(v) + 1:]
    return year, "", rest


def slugify(s, maxlen=72):
    if s in MANUAL_SLUG:
        return MANUAL_SLUG[s]
    s = re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    if len(s) > maxlen:
        s = s[:maxlen].rstrip("_")
        if "_" in s:
            s = s[:s.rfind("_")]
    return s or "paper"


def norm_key(s):
    s = re.sub(r"\.pdf\.md$|\.md$|\.pdf$", "", s)
    s = re.sub(r"^\d{4}-", "", s)
    return re.sub(r"[^a-z0-9]", "", s.lower())


def short_name(h1, maxlen=24):
    """首页卡片标签用短名：优先取冒号前的简称，否则按词截断。"""
    base = h1.split(":")[0].strip() if ":" in h1 else h1
    if len(base) < 2:
        base = h1
    if len(base) > maxlen:
        cut = base[:maxlen].rsplit(" ", 1)[0]
        base = (cut or base[:maxlen]).rstrip() + "…"
    return html.escape(base)


def section(body, name):
    """取笔记里某个二级标题下的正文。"""
    m = re.search(r"^##\s*%s[^\n]*\n(.*?)(?=\n##\s|\Z)" % name, body, re.S | re.M)
    return m.group(1).strip() if m else ""


def strip_noise(text):
    """去掉代码块、表格、图片、HTML 注释，只留正文文字。"""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"^\|.*$", "", text, flags=re.M)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return text.strip()


def clip(text, limit):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    for sep in ("。", "；", "，", ". "):
        i = cut.rfind(sep)
        if i > limit * 0.55:
            return cut[:i + 1].rstrip()
    return cut.rstrip() + "…"


def problem_of(body, limit=220):
    """研究问题：取「核心问题」一节。"""
    sec = strip_noise(section(body, "核心问题"))
    return clip(sec.split("\n\n")[0], limit)


KEY_SUB = ("关键设计", "核心设计", "关键创新", "核心创新", "关键点", "核心思想", "技术亮点")


def bullets_of(content, maxn=5, limit=46):
    """从「关键设计」小节里抽每条要点的短标题。"""
    out = []
    for line in content.split("\n"):
        line = line.strip()
        m = re.match(r"^[-*]\s+(.*)$", line) or re.match(r"^\d+[.)]\s+(.*)$", line)
        if not m:
            continue
        item = m.group(1).strip()
        b = re.match(r"^\*\*(.+?)\*\*", item)
        item = b.group(1) if b else item
        item = clip(item, limit)
        if item:
            out.append(item)
        if len(out) >= maxn:
            break
    return out


def limits_of(body, maxn=2, limit=42):
    """存在的问题：取「局限与展望」的前 maxn 条要点，拼成一行。"""
    sec = strip_noise(section(body, "局限与展望"))
    if not sec:
        return "—"
    items = []
    for line in sec.split("\n"):
        line = line.strip()
        m = re.match(r"^[-*]\s+(.*)$", line) or re.match(r"^\d+[.)]\s+(.*)$", line)
        if not m:
            continue
        item = re.sub(r"^\*\*(.+?)\*\*[:：]?\s*", r"\1：", m.group(1).strip())
        item = clip(item, limit).rstrip("。；，、 ")
        if item:
            items.append(item)
        if len(items) >= maxn:
            break
    if not items:
        # 兜底：章节是纯段落，取首句
        para = re.sub(r"\s+", " ", sec).strip()
        if para:
            items = [clip(para.split("。")[0], limit).rstrip("。；，、 ")]
    return "；".join(items).replace("|", "\\|") if items else "—"


def method_of(body, limit=300, with_keys=True):
    """解决方法：取「方法详解」的首段流程（+ 关键设计要点）。"""
    sec = strip_noise(section(body, "方法详解"))
    if not sec:
        return ""
    blocks = re.split(r"^###\s+", sec, flags=re.M)
    lead = blocks[0].strip()
    subs = []
    for b in blocks[1:]:
        lines = b.strip().split("\n", 1)
        subs.append((lines[0].strip(), lines[1].strip() if len(lines) > 1 else ""))
    if lead:
        text, rest = clip(lead, limit), subs
    elif subs:
        text, rest = clip("%s：%s" % (subs[0][0], subs[0][1]), limit), subs[1:]
    else:
        return ""
    key = []
    for t, c in rest:
        if any(k in t for k in KEY_SUB):
            key = bullets_of(c)
            break
    text = re.sub(r"[。；，、\s]+$", "", text)
    text = re.sub(r"[。；，、\s]+$", "", text)
    if not with_keys:
        return text
    if key:
        text += "；关键设计：" + "、".join(key)
    else:
        titles = [re.sub(r"\s+", " ", t).strip() for t, _ in rest if t.strip()][:4]
        if titles:
            text += "（另有：" + "、".join(titles) + "）"
    return text


def one_liner(body, desc):
    m = re.search(r"^##\s*一句话总结[^\n]*\n+(.+?)(?=\n##\s|\Z)", body, re.S | re.M)
    if m:
        para = m.group(1).strip().split("\n\n")[0]
        text = " ".join(x.strip() for x in para.strip().split("\n") if x.strip())
    else:
        text = re.sub(r"^(\[[^\]]*\]\s*)+", "", desc)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ---------------------------------------------------------------- 主流程
def main():
    if not os.path.isdir(SRC):
        sys.exit("找不到源目录: %s" % SRC)

    notes = []
    for kb in sorted(os.listdir(SRC)):
        d = os.path.join(SRC, kb)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".md"):
                continue
            txt = read(os.path.join(d, fn))
            fm, body = split_front_matter(txt)
            h1 = re.search(r"^#\s+(.+)$", body, re.M)
            title_h1 = h1.group(1).strip() if h1 else os.path.splitext(fn)[0]
            year, venue, _ = parse_filename(fn)
            notes.append({
                "kb": kb, "fn": fn, "path": os.path.join(d, fn),
                "fm": fm, "body": body,
                "title": fm_field(fm, "title") or "[论文解读] " + title_h1,
                "desc": fm_field(fm, "description"),
                "tags": fm_tags(fm),
                "h1": title_h1, "year": year, "venue": venue,
                "chars": len(txt),
            })

    # ---- 去重：同一篇论文（按 H1 归一化）保留内容最长的一份
    groups = collections.defaultdict(list)
    for n in notes:
        groups[norm_key(n["h1"])].append(n)
    dropped = []
    for k, v in groups.items():
        if len(v) > 1:
            v.sort(key=lambda x: -x["chars"])
            dropped.extend(v[1:])
    keep = [n for v in groups.values() for n in sorted(v, key=lambda x: -x["chars"])[:1]]
    keep.sort(key=lambda n: (n["year"], n["h1"]))

    # ---- 会议归类 + slug
    used = set()
    for n in keep:
        n["conf"] = VENUE_TO_CONF.get(n["venue"], "others")
        base = slugify(n["h1"])
        slug = base
        i = 2
        while slug in used:
            slug = "%s_%d" % (base, i)
            i += 1
        used.add(slug)
        n["slug"] = slug
        n["rel"] = "%s/%s/%s.md" % (TOPIC, n["conf"], slug)
        n["venue"] = VENUE_DISPLAY.get(n["venue"], n["venue"])
        n["venue"] = VENUE_DISPLAY.get(n["venue"], n["venue"])
        n["venue_tag"] = "%s %s" % (n["venue"], n["year"]) if n["venue"] else n["year"]

    # ---- 旧文件名 -> 新路径 映射（用于重写笔记内部的相对链接）
    path_map = {}
    for n in keep:
        path_map[n["fn"]] = n["rel"]
        path_map[norm_key(n["fn"])] = n["rel"]
        path_map[norm_key(n["h1"])] = n["rel"]
    for n in dropped:
        kept = next(x for x in keep if norm_key(x["h1"]) == norm_key(n["h1"]))
        path_map[n["fn"]] = kept["rel"]
        path_map[norm_key(n["fn"])] = kept["rel"]

    link_re = re.compile(r"\]\(([^\n]*?\.(?:md|pdf))\)")
    unresolved = collections.Counter()

    def rewrite(text, cur_rel):
        cur_dir = os.path.dirname(cur_rel)

        def rep(m):
            target = urllib.parse.unquote(m.group(1))
            base = target.split("/")[-1]
            new = path_map.get(base) or path_map.get(norm_key(base))
            if not new:
                k = norm_key(base)
                cands = {v for kk, v in path_map.items()
                         if len(k) > 12 and len(kk) > 12 and (kk.startswith(k) or k.startswith(kk))}
                if len(cands) == 1:
                    new = cands.pop()
            if not new:
                # 兜底：文件名被改写过（如多一个 -a- / -Paper-Conference），用相似度匹配
                import difflib
                k = norm_key(base)
                scored = sorted(
                    ((difflib.SequenceMatcher(None, k, kk).ratio(), v)
                     for kk, v in path_map.items() if len(kk) > 12),
                    key=lambda x: -x[0])
                if scored and scored[0][0] >= 0.85:
                    near = {v for r, v in scored if r >= scored[0][0] - 0.05}
                    if len(near) == 1:
                        new = near.pop()
            if not new:
                unresolved[base] += 1
                return m.group(0)
            rel = os.path.relpath(new, cur_dir).replace("\\", "/")
            return "](%s)" % rel

        return link_re.sub(rep, text)

    # ---- 清理旧 docs
    if os.path.isdir(TOPIC_DIR):
        shutil.rmtree(TOPIC_DIR)
    os.makedirs(TOPIC_DIR, exist_ok=True)

    # ---- 写单篇笔记
    for n in keep:
        tags = [n["venue_tag"], TOPIC]
        for t in n["tags"]:
            if t.lower() not in {x.lower() for x in tags}:
                tags.append(t)
        desc = re.sub(r"\s+", " ", n["desc"]).strip()
        title = re.sub(r"\s+", " ", n["title"]).strip()
        fm_lines = ["---", "title: >-", "  " + title, "description: >-", "  " + desc, "tags:"]
        fm_lines += ['  - "%s"' % t for t in tags]
        fm_lines.append("---")
        body = rewrite(n["body"], n["rel"])
        write(os.path.join(DOCS, n["rel"]), "\n".join(fm_lines) + "\n" + body.lstrip("\n"))
        n["summary"] = one_liner(n["body"], n["desc"])

    # ---- 索引
    by_conf = collections.defaultdict(list)
    for n in keep:
        by_conf[n["conf"]].append(n)
    total = len(keep)

    for conf in CONFS:
        items = sorted(by_conf.get(conf, []), key=lambda n: (-int(n["year"] or 0), n["h1"]))
        conf_dir = os.path.join(TOPIC_DIR, conf)
        os.makedirs(conf_dir, exist_ok=True)
        cross = " · ".join(
            "[%s %s (%d)](../%s/index.md)" % (CONF_EMOJI[c], c, len(by_conf.get(c, [])), c)
            for c in CONFS if c != conf and by_conf.get(c)
        )
        lines = [
            "---",
            "title: >-",
            "  %s · %s 论文汇总 · %d 篇论文解读" % (TOPIC, conf, len(items)),
            "description: >-",
            "  %d 篇 %s（%s）论文解读，聚焦 3D 生成与编辑方向，涵盖 B-rep/CAD 生成、"
            "仿真反馈对齐、结构强度优化、关节化建模等。每篇含一句话总结、背景动机、方法详解、"
            "实验关键数据与局限展望。" % (len(items), conf, CONF_DESC[conf]),
            "tags:",
            '  - "%s"' % conf,
            '  - "%s"' % TOPIC,
            '  - "论文解读"',
            '  - "论文笔记"',
            "item_list:",
        ]
        for n in items:
            lines.append('  - u: "%s/"' % n["slug"])
            lines.append('    t: "%s"' % n["h1"].replace('"', "'"))
        lines.append("item_total: %d" % len(items))
        lines.append("---")
        lines += [
            "",
            "# %s %s" % (CONF_EMOJI[conf], conf),
            "",
            "**%s** · **%d** 篇论文解读 · %s" % (TOPIC, len(items), CONF_DESC[conf]),
            "",
            "📌 **同领域跨会议浏览：** %s" % (cross or "（暂无）"),
            "",
        ]
        if conf == "others":
            by_venue = collections.defaultdict(list)
            for n in items:
                by_venue[n["venue"] or "其他"].append(n)
            for venue in sorted(by_venue):
                lines.append("## %s" % venue)
                lines.append("")
                for n in sorted(by_venue[venue], key=lambda x: (-int(x["year"] or 0), x["h1"])):
                    lines.append("**[%s](%s.md)** : %s" % (n["h1"], n["slug"], n["summary"]))
                    lines.append("")
        else:
            by_year = collections.defaultdict(list)
            for n in items:
                by_year[n["year"]].append(n)
            for year in sorted(by_year, key=lambda y: -int(y or 0)):
                lines.append("## %s" % year)
                lines.append("")
                for n in sorted(by_year[year], key=lambda x: x["h1"]):
                    lines.append("**[%s](%s.md)** : %s" % (n["h1"], n["slug"], n["summary"]))
                    lines.append("")
        write(os.path.join(conf_dir, "index.md"), "\n".join(lines).rstrip() + "\n")

    # ---- 主题总览
    lines = [
        "---",
        "title: >-",
        "  %s · %d 篇论文解读" % (TOPIC, total),
        "description: >-",
        "  %d 篇论文解读，覆盖 SIGGRAPH / CVPR / AAAI / ICLR / ICML / NeurIPS / ICCV / ECCV 及 arXiv、"
        "ACM TOG、TMLR 等来源，聚焦 3D 生成与编辑。" % total,
        "tags:",
        '  - "%s"' % TOPIC,
        '  - "论文解读"',
        '  - "论文笔记"',
        "item_total: %d" % total,
        "---",
        "",
        "# 🧊 %s" % TOPIC,
        "",
        "**%d** 篇论文解读 · 按会议分类" % total,
        "",
        "## 📊 会议分布",
        "",
        "| 会议 | 来源 | 篇数 | 索引 |",
        "|---|---|---|---|",
    ]
    for conf in CONFS:
        cnt = len(by_conf.get(conf, []))
        lines.append("| %s %s | %s | %d | [%s/index.md](%s/index.md) |"
                     % (CONF_EMOJI[conf], conf, CONF_DESC[conf], cnt, conf, conf))
    lines += ["", "## 📂 全部论文", ""]
    for conf in CONFS:
        items = by_conf.get(conf, [])
        if not items:
            continue
        lines.append("### %s %s（%d）" % (CONF_EMOJI[conf], conf, len(items)))
        lines.append("")
        for n in sorted(items, key=lambda x: (-int(x["year"] or 0), x["h1"])):
            lines.append("- [%s](%s/%s.md) · %s" % (n["h1"], conf, n["slug"], n["venue_tag"]))
        lines.append("")
    write(os.path.join(TOPIC_DIR, "index.md"), "\n".join(lines).rstrip() + "\n")

    # ---- 逐篇：研究问题与解决方法
    lines = [
        "---",
        "title: >-",
        "  逐篇：研究问题与解决方法（%d 篇）" % total,
        "description: >-",
        "  %d 篇论文逐篇提炼「核心问题」与「解决方法」，覆盖 B-rep/CAD 生成、3D 资产生成、"
        "物理与仿真引导、CAD 编辑与关节化等方向，便于快速定位研究切入点。" % total,
        "tags:",
        '  - "%s"' % TOPIC,
        '  - "论文解读"',
        '  - "研究问题"',
        '  - "解决方法"',
        "---",
        "",
        "# 🔬 逐篇：研究问题与解决方法",
        "",
        "**%d** 篇论文 · 每篇提炼「问题」与「方法」两段，按会议分组。" % total,
        "",
        "| 会议 | 篇数 |",
        "|---|---|",
    ]
    for conf in CONFS:
        cnt = len(by_conf.get(conf, []))
        if cnt:
            lines.append("| %s %s | %d |" % (CONF_EMOJI[conf], conf, cnt))
    lines.append("")
    for conf in CONFS:
        items = sorted(by_conf.get(conf, []), key=lambda x: (-int(x["year"] or 0), x["h1"]))
        if not items:
            continue
        lines.append("## %s %s（%d）" % (CONF_EMOJI[conf], conf, len(items)))
        lines.append("")
        for n in items:
            lines.append("### [%s](%s/%s.md)" % (n["h1"], conf, n["slug"]))
            lines.append("")
            lines.append("**会议**：%s" % n["venue_tag"])
            lines.append("")
            prob = problem_of(n["body"])
            meth = method_of(n["body"])
            if prob:
                lines.append("**问题**：%s" % prob)
                lines.append("")
            if meth:
                lines.append("**方法**：%s" % meth)
                lines.append("")
    write(os.path.join(TOPIC_DIR, "问题与方法.md"), "\n".join(lines).rstrip() + "\n")

    # ---- 按研究问题聚类（配置见 scripts/clusters.py）
    assigned = {}
    for ci, c in enumerate(CLUSTERS):
        for pre in c["papers"]:
            matches = [n for n in keep if n["slug"].startswith(pre)]
            if len(matches) != 1:
                sys.exit("clusters.py: 前缀 %r 匹配到 %d 篇（应恰好 1 篇）" % (pre, len(matches)))
            slug = matches[0]["slug"]
            if slug in assigned:
                sys.exit("clusters.py: %s 被重复归类" % slug)
            assigned[slug] = ci
    missing = [n["slug"] for n in keep if n["slug"] not in assigned]
    if missing:
        sys.exit("clusters.py: 以下论文未归类 -> " + ", ".join(missing))

    lines = [
        "---",
        "title: >-",
        "  按研究问题聚类（%d 篇 / %d 个问题簇）" % (total, len(CLUSTERS)),
        "description: >-",
        "  把 %d 篇论文按「解决什么问题」重新归类成 %d 个问题簇，每簇给出问题定义、演进脉络、逐篇解决思路与存在的问题，"
        "便于按问题而不是按会议检索。" % (total, len(CLUSTERS)),
        "tags:",
        '  - "%s"' % TOPIC,
        '  - "论文解读"',
        '  - "研究问题"',
        '  - "问题聚类"',
        "---",
        "",
        "# 🧩 按研究问题聚类",
        "",
        "把 **%d** 篇笔记按「解决什么问题」重新归类，共 **%d** 个问题簇；"
        "每簇给出问题定义、演进小结、逐篇解决思路与存在的问题（按年份排序）。" % (total, len(CLUSTERS)),
        "",
        "## 目录",
        "",
        "| # | 问题簇 | 篇数 |",
        "|---|---|---|",
    ]
    for ci, c in enumerate(CLUSTERS, 1):
        lines.append("| %d | %s | %d |" % (ci, c["title"], len(c["papers"])))
    lines.append("")
    for ci, c in enumerate(CLUSTERS, 1):
        items = sorted((n for n in keep if assigned[n["slug"]] == ci - 1),
                       key=lambda x: (int(x["year"] or 0), x["h1"]))
        lines.append("## %d. %s（%d 篇）" % (ci, c["title"], len(items)))
        lines.append("")
        lines.append("**聚焦的问题**：%s" % c["problem"])
        lines.append("")
        lines.append("**演进**：%s" % c["summary"])
        lines.append("")
        if c.get("limitation"):
            lines.append("**%s**：%s" % (c.get("limitation_label", "存在的问题"), c["limitation"]))
            lines.append("")
        lines.append("| 论文 | 会议 | 解决思路 | 存在的问题 |")
        lines.append("|---|---|---|---|")
        for n in items:
            short = clip(one_liner(n["body"], n["desc"]), 130)
            short = re.sub(r"\s+-\s+", "；", short).replace("|", "\\|")
            limits = limits_of(n["body"])
            lines.append("| [%s](%s/%s.md) | %s | %s | %s |"
                         % (n["h1"].replace("|", "\\|"), n["conf"], n["slug"], n["venue_tag"], short, limits))
        lines.append("")
    write(os.path.join(TOPIC_DIR, "问题聚类.md"), "\n".join(lines).rstrip() + "\n")

    # ---- 站点首页（hero + 会议卡片网格，样式见 docs/stylesheets/extra.css）
    years = sorted({n["year"] for n in keep if n["year"]})
    span = "%s–%s" % (years[0], years[-1]) if years else "-"
    n_conf = len([c for c in CONFS if c != "others" and by_conf.get(c)])

    # 问题簇短名（首页分组标签用），按 clusters.py 顺序
    CLUSTER_SHORT = {
        0: "综述", 1: "B-rep 直接生成", 2: "序列生成", 3: "LLM 生成代码",
        4: "CAD 编辑", 5: "逆向工程", 6: "物理可行性", 7: "3D 资产生成",
        8: "通用基础方法",
    }
    def cshort(ci):
        return CLUSTER_SHORT.get(ci, CLUSTERS[ci]["title"][:10])

    # 顶部「会议·年份」快捷导航：每个有论文的 (会议, 年份) 一个锚点
    conf_year_pairs = collections.defaultdict(set)
    for n in keep:
        if n["year"]:
            conf_year_pairs[n["conf"]].add(n["year"])

    lines = [
        "---",
        "title: >-",
        "  %d 篇 3D 生成与编辑顶会论文解读 · 每篇 5 分钟读懂核心思想" % total,
        "description: >-",
        "  %d 篇 3D 生成与编辑方向论文解读，覆盖 SIGGRAPH / CVPR / AAAI / ICLR / ICML / "
        "NeurIPS / ICCV / ECCV 及 arXiv、ACM TOG、TMLR 等来源，按会议年份与问题簇双重分类。" % total,
        "tags:",
        '  - "3D 生成"',
        '  - "3D 编辑"',
        '  - "CAD"',
        '  - "论文解读"',
        "search:",
        "  exclude: true",
        "hide:",
        "  - toc",
        "  - navigation",
        "---",
        "",
        "<!-- 由 scripts/build.py 自动生成 -->",
        "",
        '<div class="hero" markdown>',
        "",
        "# 📚 3D 生成与编辑论文笔记",
        "",
        '<p class="hero-subtitle">B-rep / CAD 生成 · 仿真反馈对齐 · 结构强度优化 · 关节化建模<br>'
        "覆盖 SIGGRAPH · CVPR · AAAI · ICLR · ICML · NeurIPS · ICCV · ECCV 等会议<br>持续更新中</p>",
        "",
        '<div class="hero-stats">',
        '<div class="stat"><span class="stat-number">%d</span><span class="stat-label">篇笔记</span></div>' % total,
        '<div class="stat"><span class="stat-number">%d</span><span class="stat-label">个会议</span></div>' % n_conf,
        '<div class="stat"><span class="stat-number">%s</span><span class="stat-label">年跨度</span></div>' % span,
        '<div class="stat"><span class="stat-number">%d</span><span class="stat-label">个问题簇</span></div>' % len(CLUSTERS),
        "</div>",
        "",
        '<a class="github-link" href="https://github.com/tky520/paper-notes3D">GitHub 仓库 →</a>',
        "",
        "</div>",
        "",
        "---",
        "",
        '## 🗂️ 会议 · 年份速览',
        "",
        '<div class="conf-nav" markdown>',
        "",
    ]
    # 顶部导航：每个会议下按年份降序列锚点
    for conf in CONFS:
        yrs = sorted(conf_year_pairs.get(conf, []), key=lambda y: -int(y))
        if not yrs:
            continue
        anchor = "%s-%s" % (conf.lower(), yrs[0])
        label = "%s %s" % (conf, " / ".join(yrs))
        lines.append("[%s](#%s){ .conf-nav-item }" % (label, anchor))
        lines.append("")
    lines += ["</div>", "", "---", ""]

    # 主体：会议 → 年份 → 问题簇 → 论文
    for conf in CONFS:
        items = sorted(by_conf.get(conf, []), key=lambda x: (-int(x["year"] or 0), x["h1"]))
        if not items:
            continue
        lines.append('<div class="conf-card" markdown>')
        lines.append("")
        lines.append("### %s [%s](%s/%s/index.md)" % (CONF_EMOJI[conf], conf, TOPIC, conf))
        lines.append("")
        lines.append('<div class="conf-count">%d 篇 · %s</div>' % (len(items), CONF_SHORT[conf]))
        lines.append("")

        # 按年份分组
        by_year = collections.defaultdict(list)
        for n in items:
            by_year[n["year"]].append(n)
        for year in sorted(by_year, key=lambda y: -int(y or 0)):
            yitems = by_year[year]
            anchor = "%s-%s" % (conf.lower(), year)
            lines.append('<div class="year-block" markdown>')
            lines.append('<div class="year-block-label" id="%s">%s</div>' % (anchor, year or "未标注年份"))
            # 该年份内按问题簇分组
            by_cluster = collections.defaultdict(list)
            for n in yitems:
                by_cluster[assigned.get(n["slug"], -1)].append(n)
            for ci in sorted(by_cluster, key=lambda c: (c == -1, c)):
                cl = by_cluster[ci]
                cname = "未归类" if ci == -1 else cshort(ci)
                lines.append('<div class="cluster-group" markdown>')
                lines.append('<div class="cluster-group-label">%s · %d</div>' % (cname, len(cl)))
                lines.append('<div class="area-tags" markdown>')
                for n in sorted(cl, key=lambda x: x["h1"]):
                    lines.append("[%s](%s/%s/%s.md){ .area-tag }"
                                 % (short_name(n["h1"]), TOPIC, conf, n["slug"]))
                lines.append("</div>")
                lines.append("</div>")
            lines.append("</div>")
        lines.append("")
        lines.append("</div>")
        lines.append("")
    lines += [
        "",
    ]
    write(os.path.join(DOCS, "index.md"), "\n".join(lines).rstrip() + "\n")

    # ---- 报告
    print("源笔记 %d 篇 -> 去重后 %d 篇（去掉 %d 篇重复）" % (len(notes), total, len(dropped)))
    for d in dropped:
        print("   重复丢弃: [%s] %s" % (d["kb"], d["fn"]))
    print("\n会议分布:")
    for conf in CONFS:
        print("   %-9s %3d" % (conf, len(by_conf.get(conf, []))))
    if unresolved:
        print("\n未解析的内部链接（保持原样，请人工确认）:")
        for k, v in unresolved.most_common():
            print("   %3d 次  %s" % (v, k))
    else:
        print("\n内部链接全部重写成功")
    return total


if __name__ == "__main__":
    main()
