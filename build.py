# -*- coding: utf-8 -*-
import csv, json, os, sys, datetime, datetime

# 「待我过目」的复核销记口径：
# 基础规则 = 状态 placeholder/proposed，或落在「其他渲染器」，或存在锚点冲突；
# 但若「分析备注」里带有该标记，说明用户已逐篇复核通过、⚑ 已销，不再计入。
# 2026-10-26：用户确认 §七 的 39 篇（23 placeholder + 16 其他渲染器 + 486）全部合适，39 篇均已打标记。
REVIEW_CLEARED_MARKS = ("【用户复核确认 2026-10-26】", "【用户复核确认 2026-10-27】")

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "source", "assignments.csv")
TPL = os.path.join(BASE, "template.html")
OUT = os.path.join(BASE, "MMDYBK-离线审阅页.html")

cols = {
    "seq":"seq","标题":"title","作者":"author","平台":"platform","原链接":"url",
    "原一级":"origL1","原二级":"origL2","新一级":"newL1","新二级":"newL2","新三级":"newL3",
    "categoryStatus":"status","类型":"type","置信度":"confidence","已读正文":"readBody",
    "读取深度":"depth","证据来源":"evidenceSource","证据原文":"evidence","主渲":"mainRender",
    "渲染器标签":"rendererTags","其他标签":"otherTags","分类理由":"reason","边界说明":"boundary",
    "候选分类":"candidate","样张锚点":"anchor","锚点冲突":"anchorConflict",
    "用户备注":"userNote","分析备注":"analysisNote",
    "视频分P":"videoPages","视频时长":"videoDuration",
}

records = []
with open(SRC, encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        rec = {}
        for cn, en in cols.items():
            rec[en] = (row.get(cn) or "").strip()
        try:
            rec["seq"] = int(rec["seq"])
        except Exception:
            rec["seq"] = rec["seq"]
        rec["anchorConflict"] = (rec["anchorConflict"].lower() == "true")
        rec["reviewCleared"] = any(m in rec["analysisNote"] for m in REVIEW_CLEARED_MARKS)
        rec["needsReview"] = (
            (rec["status"] in ("placeholder", "proposed")
             or rec["newL2"] == "其他渲染器"
             or rec["anchorConflict"])
            and not rec["reviewCleared"]
        )
        records.append(rec)

# 统计
from collections import Counter
by_status = Counter(r["status"] for r in records)
by_conf = Counter(r["confidence"] for r in records)
need = sum(1 for r in records if r["needsReview"])
conflict = sum(1 for r in records if r["anchorConflict"])
cleared = sum(1 for r in records if r["reviewCleared"])
print("总篇数:", len(records))
print("状态:", dict(by_status))
print("置信度:", dict(by_conf))
print("待我过目:", need, " 锚点冲突:", conflict, " 已复核销记:", cleared)

meta = {
    "total": len(records),
    "generatedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
    "source": "assignments.csv（最终版，审计通过）",
    "byStatus": dict(by_status),
    "needsReview": need,
    "anchorConflict": conflict,
    "reviewCleared": cleared,
}
data = {"meta": meta, "records": records}

# 注入模板，避免 </script> 破坏
js = json.dumps(data, ensure_ascii=False)
js = js.replace("</", "<\\/")
with open(TPL, encoding="utf-8") as f:
    html = f.read()
html = html.replace("__DATA__", js)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print("已写出:", OUT, "大小(KB):", round(os.path.getsize(OUT)/1024, 1))
