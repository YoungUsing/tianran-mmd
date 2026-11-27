# AGENTS.md — 给接手这个仓库的 AI

> 用户不懂网页制作，这个站点由 AI 生成。你的改动必须是**可重建**的，
> 不要留下"改了产物但源没改"的状态。
>
> **动手前先读第十一节「协作方式」**，那里写了怎么跟这位用户打交道、以及目录边界。

## 一、这是什么

单页静态站点，**无框架、无 npm、无构建工具链**。

- 线上：https://mmd.nuist.dev （Cloudflare Pages，推 main 自动部署）
- 内容：316 篇 MMD 教程的分类索引
- 形态：单个 `index.html`，所有数据内嵌在 `const DATA = {...}` 一长行里
- 运行环境：浏览器直接打开即可，无后端

## 二、唯一正确的工作方式

```
改内容 → source/assignments.csv
改样子 → template.html
改完   → python make.py
```

**绝对不要直接编辑 `index.html`。** 它是产物，下次重建会被完整覆盖。
同理，目录里另外 4 个 `.html` 中间产物也都是产物，已写进 `.gitignore`。

## 三、构建链（5 步，串联，逐级精确字符串替换）

| 步 | 脚本 | 输入 → 输出 | 做了什么 |
|---|---|---|---|
| 1 | `build.py` | `source/assignments.csv` + `template.html` → `MMDYBK-离线审阅页.html` | CSV 转 records JSON，替换模板里的 `__DATA__`；写入 `generatedAt` 时间戳 |
| 2 | `_reskin_landing.py` | 审阅页 → `MMD-个人向学习目录.html` | 审阅页改造成对外发布的目录落地页；把 `_logo96.png`、`_bili_banner.jpg` 转 base64 内嵌 |
| 3 | `_recolor_miku.py` | 目录页 → `-初音绿.html` | 三处换色：`#1f8a8a→#39C5BB`、`#e4f3f3→#E7F9F7`、`#36b0a8→#6FD8CF` |
| 4 | `_recolor_miku_dark.py` | 初音绿 → `-初音绿-深字.html` | 把压在绿底上的白字 `#fff` 改成深青 `#04342C`（对比度 2.13:1 → 6.44:1） |
| 5 | `_add_detail_layer.py` | 深字版 → `index.html` | 注入「细节层」CSS：选中色 / 键盘焦点环 / 减少动效降级 |

`make.py` 是这 5 步的串联入口，任一步失败即中止，不覆盖 `index.html`。

### 各步依赖的文件（删了就跑不通）

- 第 1 步需要 `template.html`（内含且仅含一处 `__DATA__`）与 `source/assignments.csv`
- 第 2 步需要 `_logo96.png`、`_bili_banner.jpg`
- 第 3/4/5 步依赖上一步的**固定文件名**产物，文件名不可改

## 四、脆弱点（改之前必读）

第 2、3、4 步全部靠 `assert s.count(frag) == 1` 做**精确字符串匹配**。
也就是说：

- 只要你动了 `template.html` 里的某段 CSS / HTML，第 2 步的锚点就可能匹配不上而报错；
- 报错时**不要绕过 assert 把校验删掉**，那会让后续替换错位；
- 正确做法是：改完 `template.html` 立刻跑 `python make.py`，看第 2 步卡在哪个锚点，
  再把该锚点同步更新到 `_reskin_landing.py` 里。

## 五、基准值（判断是否正常）

| 指标 | 正常值（2026-11-26 新增 #246 后） |
|---|---|
| `index.html` 大小 | **559,394 字节** |
| `index.html` 裸 md5 | `4b524275dccd82ec717353e11ff64518` |
| `index.html` md5（`generatedAt` 换成 `FIXED` 后） | `2776f8ff678b2f0ba3647db5ccd74e74` |
| 数据条数 | 316 |
| 行数 | 833 |

`generatedAt` 每次构建都会变成当前时间，所以**裸 md5 只有"那份没重建过的文件"才对得上**
—— 重建后必然变，不能拿它判断是否正常。

要比 md5，先把 `"generatedAt": "..."` 整段替换成固定值（如 `"FIXED"`）再算；
大多数情况直接看**字节数**就够。

> 改动流水（都是预期改动，不是坏了）：
> - 2026-11-26 文案改动前：557,636 字节 / 837 行 / 315 条（旧文档写 838 行属多算一行）
> - 删页眉三个状态标签 + 加「本站点推荐在电脑端浏览」+ 换鸣谢文案 → −100 字节
> - 新增 #246 合集条目 → +1,858 字节，条数 315 → 316

## 六、数据层

`source/assignments.csv`：316 行，UTF-8 **with BOM**（Excel 兼容），列名是中文。
`build.py` 顶部的 `cols` 字典是列名 ↔ 内部字段的映射，改表头必须同步改这里。

`data/assignments.jsonl`：**权威主数据**，一行一篇，含 CSV 里没有的
`sampleAnchor` / `textQuality` 等字段。历史纪律是"先改 jsonl，再派生 csv"，
但当前构建链只读 CSV。若两者冲突，以 jsonl 为准，并同步回 CSV。

`data/taxonomy.draft.json`：正式分类树（8 个一级，含 extensionPolicy）。
`data/manifest.json`：分类分布统计快照。

## 七、常见任务

- **改首页标题 / 介绍语 / 鸣谢** → 改 `_reskin_landing.py` 里的 `new_hero`、`new_footer`
  （对外那份文案是在第 2 步换皮时写进去的，`template.html` 里搜不到）
- **改审阅页的文案** → 搜 `template.html`（那份不对外发布）
- **去掉/保留页眉状态标签** → 在 `_reskin_landing.py` 的 `topbar-meta` 那段（第 2 步删掉 3 个标签）
- **加一篇教程** → CSV 加一行，`seq` 取当前最大值 +1，必填：标题/作者/平台/原链接/新一级/新二级
- **删一篇** → CSV 删行（`seq` 不要重排，留空号无妨）
- **调整分类** → 改该行的 新一级/新二级/新三级，注意与 `taxonomy.draft.json` 保持一致
- **换配色** → 改 `_recolor_miku.py` / `_recolor_miku_dark.py` 里的颜色映射表
- **加一段 CSS** → 优先加在 `template.html` 的 `</style>` 之前，再跑 make.py 看第 2 步是否还通得过

## 八、禁止事项

1. 直接编辑 `index.html` 或任何中间产物
2. 删除/重命名中间产物的固定文件名
3. 删掉脚本里的 `assert` 校验来"让它跑通"
4. 把 `.bak-*` 备份文件、`node_modules`、285 MB 的正文仓库（`MMDYBK-main`）搬进本仓库
5. 未经用户同意就 push（推送即触发线上部署）

## 九、发布

```bash
git add .
git commit -m "..."
git push
```

推送后 Cloudflare Pages 自动部署，约 1–2 分钟生效。

## 十、来源

本工程从 `D:\千问\Qoder\MMD相关\` 迁移而来，只保留了重建站点所必需的部分。
原始目录里还有 285 MB 的教程正文仓库、上游 xlsx 表、历史对话记录等，如需查阅可回原处找。

## 十一、协作方式（先读这节）

用户不懂网页技术，不写代码，整个站点完全依赖你维护。所以：

### 说话方式

- **说人话。** 不要汇报"我修改了 3 处 CSS 变量"，要说"首页那句介绍语我改短了，你看下"。
- 不要让他看日志、代码、md5 去"确认一下"。你自己核对，只把结果讲给他听。
- 涉及"要不要上线"这种决定，必须问他，不能替他决定。

### 做事方式

- **一次只改一件事。** 他没说清楚就先问，不要猜着顺手改一堆。
- 改完必须跑 `python make.py`，确认产物仍是 **557,636 字节**，再打开页面看效果。
- **不要擅自 push。** 推送即上线，必须他明确说"推"。

### 目录边界

- 仓库根目录 = 本文件所在目录（`tianran-mmd`）。
- 如果工作区根目录在更上层（例如 `MMD试验用`），工作区里其他一切内容都属历史遗留：
  **不读、不改、不引入。**
- 特别是 `MMD离线审阅页/`、`网站知识链教材/`、`_live_backup/` ——
  它们是旧副本和备份，与当前版本不一致，参考它们会改错。
- 不要为了"找参考"去翻上层目录。本仓库里已经有全部必要文件。

### 关于 Git 凭据

- 本机已装 Git Credential Manager。首次 `push` 会弹浏览器让用户登录 GitHub，
  **这一步必须由他本人操作**，你不要试图代替或绕过。
- 登录一次后凭据存入 Windows 凭据管理器，之后 push 自动复用，不用再管。
