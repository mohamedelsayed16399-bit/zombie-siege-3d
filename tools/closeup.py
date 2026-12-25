import sys, json
from playwright.sync_api import sync_playwright
url, out = sys.argv[1], sys.argv[2]
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    pg.on("console",lambda m:errs.append(f"{m.type}: {m.text}") if m.type=="error" else None)
    pg.on("pageerror",lambda e:errs.append(f"pageerror: {e}"))
    pg.on("response",lambda r:errs.append(f"http{r.status}: {r.url}") if r.status>=400 else None)
    pg.goto(url,wait_until="load",timeout=60000)
    pg.wait_for_function("!document.getElementById('go').disabled",timeout=60000)
    pg.evaluate("window.__noAdapt=true;G.q(1);G.start()")
    pg.wait_for_timeout(600)
    pg.evaluate("""() => { G.P.hp=G.P.max=99999; G.P.dmg=0; G.stand(0,2);
      ['basic','chubby','ribcage','brute','screamer','spitter','basic'].forEach(t=>G.spawn(t));
      G.step(125,.05); }""")
    pg.wait_for_timeout(2200)
    pg.screenshot(path=out,timeout=90000)
    print(json.dumps(pg.evaluate("()=>({s:G.s,zi:G.zi()})"),ensure_ascii=False))
    b.close()
print("ERRORS:",json.dumps(errs,ensure_ascii=False))
