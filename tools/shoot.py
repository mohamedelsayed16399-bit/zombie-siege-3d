import sys, time, json
from playwright.sync_api import sync_playwright
# usage: shoot.py <url> <prefix> [mode]
url, prefix = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "game"
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome", args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg = b.new_page(viewport={"width":390,"height":844}, device_scale_factor=1, is_mobile=True, has_touch=True,
                    user_agent="Mozilla/5.0 (Linux; Android 14; SM-A165F) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36")
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type in ("error","warning") else None)
    pg.on("response", lambda r: errs.append(f"http{r.status}: {r.url}") if r.status>=400 else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.goto(url, wait_until="load", timeout=60000)
    pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{prefix}-menu.png",timeout=90000)
    # wait for start button enabled
    try:
        pg.wait_for_function("document.getElementById('go') && !document.getElementById('go').disabled", timeout=30000)
    except Exception as e:
        errs.append(f"go never enabled: {e}")
    pg.evaluate("window.__noAdapt=true;G.q(1)")
    pg.evaluate("G.start()")
    pg.wait_for_timeout(800)
    pg.evaluate("""() => { G.P.hp=G.P.max=9999; G.stand(0,4);
      ['basic','chubby','ribcage','spitter','bomber','brute','screamer'].forEach(t=>G.spawn(t));
      G.step(80,.05); G.joy(0,-0.55); G.step(8,.05); }""")
    pg.wait_for_timeout(2500)
    pg.screenshot(path=f"{prefix}-game.png",timeout=90000)
    state = pg.evaluate("() => ({s:G.s, d:G.d, zi:G.zi()})")
    print(json.dumps(state, ensure_ascii=False))
    b.close()
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
