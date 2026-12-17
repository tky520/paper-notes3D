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
import json
import shutil
import urllib.parse
import collections

from clusters import CLUSTERS, CLUSTER_GROUP_ORDER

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

    # ---- 论文 → 问题簇的归属（配置见 scripts/clusters.py）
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

    def cshort(ci):
        """问题簇短名（首页芯片 / 会议索引页小标题用）。"""
        if ci < 0:
            return "未归类"
        return CLUSTERS[ci].get("short") or CLUSTERS[ci]["title"][:10]

    def yanchor(year):
        """年份锚点（会议索引页里每个年份小节的 id）。"""
        return "y%s" % year if year else "y-unknown"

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
        # 正文：会议按 年份 → 问题簇 → 论文 分组；others 是「其他来源」汇总桶，
        # 不按年份切分，直接按问题簇分组，全部放一起。
        def dump_cluster(ci, frag):
            cl = by_cluster[ci]
            lines.append("### %s { #%s }" % (cshort(ci), frag))
            lines.append("")
            for n in sorted(cl, key=lambda x: x["h1"]):
                tag = "" if conf != "others" else " · %s" % (n["venue"] or "其他")
                lines.append("**[%s](%s.md)**%s : %s"
                             % (n["h1"], n["slug"], tag, n["summary"]))
                lines.append("")

        if conf == "others":
            lines.append("## 全部论文（%d 篇）" % len(items))
            lines.append("")
            by_cluster = collections.defaultdict(list)
            for n in items:
                by_cluster[assigned.get(n["slug"], -1)].append(n)
            for ci in sorted(by_cluster, key=lambda c: (c == -1, c)):
                dump_cluster(ci, "c%s" % ci)
        else:
            by_year = collections.defaultdict(list)
            for n in items:
                by_year[n["year"]].append(n)
            for year in sorted(by_year, key=lambda y: -int(y or 0)):
                yitems = by_year[year]
                lines.append("## %s { #%s }" % (year or "未标注年份", yanchor(year)))
                lines.append("")
                by_cluster = collections.defaultdict(list)
                for n in yitems:
                    by_cluster[assigned.get(n["slug"], -1)].append(n)
                for ci in sorted(by_cluster, key=lambda c: (c == -1, c)):
                    dump_cluster(ci, "%s-%s" % (yanchor(year), ci))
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

    # ---- 站点首页
    # 结构与样式对齐 papernotes.org：hero（标题 + 统计）→ 分隔线 → 会议卡片网格，
    # 每张卡片 = 一个「会议 × 年份」，卡片内先按问题大类分组，再列聚焦的问题（带篇数）。
    n_conf = len([c for c in CONFS if c != "others" and by_conf.get(c)])

    # 会议 × 年份；others 是「其他来源」汇总桶，不按年份切分，合成一张卡片
    conf_year = collections.defaultdict(list)
    for n in keep:
        year = None if n["conf"] == "others" else n["year"]
        conf_year[(n["conf"], year)].append(n)
    # 按年份降序，同年份按会议顺序
    pairs = sorted(conf_year, key=lambda k: (-int(k[1] or 0), CONFS.index(k[0])))
    newest_year = max((int(y or 0) for _, y in pairs), default=0)

    lines = [
        "---",
        "title: >-",
        "  %d 篇 3D 生成与编辑顶会论文解读 · 每篇 5 分钟读懂核心思想" % total,
        "description: >-",
        "  %d 篇 3D 生成与编辑方向论文解读，覆盖 SIGGRAPH / CVPR / AAAI / ICLR / ICML / "
        "NeurIPS / ICCV / ECCV 及 arXiv、ACM TOG、TMLR 等来源，按会议年份与聚焦问题双重分类。" % total,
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
        '<div class="hero-stats" markdown>',
        '<div class="stat"><span class="stat-number">%d</span><span class="stat-label">篇笔记</span></div>' % total,
        '<div class="stat"><span class="stat-number">%d</span><span class="stat-label">个会议</span></div>' % n_conf,
        '[<span class="stat-number">%d</span><span class="stat-label">个聚焦问题 →</span>]'
        "(%s/问题聚类.md){ .stat .stat--link }" % (len(CLUSTERS), TOPIC),
        "</div>",
        "",
        '<a class="github-link" href="https://github.com/tky520/paper-notes3D">GitHub 仓库 →</a>',
        "",
        "</div>",
        "",
        "---",
        "",
        '<div class="conf-grid" markdown>',
        "",
    ]

    for conf, year in pairs:
        items = conf_year[(conf, year)]
        # 该会议年份内，按问题簇归类
        by_cluster = collections.defaultdict(list)
        for n in items:
            by_cluster[assigned.get(n["slug"], -1)].append(n)
        cluster_ids = sorted(by_cluster, key=lambda c: (c == -1, c))
        conf_page = "%s/%s/index.md" % (TOPIC, conf)

        lines.append('<div class="conf-card" markdown>')
        lines.append("")
        if year and int(year) == newest_year:
            lines.append('<div class="conf-new-badge" title="最新会议">NEW</div>')
            lines.append("")
        if conf == "others":
            lines.append("### %s [%s](%s)" % (CONF_EMOJI[conf], conf, conf_page))
        else:
            lines.append("### %s [%s %s](%s#%s)"
                         % (CONF_EMOJI[conf], conf, year or "未标注年份", conf_page, yanchor(year)))
        lines.append("")
        lines.append('<div class="conf-count">%d 篇 · %d 个聚焦的问题</div>'
                     % (len(items), len(cluster_ids)))
        lines.append("")
        lines.append('<div class="area-groups" markdown>')
        lines.append("")
        # 按问题大类分组
        for gname in CLUSTER_GROUP_ORDER:
            gclusters = [ci for ci in cluster_ids
                         if ci >= 0 and CLUSTERS[ci].get("group") == gname]
            if not gclusters:
                continue
            lines.append('<div class="area-group" markdown>')
            lines.append('<div class="area-group-label">%s</div>' % gname)
            lines.append('<div class="area-tags" markdown>')
            for ci in gclusters:
                frag = "c%s" % ci if conf == "others" else "%s-%s" % (yanchor(year), ci)
                lines.append("[%s %d](%s#%s){ .area-tag }"
                             % (cshort(ci), len(by_cluster[ci]), conf_page, frag))
            lines.append("</div>")
            lines.append("</div>")
            lines.append("")
        # 未归类的论文（正常情况下为空）
        if -1 in by_cluster:
            lines.append('<div class="area-group" markdown>')
            lines.append('<div class="area-group-label">其他</div>')
            lines.append('<div class="area-tags" markdown>')
            frag = "c-1" if conf == "others" else "%s--1" % yanchor(year)
            lines.append("[未归类 %d](%s#%s){ .area-tag }"
                         % (len(by_cluster[-1]), conf_page, frag))
            lines.append("</div>")
            lines.append("</div>")
            lines.append("")
        lines.append("</div>")
        lines.append("")
        lines.append("</div>")
        lines.append("")

    lines.append("</div>")
    lines.append("")

    # 顶栏「全部会议」下拉用的清单（由 hooks/conference_nav.py 注入模板）
    nav_items = [{
        "label": "%s %s" % (CONF_EMOJI[conf], conf if conf == "others"
                            else "%s %s" % (conf, year or "未标注年份")),
        "url": "%s/%s/" % (TOPIC, conf),
        "conf": conf,
        "year": year or "",
    } for conf, year in pairs]
    write(os.path.join(TOPIC_DIR, "_conf_nav.json"),
          json.dumps(nav_items, ensure_ascii=False, indent=1) + "\n")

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
