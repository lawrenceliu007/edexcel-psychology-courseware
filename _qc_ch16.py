# -*- coding: utf-8 -*-
"""ch16 四柱整改 QC：pageerror / 拖拽 / 先猜 / 追问解锁 / 移动端溢出 / 截图。"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.abspath(__file__))
PAGE = "edexcel/3.1.4-3.1.6-body-rhythms/index.html"
SHOT = os.path.join(BASE, "_shots_ch16")
os.makedirs(SHOT, exist_ok=True)

# 起本地服务器
import http.server, threading, socketserver, functools
os.chdir(BASE)
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=BASE)
httpd = socketserver.TCPServer(("127.0.0.1", 0), Handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{port}/{PAGE}"

errors = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(url, wait_until="networkidle")

    # 1) 拖拽 quiz 数量
    dq = pg.locator(".drag-quiz").count()
    print("drag-quiz blocks:", dq)
    # 2) 先猜按钮
    opts = pg.locator("#shGuess .sh-opt").count()
    print("shGuess options:", opts)
    # 3) 追问块
    asks = pg.locator(".sh-ask").count()
    print("sh-ask blocks:", asks)
    # 4) SVG
    svgs = pg.locator(".figure svg").count()
    print("svg figures:", svgs)
    # 5) green-box
    gb = pg.locator(".green-box").count()
    print("green-box:", gb)

    # 6) 先猜交互：点第一个选项，应出现反馈
    pg.locator("#shGuess .sh-opt").first.click()
    fb_visible = pg.locator("#shFb").is_visible()
    print("shGuess feedback visible after click:", fb_visible)

    # 7) 追问解锁：第一个 sh-ask 的第二步按钮初始应为 disabled
    first_ask_btns = pg.locator(".sh-ask").first.locator(".sh-ask-btn")
    btn1_disabled = first_ask_btns.nth(0).is_disabled()
    btn2_disabled = first_ask_btns.nth(1).is_disabled()
    print("ask step1 disabled:", btn1_disabled, "| step2 disabled(initial):", btn2_disabled)
    first_ask_btns.nth(0).click()
    print("ask step2 disabled(after unlock step1):", first_ask_btns.nth(1).is_disabled())

    # 8) 拖拽：把一个卡片点选后放进正确的 zone
    dq0 = pg.locator(".drag-quiz").nth(0)
    card = dq0.locator(".dq-card").first  # "The sleep-wake cycle" -> circadian
    card.click()  # pick
    zone = dq0.locator('.dq-zone[data-accept="circadian"]')
    zone.click()  # place
    done = dq0.locator(".dq-card.dq-done").count()
    print("drag: cards placed in lane 1 =", done)

    # 9) 移动端横向溢出
    m = b.new_page(viewport={"width": 420, "height": 900})
    m.on("pageerror", lambda e: errors.append("mobile:" + str(e)))
    m.goto(url, wait_until="networkidle")
    sw = m.evaluate("document.documentElement.scrollWidth")
    cw = m.evaluate("document.documentElement.clientWidth")
    print("mobile scrollWidth:", sw, "clientWidth:", cw, "->", "OK" if sw <= cw + 1 else "OVERFLOW")

    # 10) 暗色模式切换 + 截图
    pg.locator("#darkBtn").click()
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(SHOT, "dark_top.png"), full_page=False)
    pg.locator("#darkBtn").click()
    pg.wait_for_timeout(200)
    pg.evaluate("window.scrollTo(0, 0)")
    pg.screenshot(path=os.path.join(SHOT, "top_scenario.png"), full_page=False)
    # 滚动到 SVG1（circadian curve）
    pg.locator(".figure svg").nth(0).scroll_into_view_if_needed()
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, "svg1_circadian.png"), full_page=False)
    pg.locator(".figure svg").nth(1).scroll_into_view_if_needed()
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, "svg2_pathway.png"), full_page=False)
    pg.locator(".figure svg").nth(2).scroll_into_view_if_needed()
    pg.wait_for_timeout(200)
    pg.screenshot(path=os.path.join(SHOT, "svg3_menstrual.png"), full_page=False)

    b.close()

print("PAGEERRORS:", errors if errors else "none")
httpd.shutdown()
