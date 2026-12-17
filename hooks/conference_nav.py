# -*- coding: utf-8 -*-
"""MkDocs hook：把「会议 × 年份」清单注入 config.extra。

清单由 scripts/build.py 生成到 docs/3D生成与编辑/_conf_nav.json，
顶栏的「全部会议」下拉菜单（overrides/partials/tabs.html）读取它渲染。
"""
import io
import json
import os

REL_NAV = os.path.join("3D生成与编辑", "_conf_nav.json")


def on_config(config):
    path = os.path.join(config["docs_dir"], REL_NAV)
    items = []
    try:
        with io.open(path, encoding="utf-8") as f:
            items = json.load(f)
    except (IOError, ValueError):
        items = []
    config["extra"]["conference_nav"] = items
    return config
