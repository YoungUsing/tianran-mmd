# -*- coding: utf-8 -*-
"""第 5 步：补「细节层」CSS，输出 index.html。

背景：细节层（文字选中色 / 键盘焦点环 / 减少动效降级）原先不在任何脚本里，
是事后手工贴进去的，所以第 4 步生成的深字版比线上那份少 481 字节。
本脚本把它固化进来，使整条链能从 CSV + 模板一路重出线上文件。

幂等：源文件已含细节层就跳过注入，直接输出。
用法：python _add_detail_layer.py
"""
import os, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "MMD-个人向学习目录-初音绿-深字.html")
OUT = os.path.join(BASE, "index.html")

ANCHOR = ".author-banner{aspect-ratio:3/1;object-fit:cover;object-position:left center}}"

MARK = "/* —— 细节层：不改变布局与结构，只补不可见的体验 —— */"

LINES = [
    "  " + MARK,
    "  ::selection{background:#BFF0EB;color:#08322E}",
    "  /* 39C5BB 在白底画焦点环对比不足，故焦点环用同族加深色；不改任何文字/色块配色 */",
    "  :focus-visible{outline:2px solid #0F6E6B;outline-offset:2px}",
    "  .skip-link:focus{outline:2px solid #0F6E6B;outline-offset:2px}",
    "  @media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}",
]

if not os.path.exists(SRC):
    print("[FAIL] 找不到 %s，请先跑第 4 步 _recolor_miku_dark.py" % os.path.basename(SRC))
    raise SystemExit(1)

s = open(SRC, encoding="utf-8", newline="").read()

if MARK in s:
    print("[SKIP] 源文件已含细节层，直接输出")
else:
    if s.count(ANCHOR) != 1:
        print("[FAIL] 插入锚点出现 %d 次（应为 1 次），无法安全定位" % s.count(ANCHOR))
        raise SystemExit(1)
    s = s.replace(ANCHOR, ANCHOR + "\r\n\r\n" + "\r\n".join(LINES), 1)
    print("[OK] 已注入细节层")

open(OUT, "w", encoding="utf-8", newline="").write(s)

raw = s.encode("utf-8")
print("[OK] 写出 index.html：%d 字节" % len(raw))
print("     md5 %s" % hashlib.md5(raw).hexdigest())
