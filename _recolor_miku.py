# -*- coding: utf-8 -*-
"""复制原站，只把墨青（#1f8a8a 系）换成初音绿 #39C5BB 系。其余一字不动。"""
import re, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "MMD-个人向学习目录.html")
OUT = os.path.join(HERE, "MMD-个人向学习目录-初音绿.html")

src = open(SRC, encoding="utf-8").read()
s = src

# 墨青 -> 初音绿（只动这 3 个色值）
MAP = [
    ("--accent:#1f8a8a", "--accent:#39C5BB"),
    ("--accent-soft:#e4f3f3", "--accent-soft:#E7F9F7"),
    ("#36b0a8", "#6FD8CF"),          # 进度条渐变的浅端，跟着提亮
]
for a, b in MAP:
    n = s.count(a)
    assert n == 1, "锚点不唯一: %s (%d)" % (a, n)
    s = s.replace(a, b)

# 记录一次，方便回滚核对
print("替换：", " | ".join("%s→%s" % (a.split(':')[-1], b.split(':')[-1]) for a, b in MAP))
print("src md5:", hashlib.md5(src.encode()).hexdigest()[:12])
print("out md5:", hashlib.md5(s.encode()).hexdigest()[:12])
print("字节数：%d → %d（差 %+d）" % (len(src.encode()), len(s.encode()),
                                 len(s.encode()) - len(src.encode())))

# 除颜色外必须完全一致：把颜色还原后应与原文一模一样
back = s
for a, b in MAP:
    back = back.replace(b.split(":")[-1], a.split(":")[-1])
print("除颜色外与原文一致：", back == src)

open(OUT, "w", encoding="utf-8").write(s)
print("写出:", OUT)
