# -*- coding: utf-8 -*-
"""一键重建 index.html。

    python make.py

从 source/assignments.csv + template.html 出发，依次跑 5 步，
最终写出 index.html —— 也就是部署到 mmd.nuist.dev 的那份页面。

任何一步失败都会立即中止，index.html 保持上一次的完整状态，不会被半成品覆盖。
"""
import os, sys, subprocess, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("build.py",              "① 数据 + 模板 → 离线审阅页"),
    ("_reskin_landing.py",    "② 审阅页 → 个人向学习目录页"),
    ("_recolor_miku.py",      "③ 换成初音绿配色"),
    ("_recolor_miku_dark.py", "④ 绿底白字 → 深青字"),
    ("_add_detail_layer.py",  "⑤ 补细节层 → index.html"),
]

env = dict(os.environ)
env["PYTHONUTF8"] = "1"
env["PYTHONIOENCODING"] = "utf-8"

for i, (script, desc) in enumerate(STEPS, 1):
    print("\n" + "-" * 56)
    print("第 %d/5 步  %s" % (i, desc))
    print("-" * 56)
    path = os.path.join(BASE, script)
    if not os.path.exists(path):
        print("[FAIL] 缺少脚本 %s" % script)
        sys.exit(1)
    r = subprocess.run([sys.executable, path], cwd=BASE, env=env)
    if r.returncode != 0:
        print("\n[FAIL] 第 %d 步 %s 失败（退出码 %d），已中止。" % (i, script, r.returncode))
        print("       index.html 未被覆盖，线上仍是上一版。")
        sys.exit(1)

out = os.path.join(BASE, "index.html")
raw = open(out, "rb").read()
print("\n" + "=" * 56)
print("重建完成")
print("=" * 56)
print("文件：index.html")
print("大小：%d 字节" % len(raw))
print("md5 ：%s" % hashlib.md5(raw).hexdigest())
print("\n接下来：确认页面正常后，git 提交并推送即可自动部署。")
