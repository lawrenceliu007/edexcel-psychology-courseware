# -*- coding: utf-8 -*-
"""ch16 (3.1.4-3.1.6 body rhythms) 四柱整改：视觉(SVG)+互动(drag)+引导(scenario/追问/close-loop)。
只在内存中变换，全部 anchor 断言通过后才写回，失败不破坏文件。
"""
import io, sys

PATH = "edexcel/3.1.4-3.1.6-body-rhythms/index.html"

with io.open(PATH, "r", encoding="utf-8") as f:
    html = f.read()

def insert_before(html, anchor, content):
    assert html.count(anchor) == 1, "anchor not unique/missing: %r (count=%d)" % (anchor[:60], html.count(anchor))
    return html.replace(anchor, content + "\n" + anchor, 1)

def insert_at_section_end(html, following_comment, content):
    ci = html.index(following_comment)
    close = html.rfind("</section>", 0, ci)
    assert close != -1, "no </section> before comment %r" % following_comment[:40]
    return html[:close] + content + "\n" + html[close:]

# =====================================================================
# 1) CSS：情景层 .sh-* + 拖拽 .dq-* + 暗色变体 + .figure svg 白底
# =====================================================================
CSS = '''    /* ---- 情景层（sandwich / 先猜 / 追问） ---- */
    .sh-wrap { background: var(--card-bg); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; margin: 16px 0 18px; }
    body.dark .sh-wrap { background: #1e293b; border-color: #334155; }
    body.dark .sh-opt, body.dark .sh-fb, body.dark .sh-ask-a { background: #1e293b; border-color: #334155; }
    body.dark .sh-opt { color: #e2e8f0; }
    body.dark .sh-gq { color: #94a3b8; }
    body.dark .sh-opt.ok { background: rgba(22,163,74,.18); border-color: #22c55e; }
    body.dark .sh-opt.no { background: rgba(220,38,38,.16); border-color: #ef4444; }
    .sh-item { display: flex; gap: 11px; align-items: flex-start; margin: 0 0 12px; }
    .sh-tag { flex: 0 0 auto; min-width: 78px; text-align: center; font-size: .7em; font-weight: 700; color: var(--primary-dark); background: var(--highlight); border-radius: 6px; padding: 3px 8px; line-height: 1.55; }
    body.dark .sh-tag { background: #431407; color: #fdba74; }
    .sh-item p { margin: 0; font-size: .94em; line-height: 1.75; }
    .sh-q { font-size: 1.02em; font-weight: 700; color: var(--text); background: var(--highlight); border-left: 4px solid var(--primary); border-radius: 8px; padding: 12px 14px; margin: 4px 0 4px; line-height: 1.6; }
    body.dark .sh-q { background: #431407; color: #fed7aa; }
    .sh-gq { font-size: .8em; font-weight: 800; letter-spacing: .4px; text-transform: uppercase; color: var(--text-secondary); margin: 16px 0 8px; }
    .sh-opt { display: block; width: 100%; text-align: left; background: var(--card-bg); border: 1px solid var(--border); border-radius: 8px; padding: 9px 12px; margin-bottom: 7px; font-size: .88em; color: var(--text); cursor: pointer; font-family: inherit; line-height: 1.65; transition: border-color .15s, background .15s; }
    .sh-opt:hover:not(:disabled) { border-color: var(--primary); background: var(--highlight); }
    .sh-opt:disabled { cursor: default; }
    .sh-opt.ok { border-color: var(--correct); background: rgba(22,163,74,.09); }
    .sh-opt.no { border-color: var(--wrong); background: rgba(220,38,38,.07); }
    .sh-fb { display: none; margin-top: 8px; padding: 11px 13px; border-radius: 8px; font-size: .85em; line-height: 1.75; background: var(--card-bg); border: 1px solid var(--border); }
    .sh-fb.show { display: block; }
    .sh-fb b { color: var(--primary-dark); }
    body.dark .sh-fb b { color: #fdba74; }
    .sh-ask { margin: 20px 0 0; padding: 13px 15px; border-radius: 10px; background: rgba(202,138,4,.07); border: 1px solid rgba(202,138,4,.32); }
    body.dark .sh-ask { background: rgba(202,138,4,.13); }
    .sh-ask-h { font-size: .72em; font-weight: 800; letter-spacing: .5px; text-transform: uppercase; color: #a16207; margin: 0 0 10px; }
    body.dark .sh-ask-h { color: #fcd34d; }
    .sh-ask-step { margin: 0 0 12px; }
    .sh-ask-step:last-child { margin-bottom: 0; }
    .sh-ask-q { font-size: .9em; font-weight: 600; margin: 0 0 7px; line-height: 1.6; }
    .sh-ask-btn { font-family: inherit; font-size: .78em; font-weight: 600; padding: 4px 13px; border-radius: 20px; border: 1px solid #ca8a04; background: transparent; color: #a16207; cursor: pointer; transition: opacity .15s; }
    body.dark .sh-ask-btn { color: #fcd34d; border-color: #a16207; }
    .sh-ask-btn:disabled { opacity: .4; cursor: not-allowed; }
    .sh-ask-a { display: none; margin: 9px 0 0; padding: 10px 13px; background: var(--card-bg); border: 1px solid var(--border); border-left: 3px solid #ca8a04; border-radius: 6px; font-size: .85em; line-height: 1.75; }
    .sh-ask-a.show { display: block; }
    .sh-land { margin: 18px 0 0; font-size: .9em; font-weight: 600; color: var(--primary-dark); line-height: 1.7; }
    body.dark .sh-land { color: #fdba74; }
    .sh-back { margin: 14px 0 0; padding: 11px 15px; font-size: .85em; line-height: 1.7; background: rgba(234,88,12,.06); border-left: 3px solid var(--primary); border-radius: 0 8px 8px 0; }
    body.dark .sh-back { background: rgba(234,88,12,.13); }
    .sh-back span { display: block; font-size: .74em; font-weight: 800; letter-spacing: .5px; text-transform: uppercase; color: var(--primary-dark); margin-bottom: 4px; }
    body.dark .sh-back span { color: #fdba74; }

    /* ---- 拖拽排序 ---- */
    .drag-quiz { margin: 22px 0 10px; background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }
    body.dark .drag-quiz { background: #16213e; border-color: #334155; }
    .dq-head { font-size: .95em; font-weight: 700; margin: 0 0 4px; color: var(--primary-dark); }
    .dq-sub { font-size: .86em; color: var(--text-secondary); margin: 0 0 14px; }
    .dq-pool { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; min-height: 54px; }
    .dq-card { background: #fff; border: 1.5px solid #cbd5e1; border-radius: 9px; padding: 8px 11px; font-size: .84em; line-height: 1.5; cursor: grab; touch-action: none; -webkit-user-select: none; user-select: none; box-shadow: 0 1px 3px rgba(0,0,0,.07); max-width: 100%; }
    .dq-card:hover { border-color: var(--primary); }
    .dq-card.dq-drag { position: fixed; z-index: 999; cursor: grabbing; box-shadow: 0 10px 26px rgba(0,0,0,.22); pointer-events: none; }
    .dq-card.dq-picked { border-color: #ca8a04; box-shadow: 0 0 0 3px rgba(202,138,4,.25); }
    .dq-card.dq-wrong { border-color: #dc2626; animation: dq-shake .35s; }
    @keyframes dq-shake { 0%,100% { transform: translateX(0); } 25% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
    .dq-card.dq-done { cursor: default; background: #f0fdf4; border-color: #16a34a; }
    .dq-why { margin-top: 6px; font-size: .93em; color: #166534; border-top: 1px dashed #86efac; padding-top: 5px; }
    body.dark .dq-why { color: #86efac; border-top-color: #166534; }
    .dq-zones { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; }
    .dq-zone { background: #fff; border: 2px dashed #cbd5e1; border-radius: 10px; padding: 9px 10px; min-height: 100px; cursor: pointer; }
    .dq-zone.dq-over { border-color: var(--primary); background: #fff7ed; }
    .dq-zone h5 { margin: 0 0 7px; font-size: .82em; color: var(--primary-dark); }
    .dq-slot { display: flex; flex-direction: column; gap: 6px; }
    .dq-slot .dq-card { font-size: .78em; cursor: default; background: #f0fdf4; border-color: #16a34a; }
    .dq-status { margin-top: 11px; font-size: .85em; font-weight: 600; color: var(--text-secondary); }
    .dq-status.done { color: #166534; }
    .dq-reset { margin-top: 9px; background: none; border: 1px solid var(--border); border-radius: 6px; padding: 4px 12px; font-size: .8em; color: var(--text-secondary); cursor: pointer; }
    .dq-reset:hover { border-color: var(--primary); color: var(--primary); }
    body.dark .dq-card { background: #1e293b; border-color: #475569; color: #e2e8f0; }
    body.dark .dq-card.dq-done { background: rgba(22,163,74,.14); border-color: #4ade80; }
    body.dark .dq-zone { background: #1a1a2e; border-color: #475569; }
    body.dark .dq-zone.dq-over { background: rgba(234,88,12,.12); border-color: #fb923c; }
    body.dark .dq-zone h5, body.dark .dq-head { color: #fdba74; }
    body.dark .dq-status.done { color: #86efac; }
    body.dark .dq-reset { border-color: #475569; color: #94a3b8; }
    .dq-zones.dq-four { grid-template-columns: repeat(2, 1fr); }
    @media(min-width:900px){ .dq-zones.dq-four { grid-template-columns: repeat(4, 1fr); } }
    @media(max-width:640px){ .dq-zones { grid-template-columns: 1fr; } }

    /* ---- 概念 SVG：白底，暗色下依旧可读 ---- */
    .figure svg { background: #fff; border: 1px solid var(--border); border-radius: 10px; max-width: 100%; height: auto; box-shadow: 0 3px 12px rgba(0,0,0,.08); }
'''

# =====================================================================
# 2) JS：情景层（先猜 + 追问）+ 拖拽排序
# =====================================================================
JS = '''
<script>
/* Scenario layers: one-shot guess + progressive hints (generalised) */
(function () {
  var guessWrap = document.getElementById('shGuess');
  if (guessWrap) {
    var opts = Array.prototype.slice.call(guessWrap.querySelectorAll('.sh-opt'));
    var fb = document.getElementById('shFb');
    var answer = 1;
    var why = [
      '运动少、吃得多当然会让状态变差，但它更像"结果"而不是"原因"——为什么偏偏是冬天、每年都准时发作？这一章要找的是身体里跟着季节一起变化的那个机制。',
      '这一章拆的就是这一层：身体里有一套跟着光走的生物钟（昼夜节律、月经周期这些），冬天光照变短会把它打乱。选它不等于说运动和性格不重要，只是这一章只负责把"生物节律"这一层讲透。',
      '性格是长期稳定的，但 Maya 的发作有明显的季节规律——冬天来、春天走。用"性格内向"解释不了"为什么每年冬天准时出现"。这一章要的是能跟着光一起变化的、可测量的东西。'
    ];
    if (opts.length && fb) {
      opts.forEach(function (btn, i) {
        btn.addEventListener('click', function () {
          if (fb.classList.contains('show')) return;
          opts.forEach(function (b, j) {
            b.disabled = true;
            if (j === answer) b.classList.add('ok'); else b.classList.add('no');
          });
          fb.innerHTML = (i === answer ? '<b>对。</b> ' : '<b>再想想。</b> ') + why[i];
          fb.classList.add('show');
        });
      });
    }
  }

  Array.prototype.slice.call(document.querySelectorAll('.sh-ask')).forEach(function (ask) {
    var steps = Array.prototype.slice.call(ask.querySelectorAll('.sh-ask-step'));
    steps.forEach(function (step, i) {
      var btn = step.querySelector('.sh-ask-btn');
      var ans = step.querySelector('.sh-ask-a');
      if (!btn || !ans) return;
      if (i > 0) btn.disabled = true;
      btn.addEventListener('click', function () {
        ans.classList.add('show');
        btn.disabled = true;
        btn.textContent = '已展开';
        if (steps[i + 1]) steps[i + 1].querySelector('.sh-ask-btn').disabled = false;
      });
    });
  });
})();
</script>

<script>
/* Drag-and-drop sorter */
(function () {
  document.querySelectorAll('.drag-quiz').forEach(function (root) {
    var pool = root.querySelector('.dq-pool');
    var zones = Array.prototype.slice.call(root.querySelectorAll('.dq-zone'));
    var status = root.querySelector('.dq-status');
    var cards = Array.prototype.slice.call(root.querySelectorAll('.dq-card'));
    var total = cards.length;
    var placed = 0, picked = null, drag = null;

    function setStatus() {
      if (placed === total) {
        status.textContent = 'All ' + total + ' placed. Read the reason under each card — that sentence is what earns the mark.';
        status.classList.add('done');
      } else {
        status.textContent = placed + ' of ' + total + ' placed.';
        status.classList.remove('done');
      }
    }
    function clearPick() { if (picked) { picked.classList.remove('dq-picked'); picked = null; } }
    function resetCard(card) {
      card.classList.remove('dq-drag');
      card.style.position = ''; card.style.left = ''; card.style.top = ''; card.style.width = '';
    }
    function place(card, zone) {
      if (card.dataset.answer === zone.dataset.accept) {
        zone.querySelector('.dq-slot').appendChild(card);
        card.classList.add('dq-done');
        card.classList.remove('dq-picked', 'dq-wrong');
        resetCard(card);
        if (card.dataset.why && !card.querySelector('.dq-why')) {
          var p = document.createElement('div');
          p.className = 'dq-why';
          p.textContent = card.dataset.why;
          card.appendChild(p);
        }
        placed += 1; picked = null; setStatus();
        return true;
      }
      card.classList.add('dq-wrong');
      setTimeout(function () { card.classList.remove('dq-wrong'); }, 420);
      return false;
    }

    zones.forEach(function (z) {
      z.addEventListener('click', function () { if (picked) place(picked, z); });
    });

    cards.forEach(function (card) {
      card.addEventListener('pointerdown', function (e) {
        if (card.classList.contains('dq-done')) return;
        var r = card.getBoundingClientRect();
        drag = { card: card, dx: e.clientX - r.left, dy: e.clientY - r.top, w: r.width, moved: false };
        card.setPointerCapture(e.pointerId);
      });
      card.addEventListener('pointermove', function (e) {
        if (!drag || drag.card !== card) return;
        drag.moved = true;
        card.classList.add('dq-drag');
        card.style.width = drag.w + 'px';
        card.style.left = (e.clientX - drag.dx) + 'px';
        card.style.top = (e.clientY - drag.dy) + 'px';
        var el = document.elementFromPoint(e.clientX, e.clientY);
        var zone = el && el.closest ? el.closest('.dq-zone') : null;
        zones.forEach(function (z) { z.classList.toggle('dq-over', z === zone); });
      });
      card.addEventListener('pointerup', function (e) {
        if (!drag || drag.card !== card) return;
        var moved = drag.moved; drag = null;
        zones.forEach(function (z) { z.classList.remove('dq-over'); });
        card.classList.remove('dq-drag'); resetCard(card);
        if (!moved) {
          if (picked === card) { clearPick(); }
          else { clearPick(); picked = card; card.classList.add('dq-picked'); }
          return;
        }
        var el = document.elementFromPoint(e.clientX, e.clientY);
        var zone = el && el.closest ? el.closest('.dq-zone') : null;
        if (zone) place(card, zone);
      });
      card.addEventListener('pointercancel', function () {
        if (drag && drag.card === card) { drag = null; resetCard(card); }
      });
    });

    var reset = root.querySelector('.dq-reset');
    if (reset) reset.addEventListener('click', function () {
      cards.forEach(function (c) {
        c.classList.remove('dq-done', 'dq-wrong', 'dq-picked');
        var w = c.querySelector('.dq-why'); if (w) w.remove();
        pool.appendChild(c);
      });
      placed = 0; picked = null; setStatus();
    });

    setStatus();
  });
})();
</script>
'''

# =====================================================================
# 3) 内容块
# =====================================================================

SCENARIO = '''<!-- START HERE: OPENING SCENARIO -->
<section class="section" id="s0">
  <h2>🔎 Start Here — The Winter Switch（开场情景）</h2>

  <div class="sh-wrap">
    <div class="sh-item">
      <span class="sh-tag">情境<br>Setting</span>
      <p>Every October the same thing happens to Maya. By late afternoon the sky is already dark, and she is still in the library with three lamps on. You both live in the same flat, so you notice it before she does.</p>
    </div>
    <div class="sh-item">
      <span class="sh-tag">人物<br>Who</span>
      <p>Maya is your flatmate. In summer she is the first one up and she drags you to the gym. From November onwards she is a different person.</p>
    </div>
    <div class="sh-item">
      <span class="sh-tag">事件<br>Event</span>
      <p>She sleeps ten hours and still wakes up tired. She stops texting her friends back. She says she is "just not hungry", then eats a whole box of cereal at midnight. This happens every winter, and lifts again by April.</p>
    </div>
    <div class="sh-item">
      <span class="sh-tag">任务<br>Task</span>
      <p>Work out what is actually different about Maya in winter — what her body is doing on a clock she cannot see — and what you could actually do about it.</p>
    </div>
  </div>

  <div class="sh-q">Same flat, same Maya, same amount of work. The only thing that changed is the light. So why does less daylight rewrite her sleep, her mood and her appetite all at once?</div>

  <p class="sh-gq">先猜一个，不计分</p>
  <div id="shGuess">
    <button class="sh-opt">A. 冬天她运动变少了，吃得多又不动，所以整个人状态变差。</button>
    <button class="sh-opt">B. 她的身体里有一套跟着光线走的"生物钟"，冬天光照变短，把这套钟打乱了。</button>
    <button class="sh-opt">C. 她就是性格内向，冬天不爱出门见人，所以看起来情绪低落。</button>
    <div class="sh-fb" id="shFb"></div>
  </div>

  <div class="sh-ask" id="shAsk">
    <p class="sh-ask-h">想一想再点开</p>
    <div class="sh-ask-step">
      <p class="sh-ask-q">你说"光照变短"打乱了身体。可是身体看不见"季节"——它是通过什么"看到"冬天来了的？</p>
      <button class="sh-ask-btn">看提示</button>
      <div class="sh-ask-a">身体不会读日历，它读的是光。眼睛里的视网膜细胞把光信号传给大脑里的 SCN（视交叉上核），SCN 再命令松果体分泌或抑制褪黑素。冬天白天变短、天黑得早，SCN 收到的"白天"信号就少了——于是褪黑素分泌的时间变长，人就越睡越多、越睡越累。</div>
    </div>
    <div class="sh-ask-step">
      <p class="sh-ask-q">如果 Maya 的邻居跟她作息、性格都一样，只是住在冬天日照很长的南方城市，他的症状会一样吗？</p>
      <button class="sh-ask-btn">看提示</button>
      <div class="sh-ask-a">这正是用来检验"光是不是元凶"的思路。Michalak &amp; Lam (2002) 把 22 项研究合起来看，发现纬度越高（冬天光照越短）SAD 的患病率越高，相关达 0.66。反过来，如果搬到南方就缓解，说明问题更多出在光，而不是"性格内向"。这个推理链就是本章要教会你的评价逻辑。</div>
    </div>
  </div>

  <p class="sh-land">Keep Maya in your head. By the end of the chapter you will be able to name the clock inside her, point to the exact chemical it switches on and off, and weigh the evidence for the two main ways to fix it.</p>
</section>
'''

DRAG1 = '''<div class="drag-quiz">
  <p class="dq-head">🖐️ Sort it — which rhythm?（把这些现象拖到对应的节律类型）</p>
  <p class="dq-sub">Drag each card into the lane that matches its cycle length. Your exam answer needs you to name the <em>type</em> of rhythm, not just the example.</p>
  <div class="dq-pool">
    <div class="dq-card" data-answer="circadian" data-why="Sleep and wake repeat roughly once a day — that's a 24-hour (circadian) rhythm.">The sleep-wake cycle</div>
    <div class="dq-card" data-answer="circadian" data-why="Core body temperature rises in the day and falls at night, following a 24-hour cycle.">Core body temperature</div>
    <div class="dq-card" data-answer="ultradian" data-why="You cycle through several sleep stages in one night, so each stage repeats faster than once a day.">The stages of sleep in a night</div>
    <div class="dq-card" data-answer="ultradian" data-why="Eating happens a few times a day, so it repeats more often than once every 24 hours.">Eating meals</div>
    <div class="dq-card" data-answer="infradian" data-why="The menstrual cycle lasts about 28 days — longer than 24 hours.">The menstrual cycle</div>
    <div class="dq-card" data-answer="circannual" data-why="Hibernation is a yearly pattern of rest through the winter.">Hibernation in winter</div>
    <div class="dq-card" data-answer="circannual" data-why="Migration happens once a year, following the seasons.">Bird migration</div>
    <div class="dq-card" data-answer="circannual" data-why="SAD appears in autumn/winter and lifts in spring — an annual rhythm.">Seasonal affective disorder (SAD)</div>
  </div>
  <div class="dq-zones dq-four">
    <div class="dq-zone" data-accept="circadian"><h5>Circadian ≈ 24h</h5><div class="dq-slot"></div></div>
    <div class="dq-zone" data-accept="ultradian"><h5>Ultradian &lt; 24h</h5><div class="dq-slot"></div></div>
    <div class="dq-zone" data-accept="infradian"><h5>Infradian &gt; 24h</h5><div class="dq-slot"></div></div>
    <div class="dq-zone" data-accept="circannual"><h5>Circannual ≈ 1 yr</h5><div class="dq-slot"></div></div>
  </div>
  <p class="dq-status"></p>
  <button class="dq-reset" type="button">↺ Reset</button>
</div>
'''

SVG1 = '''<div class="figure">
  <svg viewBox="0 0 680 340" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="24-hour circadian rhythm: core body temperature and melatonin across the day">
    <rect x="0" y="0" width="680" height="340" fill="#ffffff"/>
    <rect x="50" y="20" width="178" height="250" fill="#eef2ff"/>
    <rect x="635" y="20" width="25" height="250" fill="#eef2ff"/>
    <text x="139" y="42" font-size="12" fill="#6366f1" text-anchor="middle">asleep (23:00–07:00)</text>
    <line x1="50" y1="270" x2="660" y2="270" stroke="#94a3b8" stroke-width="1"/>
    <text x="50" y="290" font-size="12" fill="#64748b" text-anchor="middle">00:00</text>
    <text x="202" y="290" font-size="12" fill="#64748b" text-anchor="middle">06:00</text>
    <text x="355" y="290" font-size="12" fill="#64748b" text-anchor="middle">12:00</text>
    <text x="508" y="290" font-size="12" fill="#64748b" text-anchor="middle">18:00</text>
    <text x="660" y="290" font-size="12" fill="#64748b" text-anchor="middle">24:00</text>
    <polyline points="228,232 355,238 508,226 558,200 609,120 660,80" fill="none" stroke="#6366f1" stroke-width="2.5"/>
    <polyline points="50,78 126,58 177,110 202,160 228,232" fill="none" stroke="#6366f1" stroke-width="2.5"/>
    <polyline points="228,170 305,130 381,100 483,80 558,110 635,140 660,150" fill="none" stroke="#ea580c" stroke-width="2.5"/>
    <polyline points="50,155 152,180 228,170" fill="none" stroke="#ea580c" stroke-width="2.5"/>
    <text x="128" y="74" font-size="12.5" fill="#6366f1">melatonin peaks → sleepy</text>
    <text x="470" y="70" font-size="12.5" fill="#ea580c">core body temperature peaks (~17:00)</text>
    <rect x="50" y="312" width="16" height="5" fill="#ea580c"/>
    <text x="72" y="321" font-size="12" fill="#475569">core body temperature</text>
    <rect x="250" y="312" width="16" height="5" fill="#6366f1"/>
    <text x="272" y="321" font-size="12" fill="#475569">melatonin</text>
  </svg>
  <div class="figure-caption">The 24-hour circadian cycle: core body temperature rises through the day and falls at night, while melatonin stays low in daylight and rises in darkness to bring on sleep.</div>
</div>
'''

SVG2 = '''<div class="figure">
  <svg viewBox="0 0 680 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="How light controls the sleep-wake cycle via the retina, SCN and pineal gland">
    <defs>
      <marker id="arr2" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">
        <path d="M0,0 L8,4.5 L0,9 z" fill="#64748b"/>
      </marker>
    </defs>
    <rect x="0" y="0" width="680" height="360" fill="#ffffff"/>
    <rect x="60" y="20" width="220" height="52" rx="9" fill="#fff7ed" stroke="#fb923c"/>
    <text x="170" y="51" font-size="14" fill="#c2410c" text-anchor="middle">☀️ Light (day)</text>
    <rect x="400" y="20" width="220" height="52" rx="9" fill="#eef2ff" stroke="#818cf8"/>
    <text x="510" y="51" font-size="14" fill="#3730a3" text-anchor="middle">🌙 Dark (night)</text>

    <rect x="240" y="104" width="200" height="46" rx="9" fill="#f8fafc" stroke="#94a3b8"/>
    <text x="340" y="132" font-size="13.5" fill="#334155" text-anchor="middle">Retina (eye) detects light</text>
    <rect x="240" y="180" width="200" height="46" rx="9" fill="#f8fafc" stroke="#94a3b8"/>
    <text x="340" y="208" font-size="13.5" fill="#334155" text-anchor="middle">SCN (body clock)</text>
    <rect x="240" y="256" width="200" height="46" rx="9" fill="#f8fafc" stroke="#94a3b8"/>
    <text x="340" y="284" font-size="13.5" fill="#334155" text-anchor="middle">Pineal gland</text>

    <rect x="60" y="322" width="220" height="40" rx="9" fill="#f0fdf4" stroke="#4ade80"/>
    <text x="170" y="347" font-size="13" fill="#166534" text-anchor="middle">melatonin ↓ → stay awake</text>
    <rect x="400" y="322" width="220" height="40" rx="9" fill="#eef2ff" stroke="#818cf8"/>
    <text x="510" y="347" font-size="13" fill="#3730a3" text-anchor="middle">melatonin ↑ → feel sleepy</text>

    <line x1="200" y1="72" x2="300" y2="104" stroke="#64748b" stroke-width="1.6" marker-end="url(#arr2)"/>
    <line x1="480" y1="72" x2="380" y2="104" stroke="#64748b" stroke-width="1.6" marker-end="url(#arr2)"/>
    <line x1="340" y1="150" x2="340" y2="180" stroke="#64748b" stroke-width="1.6" marker-end="url(#arr2)"/>
    <line x1="340" y1="226" x2="340" y2="256" stroke="#64748b" stroke-width="1.6" marker-end="url(#arr2)"/>
    <line x1="300" y1="302" x2="180" y2="322" stroke="#64748b" stroke-width="1.6" marker-end="url(#arr2)"/>
    <line x1="380" y1="302" x2="500" y2="322" stroke="#64748b" stroke-width="1.6" marker-end="url(#arr2)"/>
  </svg>
  <div class="figure-caption">The light → retina → SCN → pineal gland chain. Bright light suppresses melatonin (stay awake); darkness releases it (feel sleepy).</div>
</div>
'''

SVG3 = '''<div class="figure">
  <svg viewBox="0 0 680 320" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Hormone levels across the 28-day menstrual cycle">
    <rect x="0" y="0" width="680" height="320" fill="#ffffff"/>
    <rect x="60" y="20" width="83" height="250" fill="#fef2f2"/>
    <text x="101" y="40" font-size="11.5" fill="#b91c1c" text-anchor="middle">menstruation</text>
    <line x1="60" y1="270" x2="660" y2="270" stroke="#94a3b8" stroke-width="1"/>
    <text x="60" y="290" font-size="12" fill="#64748b" text-anchor="middle">day 1</text>
    <text x="330" y="290" font-size="12" fill="#64748b" text-anchor="middle">day 14 · ovulation</text>
    <text x="640" y="290" font-size="12" fill="#64748b" text-anchor="middle">day 28</text>
    <line x1="330" y1="20" x2="330" y2="270" stroke="#f59e0b" stroke-width="1" stroke-dasharray="4 3"/>
    <polyline points="60,230 143,215 226,190 288,150 309,140 350,190 392,210 475,195 537,210 640,230" fill="none" stroke="#dc2626" stroke-width="2.5"/>
    <polyline points="60,234 330,228 392,195 475,135 537,185 640,220" fill="none" stroke="#16a34a" stroke-width="2.5"/>
    <text x="200" y="120" font-size="12.5" fill="#dc2626">oestrogen (peaks before ovulation)</text>
    <text x="500" y="120" font-size="12.5" fill="#16a34a">progesterone (peaks after ovulation)</text>
    <rect x="50" y="306" width="16" height="5" fill="#dc2626"/>
    <text x="72" y="315" font-size="12" fill="#475569">oestrogen</text>
    <rect x="170" y="306" width="16" height="5" fill="#16a34a"/>
    <text x="192" y="315" font-size="12" fill="#475569">progesterone</text>
  </svg>
  <div class="figure-caption">Hormone levels across the menstrual cycle: oestrogen peaks before ovulation (day ~14), progesterone peaks after it, then both fall and menstruation begins again.</div>
</div>
'''

ASK_S5 = '''<div class="sh-ask" id="s5Ask">
  <p class="sh-ask-h">想一想再点开</p>
  <div class="sh-ask-step">
    <p class="sh-ask-q">DeCoursey 破坏的是花栗鼠的 SCN，Ralph 移植的是仓鼠的 SCN。为什么"用的是动物"这件事，本身就是一个必须写出来的弱点？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">因为你的结论要说的是"人类"的睡眠-觉醒周期。动物的脑和人的脑并不完全一样，花栗鼠被黄鼠狼吃掉这件事，也不能直接推出人损伤 SCN 就会出危险。这就是"可推广性（generalisability）有限"——动物研究最标准的一条 AO3。写出来，等于主动承认证据的边界，考官要的就是这种"有保留的结论"。</div>
  </div>
  <div class="sh-ask-step">
    <p class="sh-ask-q">如果不许用动物做实验，研究者还能怎么证明 SCN 是人类的"主钟"？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">可以用人做"自然实验"：像 Siffre 那样把人关进没有光的洞穴，看生物钟怎么走（第 6 节）。还可以看"自然损伤"——比如失明的人因为收不到光信号而节律紊乱（Skene &amp; Arendt, 2007）。这两条都不用伤害任何人，正好补上动物研究在伦理和可推广性上的缺口。</div>
  </div>
</div>
<div class="green-box">
  <p><strong>✅ Close the loop（收个尾）：</strong>So the SCN evidence is strong on <em>causation</em> — damage it and the rhythm breaks, transplant it and the rhythm follows. But it leans on animals, which is exactly the weakness you should name. Can you now write one sentence that gives the SCN credit <em>and</em> flags the animal-research limit in the same breath?</p>
</div>
'''

ASK_S6 = '''<div class="sh-ask" id="s6Ask">
  <p class="sh-ask-h">想一想再点开</p>
  <div class="sh-ask-step">
    <p class="sh-ask-q">Siffre 的洞穴研究和 Aschoff 的地堡研究，结论都指向同一个词——"自由运转"。这两个研究到底证明了光线的什么作用？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">它们证明的是：没有光，人的生物钟自己也能走，但会"走慢"，拖到 24.5 甚至 25 小时以上。换句话说，光线不是"发条"本身（生物钟自己能走），而是每天帮你"对表"的那只手。所以光线的作用是"校准（reset/synchronise）"，不是"驱动"。</div>
  </div>
  <div class="sh-ask-step">
    <p class="sh-ask-q">Folkard 把时钟偷偷调快，学生到了 22 小时一天就跟不上了。这个结果对"光线万能"的说法意味着什么？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">它说明内部生物钟不是橡皮泥，外部信号不能随意把它拉来拉去。外部的授时因子再强，也拗不过内部起搏器自己的节律（学生的周期稳在 25.48 小时）。所以完整结论是"内外共同作用"：外部能校准，但校不动太离谱的偏差。这句"两者共同作用（work together）"正是历年评分标准反复出现的采分句。</div>
  </div>
</div>
<div class="green-box">
  <p><strong>✅ Close the loop（收个尾）：</strong>Light is the main zeitgeber, but the internal clock fights back when pushed too far. Which single phrase from this section would you drop into a 12-mark essay to show the examiner you understand that balance?</p>
</div>
'''

DRAG2 = '''<div class="drag-quiz">
  <p class="dq-head">🖐️ Sort it — internal pacemaker or external zeitgeber?（内因还是外因？）</p>
  <p class="dq-sub">The menstrual cycle is shaped by both. Drag each piece of evidence to the side it supports — this is the exact structure of an evaluation paragraph.</p>
  <div class="dq-pool">
    <div class="dq-card" data-answer="internal" data-why="GnRH from the hypothalamus is part of the body's own HPG axis — an internal pacemaker.">The hypothalamus releases GnRH</div>
    <div class="dq-card" data-answer="internal" data-why="FSH and LH are released by the pituitary gland, another step inside the HPG axis.">The pituitary releases FSH and LH</div>
    <div class="dq-card" data-answer="internal" data-why="Oestrogen and progesterone are produced by the ovaries, completing the internal feedback loop.">The ovaries release oestrogen and progesterone</div>
    <div class="dq-card" data-answer="external" data-why="Lin et al. (1990) used bedside light and shortened long cycles — light is an outside cue.">Night-time light shortened 48-day cycles to 33 days</div>
    <div class="dq-card" data-answer="external" data-why="Labyak et al. (2010) linked shift work to menstrual changes — a work schedule is an external factor.">Shift-working nurses reported menstrual changes</div>
    <div class="dq-card" data-answer="external" data-why="Pheromones are chemical signals from other people's bodies — an external zeitgeber.">Pheromones aligned cycles (Stern &amp; McClintock 1998)</div>
  </div>
  <div class="dq-zones">
    <div class="dq-zone" data-accept="internal"><h5>Internal pacemaker 内部</h5><div class="dq-slot"></div></div>
    <div class="dq-zone" data-accept="external"><h5>External zeitgeber 外部</h5><div class="dq-slot"></div></div>
  </div>
  <p class="dq-status"></p>
  <button class="dq-reset" type="button">↺ Reset</button>
</div>
'''

ASK_S9 = '''<div class="sh-ask" id="s9Ask">
  <p class="sh-ask-h">想一想再点开</p>
  <div class="sh-ask-step">
    <p class="sh-ask-q">McClintock 两代研究都说"住在一起的女生月经会同步"，Ziomkiewicz 却复制不出来。学生最怕这种"证据打架"，可这恰恰是高分点——为什么？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">因为"评价"不是"站队"，而是"两边都摆出来"。你可以写：同步效应得到 McClintock (1971) 和 Stern &amp; McClintock (1998) 的支持（后者 68% 的参与者周期向供体靠拢），但 Ziomkiewicz (2006) 在克拉科夫宿舍的 18 对、21 组三人里没找到同步，还指出同步在进化上没有好处（只会加剧择偶竞争）。把冲突证据写出来，说明你真的在"评估"，而不是在背结论。</div>
  </div>
  <div class="sh-ask-step">
    <p class="sh-ask-q">用"信息素"解释月经同步，踩到了 nature–nurture 争论的哪一边？漏掉了什么？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">踩在"先天（nature）"一边——它假设周期是被身体自带的化学信号（信息素）决定的。它漏掉的是"后天（nurture）"：女生的低情绪也可能是社会环境造成的，比如性别不平等带来的压力。所以写结论时要说"生物因素重要，但不能单独解释，还要看社会因素"。</div>
  </div>
</div>
<div class="green-box">
  <p><strong>✅ Close the loop（收个尾）：</strong>The infradian rhythm has a solid internal story (the HPG axis) <em>and</em> an external one (light, shift work, pheromones) — with genuine conflicting evidence on synchrony. Which single study would you reach for to show the examiner you know the evidence is <em>not</em> one-sided?</p>
</div>
'''

ASK_S10 = '''<div class="sh-ask" id="s10Ask">
  <p class="sh-ask-h">想一想再点开</p>
  <div class="sh-ask-step">
    <p class="sh-ask-q">褪黑素和血清素都能解释 SAD，但两者的证据强度不一样。哪个更硬？证据是什么？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">血清素的证据更硬。褪黑素那条线：Danilenko et al. (1994) 支持（SAD 患者冬季白天褪黑素偏高），但其他研究复制不出差异——证据是"打架"的。血清素那条线：冬季血清素水平下降是明确的，而且 Levitan et al. (1998) 用血清素激动剂做双盲随机安慰剂对照，14 名 SAD 女患者的悲伤减轻了。能"给药→缓解"的机制，因果证据更强。</div>
  </div>
  <div class="sh-ask-step">
    <p class="sh-ask-q">Michalak &amp; Lam 的纬度相关（0.66）看起来很漂亮，为什么还要打个问号？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">因为这是相关，不是因果，而且有个混淆变量：对 SAD 敏感的人，长期更可能搬去南方，留在北方的人本来就"扛得住"。Magnusson &amp; Axelsson (1993) 发现南迁到加拿大的冰岛人 SAD 率更低，正好支持这一点。所以 0.66 的相关不能直接说"高纬度导致 SAD"。</div>
  </div>
</div>
<div class="green-box">
  <p><strong>✅ Close the loop（收个尾）：</strong>SAD is explained by light → melatonin / serotonin → mood. You now also know which of those two links has the stronger evidence. Which one would you put first in an answer, and why?</p>
</div>
'''

ASK_S11 = '''<div class="sh-ask" id="s11Ask">
  <p class="sh-ask-h">想一想再点开</p>
  <div class="sh-ask-step">
    <p class="sh-ask-q">Rosenthal 发现亮光有效、暗光无效，Eastman 又用"假负离子发生器"当安慰剂。这两个研究分别堵住了哪两个漏洞？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">Rosenthal (1984) 堵的是"到底是不是光在起效"的漏洞：亮光→抑郁评分降，暗光→评分升，说明效果取决于亮度（luminosity），而不是"被照顾了一下"的感觉。Eastman et al. (1998) 堵的是"安慰剂效应"的漏洞：用假负离子发生器当安慰剂，晨光亮光组仍优于安慰剂组，说明改善是真的、不全是心理预期。</div>
  </div>
  <div class="sh-ask-step">
    <p class="sh-ask-q">用安慰剂做对照很严谨，但为什么它本身会惹上伦理问题？</p>
    <button class="sh-ask-btn">看提示</button>
    <div class="sh-ask-a">因为要有一组患者被"扣下"真正有效的治疗。如果症状严重、而光疗已被证明有效，让这组人去用假设备、白白难受几个星期，在伦理上站不住。这正好是一条现成的 AO3："安慰剂对照提高内部效度，但带来伦理争议"——严谨与伦理的权衡，考官最爱看这种两面话。</div>
  </div>
</div>
<div class="green-box">
  <p><strong>✅ Close the loop（收个尾）：</strong>Light therapy has real evidence behind it (Rosenthal, Golden, Eastman), but its mechanism is still not fully understood. Which limitation from Section 11 do you think a critical examiner would most want you to mention?</p>
</div>
'''

DRAG3 = '''<div class="drag-quiz">
  <p class="dq-head">🖐️ Sort it — light therapy or antidepressants?（两种疗法怎么区分？）</p>
  <p class="dq-sub">Drag each feature to the therapy it describes. This comparison is a ready-made AO3 paragraph.</p>
  <div class="dq-pool">
    <div class="dq-card" data-answer="light" data-why="A ~10,000 lux light box used in the morning is the defining feature of light therapy.">~10,000 lux light box, morning</div>
    <div class="dq-card" data-answer="light" data-why="Lam et al. (2006) found light therapy took effect faster than fluoxetine.">Takes effect more quickly</div>
    <div class="dq-card" data-answer="light" data-why="Light therapy corrects the winter circadian phase delay (Lewy et al. 2007).">Corrects the winter phase delay</div>
    <div class="dq-card" data-answer="ssri" data-why="Blocking serotonin reuptake is exactly what an SSRI does.">Blocks the reuptake of serotonin</div>
    <div class="dq-card" data-answer="ssri" data-why="Headaches and nausea are the known side effects of SSRIs.">Side effects: headaches, nausea</div>
    <div class="dq-card" data-answer="ssri" data-why="SSRIs often need weeks to take effect.">Often takes weeks to work</div>
  </div>
  <div class="dq-zones">
    <div class="dq-zone" data-accept="light"><h5>☀️ Light therapy</h5><div class="dq-slot"></div></div>
    <div class="dq-zone" data-accept="ssri"><h5>💊 Antidepressants (SSRIs)</h5><div class="dq-slot"></div></div>
  </div>
  <p class="dq-status"></p>
  <button class="dq-reset" type="button">↺ Reset</button>
</div>
<div class="green-box">
  <p><strong>✅ Close the loop（收个尾）：</strong>Both therapies work about equally well (Lam et al. 2006), so the real question is trade-offs: speed vs side effects, a daily time commitment vs waiting weeks. If you had to recommend one for Maya, which would it be — and which one fact from this section backs you up?</p>
</div>
'''

SIDEBAR_S0 = '''<li class="sb-item"><a href="#s1" class="sb-active"><span class="sb-t">1. Learning Objectives</span></a></li>
        <li class="sb-item"><a href="#s0"><span class="sb-t">🔎 Start Here</span></a></li>'''

# =====================================================================
# 4) 执行插入（全部断言通过才写回）
# =====================================================================

# CSS
html = insert_before(html, "</style>", CSS)

# sidebar 加 Start Here
old_sb = '''<li class="sb-item"><a href="#s1" class="sb-active"><span class="sb-t">1. Learning Objectives</span></a></li>'''
html = insert_before(html, old_sb, SIDEBAR_S0.rstrip("\n"))

# s0 情景（在 SECTION 2 注释之前）
html = insert_before(html, "<!-- ============ SECTION 2: GETTING STARTED ============ -->", SCENARIO.rstrip("\n"))

# drag1（在 s2-reg h3 之前）
html = insert_before(html, '<h3 id="s2-reg">What regulates body rhythms?</h3>', DRAG1.rstrip("\n"))

# SVG1（在 s3-scn h3 之前）
html = insert_before(html, '<h3 id="s3-scn">The role of the SCN (suprachiasmatic nucleus)</h3>', SVG1.rstrip("\n"))

# SVG2（在 s3 的 keyterm-box 之前）
html = insert_before(html, '<div class="keyterm-box">\n    <strong>KEY TERMS — melatonin &amp; pineal gland</strong>', SVG2.rstrip("\n"))

# SVG3（在 s8-hpg h3 之前）
html = insert_before(html, '<h3 id="s8-hpg">The HPG axis — the internal pacemaker of the menstrual cycle</h3>', SVG3.rstrip("\n"))

# 追问+greenbox：s5 / s6 / s10 / s11（节末）
html = insert_at_section_end(html, "<!-- ============ SECTION 6: EVALUATION — EXOGENOUS ZEITGEBERS ============ -->", ASK_S5.rstrip("\n"))
html = insert_at_section_end(html, "<!-- ============ SECTION 7: REAL-LIFE APPLICATIONS ============ -->", ASK_S6.rstrip("\n"))
html = insert_at_section_end(html, "<!-- ============ SECTION 11: LIGHT THERAPY ============ -->", ASK_S10.rstrip("\n"))
html = insert_at_section_end(html, "<!-- ============ SECTION 12: ANTIDEPRESSANTS ============ -->", ASK_S11.rstrip("\n"))

# s9：drag2 + 追问 + greenbox（节末）
s9_content = DRAG2.rstrip("\n") + "\n" + ASK_S9.rstrip("\n")
html = insert_at_section_end(html, "<!-- ============ SECTION 10: SEASONAL AFFECTIVE DISORDER ============ -->", s9_content)

# s12：drag3 + greenbox（节末）
html = insert_at_section_end(html, "<!-- ============ SECTION 13: EXAM FOCUS ============ -->", DRAG3.rstrip("\n"))

# JS
html = insert_before(html, "</body>", JS.rstrip("\n"))

with io.open(PATH, "w", encoding="utf-8") as f:
    f.write(html)

print("OK: ch16 overhaul written.")
print("drag-quiz blocks:", html.count('class="drag-quiz"'))
print("sh-ask blocks:", html.count('class="sh-ask"'))
print("green-box close-loops:", html.count('class="green-box"'))
print("figure svg:", html.count('<svg'))
