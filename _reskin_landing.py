# -*- coding: utf-8 -*-
"""
把 315 篇离线审阅页「换皮」成 MMD 个人向学习目录（只改头尾，不碰数据与 JS 逻辑）。

用法：python _reskin_landing.py
输入：MMDYBK-离线审阅页.html（build.py 的产物，只读）
输出：MMD-个人向学习目录.html
依赖：同目录 _logo96.png（Miku 头像，96x96）
"""
import base64
import hashlib
import os
import shutil
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "MMDYBK-离线审阅页.html")
OUT = os.path.join(BASE, "MMD-个人向学习目录.html")
LOGO = os.path.join(BASE, "_logo96.png")
BANNER = os.path.join(BASE, "_bili_banner.jpg")

DATA_START = "const DATA = "
DATA_END = ";\r\nconst STORE_KEY"


def crlf(s):
    return s.replace("\n", "\r\n")


def must_replace(text, old, new, label):
    n = text.count(old)
    if n != 1:
        sys.exit("[FAIL] %s: 期望命中 1 次，实际 %d 次，已中止（未写文件）" % (label, n))
    return text.replace(old, new, 1)


def main():
    if not os.path.exists(LOGO):
        sys.exit("[FAIL] 缺少 _logo96.png")
    if not os.path.exists(BANNER):
        sys.exit("[FAIL] 缺少 _bili_banner.jpg")
    html = open(SRC, "rb").read().decode("utf-8")
    if "<title>MMD 个人向学习目录" in html:
        sys.exit("[FAIL] 输入文件看起来已经是换皮版，请用 build.py 重新生成原始页再跑")

    # ---- 数据段指纹（改前）----
    i = html.index(DATA_START) + len(DATA_START)
    j = html.index(DATA_END, i)
    data_hash_before = hashlib.sha256(html[i:j].encode("utf-8")).hexdigest()

    # ---- 1. title / description ----
    html = must_replace(
        html,
        '<meta name="description" content="MMDYBK 教程分类 · 全量 315 篇离线审阅页：可按一级/二级/三级/类型/置信度/状态筛选，逐篇看证据与分类理由，并做同意/待定/改一下标记（存本机、可导出）。">',
        '<meta name="description" content="MMD 个人向学习目录 · 316 篇 MMD 教程索引：按入门 / 渲染 / MME / 模型等分类筛选，只收录原文链接，不提供下载。">',
        "meta description",
    )
    html = must_replace(
        html,
        "<title>MMDYBK 分类审阅 · 全量 315 篇 · 离线</title>",
        "<title>MMD 个人向学习目录 · 316 篇教程索引</title>",
        "title",
    )

    # ---- 2. 页眉品牌 ----
    old_brand = crlf("""    <div class="brand">
      <span class="brand-mark" aria-hidden="true">审</span>
      <div class="brand-text">
        <strong>MMDYBK</strong>
        <span class="brand-sub">教程分类 · 全量 315 篇离线审阅</span>
      </div>
    </div>""")
    new_brand = crlf("""    <div class="brand">
      <img class="brand-mark" src="__LOGO_B64__" alt="MikuMikuDance" width="40" height="40">
      <div class="brand-text">
        <strong>MMD</strong>
        <span class="brand-sub">个人向学习目录</span>
      </div>
    </div>""")
    html = must_replace(html, old_brand, new_brand, "brand")

    # ---- 2b. 去掉审阅页专用的三个状态标签（离线审阅 / 未发布 / 不改 xlsx / 站点）----
    html = must_replace(
        html,
        crlf("""    <div class="topbar-meta">
      <span class="pill"><span class="live-dot" aria-hidden="true"></span>离线审阅</span>
      <span class="pill gray">未发布</span>
      <span class="pill gray">不改 xlsx / 站点</span>
    </div>
"""),
        "",
        "topbar-meta（三个状态标签）",
    )

    # ---- 3. hero ----
    old_hero = crlf("""  <section class="hero" aria-labelledby="pageTitle">
    <div class="eyebrow">REVIEW · 315 TUTORIALS</div>
    <h1 id="pageTitle">先读正文，<br><em>再给分类。</em></h1>
    <p class="lead">全量 315 篇已选教程的分类结果审阅页。可按一级 / 二级 / 三级 / 类型 / 置信度 / 状态筛选，点开任一篇看正文证据、分类理由与备注；对每篇标记「同意 / 待定 / 改一下」，标记只存在本机浏览器，可一键导出。</p>
    <div class="overview" id="overview" aria-label="总览统计"></div>
  </section>""")
    new_hero = crlf("""  <section class="hero" aria-labelledby="pageTitle">
    <div class="eyebrow">VIEW · <span id="eyebrowCount">315</span> TUTORIALS</div>
    <div class="hero-head">
      <img class="hero-avatar" src="__LOGO_B64__" alt="" width="72" height="72" aria-hidden="true">
      <h1 id="pageTitle"><span class="h1-latin">MikuMikuDance</span><br><em>个人向学习目录</em></h1>
    </div>
    <div class="lead">
      <p class="hello">大家好！可以叫我<strong>芋泥</strong>，B 站 id：<a class="credit" href="https://space.bilibili.com/3546784043371471" target="_blank" rel="noopener">芋芋泥泥布布丁</a></p>
      <p>制作本站点的初衷，是为了帮助希望进行 MMD 创作却不知所措的萌新找到方向，同时也制作一个方便 MMDer 查询、查漏的目录。<strong>本站点推荐在电脑端浏览。</strong></p>
      <p>萌新可以从<strong>「入门 - 基本知识与操作」</strong>中的视频看起，然后结合「入门」下其他的分级和文章学习。你不需要全部仔细看完，选择一两个入门教程认真看，其他的专栏点开扫一眼，你应该能够理解自己接下来想要看什么 / 做什么。</p>
      <p>本站点只提供使用 MikuMikuDance 本体制作的 MMD 相关教程。<strong>只提供原文链接，不提供原文。</strong></p>
      <p>本站点的网页初稿、页面渲染、抓取标题等相关工作由 AI 完成；内容收集工作由本人、ElyMeteor、星辕枫在此，与本人大量使用 MMD-YBK 的内容完成（见下方鸣谢）；检查内容、细化分类由本人完成；建站相关部分感谢YU4106的协助，也感谢流殇晓萤_给出的宝贵意见。由于本人水平十分有限，分类与收集必然出现纰漏，因此留下了审查痕迹与导出意见的途径，供各位参考使用。</p>
      <p class="thanks">特别鸣谢：每一位出现在本站的创作者！</p>
      <p class="thanks">鸣谢：<a class="credit" href="https://mmdybk.vercel.app/" target="_blank" rel="noopener">MMD-YBK</a></p>
      <details class="origin">
        <summary>关于 MMD-YBK 与本站内容来源</summary>
        <p>最初，我打算仅靠个人和朋友的收藏内容完成本站点整理。在制作到一半的时候，我通过朋友了解到了 <a class="credit" href="https://mmdybk.vercel.app/" target="_blank" rel="noopener">MMD-YBK</a> 这个网站。该站点用爱发电，收录了 500 余条各平台的 MMD 教程与参考，并在 GitHub 上开源，是相当优质的学习目录。只是该站点在几年前停止更新维护了，无法在国内正常访问，于是我没能在初学时得知这一网站。我在思考后，擅自决定使用该项目来完成我的站点。在用 AI 进行初步删去无效链接、进行初步分类后，我自行手动检查原链接内容，进行下一步筛选与细化分类，最终筛选出两百多篇文章。加上我和我的朋友筛选收藏的约一百篇（去重后）文章或视频，成为了该站点的初稿。该站点极大丰富了本站点的内容，对此表示特别感谢。</p>
        <p class="origin-name">MMD-YBK</p>
        <dl class="origin-credits">
          <dt>主编</dt><dd>吃爆米花的小熊</dd>
          <dt>设计</dt><dd>暗月、lian初音、HGP、40-SK Mod.94㍿</dd>
          <dt>小编</dt><dd>ARonisc、尕尕、夏尔、RGL、这个瓜好甜</dd>
          <dt>素材搜集</dt><dd>老王、Arsenic、6x5、asuka、zip、多隆子</dd>
        </dl>
      </details>
    </div>
    <div class="overview" id="overview" aria-label="总览统计" hidden></div>
  </section>""")
    html = must_replace(html, old_hero, new_hero, "hero")

    # ---- 4. 页脚 ----
    old_footer = crlf("""<footer class="footer">
  <p><b>离线审阅页</b> · 构建于 <span id="buildStamp">—</span> · 数据来源：最终版 <code>assignments.csv</code>（315 行 = 原 243 篇 + 新增 72 篇）。分类方案与审阅标记只保存在本机浏览器 localStorage；可导出审阅记录 JSON。页面不含正文与封面，不向外部上传任何内容。</p>
  <p>未修改工作簿、主表或站点；未发布。链接状态只说明页面还在，不代表已获授权，也不代表教程质量。「待我过目」原含 placeholder、其他渲染器、锚点冲突三类，原 39 篇已于 2026-10-26 复核销记；2026-10-27 新增 70 篇中，28 条视频、渲染器兜底与「其他」类条目按规则重新标为「待我过目」（⚑ 回升属正常，非数据回退）；486 的锚点冲突字段仍保留，仅样张/站点待「定稿并写回」。</p>
</footer>""")
    new_footer = crlf("""<footer class="footer">
  <p class="footer-stamp">MMD 个人向学习目录 · 最后更新 <span id="buildStamp">—</span></p>
  <div class="principles">
    <div class="principle">
      <div class="p-head"><span class="p-no">01</span><span class="p-ico" aria-hidden="true">📚</span></div>
      <p>本站点公开免费，我只做搜集、归类与简介，介绍原作者与分享原链接，不提供文件下载、搬运资源，尽力避免二次配布操作</p>
    </div>
    <div class="principle">
      <div class="p-head"><span class="p-no">02</span><span class="p-ico" aria-hidden="true">📺</span></div>
      <p>由于我主要在 B 站活动，所以本站点出现的视频链接绝大部分指向 B 站，我对其他平台的优质教程了解不多，请见谅</p>
    </div>
    <div class="principle">
      <div class="p-head"><span class="p-no">03</span><span class="p-ico" aria-hidden="true">🙇</span></div>
      <p>如果有作者不希望自己的作品出现在这里，请联系我，我会致歉并下撤。</p>
    </div>
  </div>
  <figure class="author-card">
    <a class="author-media" href="https://space.bilibili.com/3546784043371471" target="_blank" rel="noopener">
      <img class="author-banner" src="__BILI_B64__" alt="芋芋泥泥布布丁的 B 站主页头图" width="1920" height="265" loading="lazy">
    </a>
    <figcaption class="author-foot">
      <span>本站由 <strong>芋泥</strong> 维护</span>
      <a class="author-link" href="https://space.bilibili.com/3546784043371471" target="_blank" rel="noopener">B 站主页 ↗</a>
    </figcaption>
  </figure>
</footer>""")
    html = must_replace(html, old_footer, new_footer, "footer")

    # ---- 5. CSS ----
    css = crlf("""  /* ---------- 个人向学习目录 · 换皮 ---------- */
  .brand-mark{width:40px;height:40px;border-radius:10px;background:none;object-fit:cover;
    border:1px solid var(--line);box-shadow:0 1px 2px rgba(20,30,50,.08);flex:none}
  .brand-text{display:flex;flex-direction:column;justify-content:center;line-height:1.35}
  .brand-text strong{font-size:16px}
  #overview{display:none!important}
  .hero-head{display:flex;align-items:center;gap:16px;margin:6px 0 10px}
  .hero-avatar{width:72px;height:72px;border-radius:16px;object-fit:cover;flex:none;
    border:1px solid var(--line);box-shadow:0 2px 8px rgba(20,30,50,.10)}
  .hero-head h1{margin:0}
  .hero h1 .h1-latin{display:inline-block;font-size:34px;line-height:1.15;letter-spacing:.01em;
    font-weight:800;color:#39C5BB;-webkit-text-stroke:.55px #0e9c92;paint-order:stroke fill}
  .hero h1 em{font-size:28px;font-weight:700;letter-spacing:.02em}
  .lead{max-width:780px;color:#374151;font-size:16px;line-height:1.7}
  .lead p{margin:0 0 13px;text-wrap:pretty}
  .lead p:last-child{margin-bottom:0}
  .lead strong{font-weight:700;color:#111827}
  .lead .hello{font-size:17px;color:var(--ink);margin-bottom:16px}
  .lead .hello strong{color:var(--accent)}
  .lead .thanks{color:var(--ink);font-weight:600}
  .credit{background:var(--accent-soft);color:var(--accent);font-weight:700;padding:1px 6px;
    border-radius:5px;text-decoration:none;-webkit-box-decoration-break:clone;box-decoration-break:clone}
  .credit:hover{text-decoration:underline}
  details.origin{margin-top:12px;border-top:1px dashed var(--line);padding-top:10px;
    font-size:13.5px;color:#6b7280;line-height:1.85}
  details.origin summary{cursor:pointer;color:var(--accent);font-weight:600;list-style:none;
    display:inline-flex;align-items:center;gap:6px;outline:none}
  details.origin summary::-webkit-details-marker{display:none}
  details.origin summary::before{content:"▸";display:inline-block;transition:transform .15s}
  details.origin[open] summary::before{transform:rotate(90deg)}
  details.origin summary:hover{text-decoration:underline}
  details.origin p{margin:10px 0}
  .origin-name{font-weight:700;color:var(--ink);margin-top:14px!important;letter-spacing:.02em}
  .origin-credits{display:grid;grid-template-columns:80px 1fr;gap:2px 12px;margin:6px 0 0}
  .origin-credits dt{color:var(--muted);font-weight:600}
  .origin-credits dd{margin:0}
  .footer-stamp{margin:0 0 14px;color:var(--muted)}
  .principles{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}
  .principle{background:var(--panel);border:1px solid var(--line);border-radius:12px;
    padding:14px 16px;box-shadow:var(--shadow)}
  .principle p{margin:8px 0 0;font-size:13px;line-height:1.75;color:#4b5563}
  .p-head{display:flex;align-items:center;gap:8px}
  .p-no{font-size:12px;font-weight:700;color:var(--accent);letter-spacing:.04em}
  .p-ico{font-size:18px;line-height:1}
  .author-card{margin:16px 0 0;border:1px solid var(--line);border-radius:14px;overflow:hidden;
    background:var(--panel);box-shadow:var(--shadow)}
  .author-media{display:block;line-height:0}
  .author-banner{display:block;width:100%;height:auto}
  .author-media:hover .author-banner{filter:brightness(1.04)}
  .author-foot{display:flex;align-items:center;justify-content:space-between;gap:12px;
    padding:10px 16px;font-size:12.5px;color:var(--muted);border-top:1px solid var(--line)}
  .author-foot strong{color:var(--ink)}
  .author-link{color:var(--accent);font-weight:600}
  @media(max-width:600px){.hero-avatar{width:56px;height:56px;border-radius:12px}.hero-head{gap:12px}
    .hero h1 .h1-latin{font-size:26px}.hero h1 em{font-size:22px}.lead{font-size:15px}
    .author-banner{aspect-ratio:3/1;object-fit:cover;object-position:left center}}
</style>""")
    html = must_replace(html, "</style>", css, "css")

    # ---- 6. eyebrow 数字跟随数据 ----
    html = must_replace(
        html,
        crlf("renderOverview();\n"),
        crlf("renderOverview();\nconst _ec=document.getElementById('eyebrowCount'); if(_ec) _ec.textContent=records.length;  // 篇数跟随数据\nconst _tn=document.getElementById('treeNote'); if(_tn) _tn.textContent='全量 · '+records.length+' 篇';  // 侧栏计数跟随数据\ndocument.title='MMD 个人向学习目录 · '+records.length+' 篇教程索引';  // 标签页标题跟随数据\n"),
        "eyebrow count",
    )

    # ---- 7. 内嵌头像 ----
    b64 = base64.b64encode(open(LOGO, "rb").read()).decode("ascii")
    html = html.replace("__LOGO_B64__", "data:image/png;base64," + b64)
    if "__LOGO_B64__" in html:
        sys.exit("[FAIL] 头像占位符未替换干净")
    bb64 = base64.b64encode(open(BANNER, "rb").read()).decode("ascii")
    html = html.replace("__BILI_B64__", "data:image/jpeg;base64," + bb64)
    if "__BILI_B64__" in html:
        sys.exit("[FAIL] B 站头图占位符未替换干净")

    # ---- 校验 ----
    k = html.index(DATA_START) + len(DATA_START)
    m = html.index(DATA_END, k)
    if hashlib.sha256(html[k:m].encode("utf-8")).hexdigest() != data_hash_before:
        sys.exit("[FAIL] DATA 段被意外改动，已中止")
    for token in ("__DATA__", "MMDYBK 分类审阅", "先读正文"):
        if token in html:
            sys.exit("[FAIL] 残留旧标记：%s" % token)
    if html.count('id="buildStamp"') != 1:
        sys.exit("[FAIL] buildStamp 数量异常")

    # ---- 写文件 ----
    if os.path.exists(OUT):
        shutil.copy2(OUT, OUT + ".bak-" + time.strftime("%Y%m%d-%H%M"))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(html)
    print("[OK] 已生成 %s（%d 字节）" % (os.path.basename(OUT), os.path.getsize(OUT)))
    print("[OK] DATA sha256 未变：%s" % data_hash_before[:16])
    print("[OK] 头像 base64 %d 字符" % len(b64))
    print("[OK] B 站头图 base64 %d 字符" % len(bb64))


if __name__ == "__main__":
    main()
