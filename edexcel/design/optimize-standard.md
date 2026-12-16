# 课件优化提示词（四柱标准 · 可直接粘贴使用）

> 用途：每次要对某一页课件做整改时，把本文整段作为提示词，配合目标页面路径使用。
> 定稿日期：2026-12-16（Topic C 六页跑完之后定稿，已验证可复用）。

---

## 0. 开工前必做（不许跳）

1. **整页读完**，不要只看片段或 grep 结果就动手。判断「内容站不站得住、是否按课本写、评价准则是否落实」必须建立在读全页的基础上。
2. 把该页涉及的研究/数字，与课本原文（`recheck_book2/ch*.txt` 或 OCR 全文、PDF 对应页）逐条对上；对不上就以课本为准并记录。
3. 先出一张「四柱缺口表」（视觉 / 互动 / 引导 / 学术准确性），再动手；不要在没看全的情况下改。

---

## 1. 四柱标准（每页都要满足）

### ① 视觉辅助
- 每页 **≥2 个视觉**，优先课本原图（plate），其次手绘 SVG 概念图。
- SVG 只画「关系、流程、结构」，不画装饰；图必须在正文里被引用（"the figure below…"），不能孤零零摆着。
- 图要自解释：标题/图注写清读法；箭头落盒、线不穿字、标签不出界。
- 新 SVG 用 `.figure` 包裹并给白底（`.figure svg{background:#fff}`），暗色模式下仍可读。

### ② 互动辅助
- 每页 **≥1 个真动手**：拖拽分类 `.drag-quiz`（`.dq-*`）优先，其次先猜 `.sc-predict`、可拖点散点图等。
- 每张拖拽卡必须带 `data-why`，且是**纯解释**（说清为什么、哪句话是得分点），不带 "Correct." 前缀。
- 拖拽题要考「能/不能说」这种判断，不是背词；放错只抖动，放对才出 why。
- 每个互动都要有 `dq-status` 进度与 `dq-reset`。

### ③ 引导辅助（夹层式）
- 目标/quick-summary 之后插 `#s0` 开场情景：
  - 四要素 `.sc-item`：背景 / 角色 / 任务 / 目标（`.sc-badge` 做标签）。
  - `.sc-predict` 先猜：三选项**全中文**，正确项 `data-ok="1"` 且固定在第 2 个（index 1）。
  - `.sc-ask` 追问：1–2 个开放题，`.sc-ask-step` 逐级解锁（下一步 `locked` + `disabled`，上一步提示打开才放行），块尾 `.ask-land`。
- 相关节末放 `.green-box` **Close the loop**，回到开头情景把话说圆。
- `secWhy` 是两级数组（题 → 选项），单题也要包 `[[w,w,w]]`；why 不带 verdict 前缀（由 `mcAns` 统一加）。

### ④ 学术准确性（最硬的一条）
- **研究必须在课本里**；不在课本的（如 Popma 2007、Hutchings & Mednick 1975）要标注来源性质，不能伪装成课本内容。
- **AO3 方向性主张必须由「具名研究 + 数字」支撑**（谁、哪年、多少人、什么结果）。
- **方法学批评不需要第二个研究**：相关设计、小样本、自愿者偏差、横截面等，属于对已引研究的批评，直接写即可。
- 数字、人名、年份、样本量、脑区结论一律只取原文；**禁编造实验数字**；课本印错要按 errata 处理并在页内说明。
- 评价统一「主张 → 证据（人名/数字）→ 链接」的绿/红卡条目式，卡后给 verdict 句。

---

## 2. 文字标准

- 学生 = 零基础高中生：短句、口语、直接对学生说话；一句一个意思；不用从句套从句。
- 正文英文为主，中文只做三层：① 术语首次 `term（中文）`；② 卡点括注（一段最多一处）；③ `cn-note` 只做逻辑总结 + 记忆锚点。
- 禁硬塞类比/比喻；理解靠逻辑顺承（研究问了什么 → 怎么设计 → 结果推出什么）。
- 禁教师视角词（必考、⚠️）；真题出处码学生端不出现，只写「考过几次」。
- **中文文案必须过 `ai-flavor-ban` 到 0**（破折号 `——`、不是而是、三连排比顿号、的的三连）。
- **CJK 碎片正则到 0**：`汉字 + 空格 + 英文 + 空格 + 汉字` 一律去掉空格或改用全角括号。

---

## 3. 执行流程（固定顺序）

1. 整页读完 → 与课本对齐 → 出缺口表。
2. 写 `_fix_<page>_overhaul.py`：所有注入用**唯一锚点 + `assert count == 1`**，全部通过才写盘。
   - 页面结构差异要认：`<div class="section">` vs `<section class="section">`；`body.dark` vs `body.dark-mode`；旧页 `--card-bg`。
   - CSS/JS 不要重抄：从已通过质检的 ch17（`edexcel/3.2-methods/index.html`）抽 `/* ===== TC-KIT` 段与 `window.mcAns` 之后的逻辑，按目标页把 `.dark-mode` 换成 `body.dark`、删掉与页面自有类冲突的段落（如自带 `.green-box`）。
3. 跑质检：
   - `node --check` 每段 script；
   - `ai-flavor-ban` → 0；
   - CJK 碎片正则 → 0；
   - div / section 数量平衡；
   - Playwright（`_qc_*.py`）：先猜正确项反馈、verdict 不重复、追问解锁、每个拖拽全部放对、无 pageerror、420px 下 `scrollWidth == clientWidth`；
   - 新 SVG 用 `ViewImage` 目检一次（不截图堆量）。
4. commit + `git -c http.version=HTTP/1.1 push origin main`（超时重试）。
5. 线上验证：HTTP 200 + 体积变化 + 关键字命中（Pages 异步，约 40–60s，必要时再等一次）。
6. 写当日 memory + 更新 MEMORY.md 进度。

---

## 4. 移动端与暗色（已知坑）

- ≤600px：nav 折行、breadcrumb nowrap 横滚、`scroll-margin-top:104px`、`table{display:block;overflow-x:auto}`、`svg{width:100%}`。
- 页面里若图片带内联 `style="max-width:420px"`，必须 `.fig{max-width:100%!important}` 才能压住。
- 内容被撑宽时：`.page-layout > main, .section { min-width: 0 }`。
- 暗色：旧页 `body.dark` 不会重定义 `--text/--card-bg`，要逐项覆写；SVG 固定色要么给白底，要么用 `body.dark .figure [fill="#dc2626"]{fill:#f87171}` 覆盖。

---

## 5. 复用资产

- `_fix_ch17_overhaul.py`（CSS/JS 复用 + 锚点写法）
- `_qc_ch17.py`（Playwright 断言模板）
- `_fix_ch16_flavor.py`（中文去味替换写法）
- 线上验证：`curl -s -o /tmp/x.html -w "%{http_code}" <url>` + 关键字 grep
