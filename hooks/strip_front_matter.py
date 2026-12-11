# -*- coding: utf-8 -*-
"""MkDocs hook：剥掉每个页面开头的 YAML front matter。

笔记用 front matter 存 title / description / tags（供索引脚本与搜索使用），
但 MkDocs 默认会把它当普通 Markdown 渲染到页面顶部，这里在渲染前移除。
"""
import re

FM_RE = re.compile(r"\A---\r?\n.*?\r?\n---\r?\n", re.S)


def on_page_markdown(markdown, page=None, config=None, files=None, **kwargs):
    return FM_RE.sub("", markdown, count=1)
