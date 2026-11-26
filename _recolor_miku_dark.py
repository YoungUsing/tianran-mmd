# -*- coding: utf-8 -*-
"""在「初音绿」版基础上再复制一份，只把「压在绿底上的白字」改成深青 #04342C。
修法 1：浅绿填充 + 深字，对比度 2.13:1 → 6.44:1。其余一切照旧。"""
import os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "MMD-个人向学习目录-初音绿.html")
OUT = os.path.join(HERE, "MMD-个人向学习目录-初音绿-深字.html")
INK = "#04342C"

src = open(SRC, encoding="utf-8", newline="").read()
s = src

# (旧片段, 新片段) —— 每条都必须唯一命中
MAP = [
    # 分类树选中项
    (".tn.on{background:var(--accent);color:#fff}",
     ".tn.on{background:var(--accent);color:%s}" % INK),
    # 选中项右侧的计数角标：白蒙层改深蒙层，否则深字压浅蒙层会糊
    (".tn.on .tn-cnt{background:rgba(255,255,255,.25);color:#fff}",
     ".tn.on .tn-cnt{background:rgba(4,52,44,.14);color:%s}" % INK),
    # 树前面的展开三角
    ("border-radius:4px;background:var(--accent);color:#fff;font-size:9px",
     "border-radius:4px;background:var(--accent);color:%s;font-size:9px" % INK),
    # 展开全部 / 折叠全部
    (".tree-tools .accent{background:var(--accent);color:#fff;border-color:var(--accent)}",
     ".tree-tools .accent{background:var(--accent);color:%s;border-color:var(--accent)}" % INK),
    (".tree-tools .accent:hover{filter:brightness(1.06);color:#fff}",
     ".tree-tools .accent:hover{filter:brightness(1.06);color:%s}" % INK),
    # 面包屑最后一级
    (".crumb .c-step.last{background:var(--accent);color:#fff}",
     ".crumb .c-step.last{background:var(--accent);color:%s}" % INK),
    # 主按钮（导出记录 JSON）
    (".btn.primary{background:var(--accent);color:#fff;border-color:var(--accent)}",
     ".btn.primary{background:var(--accent);color:%s;border-color:var(--accent)}" % INK),
    (".btn.primary:hover{filter:brightness(1.05);color:#fff}",
     ".btn.primary:hover{filter:brightness(1.05);color:%s}" % INK),
    # 视图胶囊（「全部」那颗）
    (".chip.active{background:var(--accent);color:#fff;border-color:var(--accent)}",
     ".chip.active{background:var(--accent);color:%s;border-color:var(--accent)}" % INK),
    # 卡片序号 #315
    (".seq{font-size:12px;font-weight:700;color:#fff;background:var(--accent)",
     ".seq{font-size:12px;font-weight:700;color:%s;background:var(--accent)" % INK),
]

for a, b in MAP:
    n = s.count(a)
    assert n == 1, "锚点不唯一(%d)：%s" % (n, a[:60])
    s = s.replace(a, b)

print("改动规则 %d 条，全部唯一命中" % len(MAP))
print("字节：%d → %d" % (len(src.encode()), len(s.encode())))

# 逐字符差异统计
a, b = src, s
i, runs = 0, []
while i < len(a):
    if a[i] != b[i]:
        j = i
        while j < len(a) and a[j] != b[j]:
            j += 1
        runs.append(a[i:j] + " → " + b[i:j])
        i = j
    else:
        i += 1
print("相对初音绿版的差异段：", len(runs))
for r in runs:
    print("   ", r)

open(OUT, "w", encoding="utf-8", newline="").write(s)
print("写出:", OUT)
print("md5:", hashlib.md5(s.encode()).hexdigest()[:12])
