import sys, json
from playwright.sync_api import sync_playwright
url=sys.argv[1]
errs=[];out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome",
        args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"])
    pg=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    pg.on("console",lambda m:errs.append(f"{m.type}: {m.text}") if m.type=="error" else None)
    pg.on("pageerror",lambda e:errs.append(f"pageerror: {e}"))
    pg.on("response",lambda r:errs.append(f"http{r.status}: {r.url}") if r.status>=400 else None)
    pg.on("requestfailed",lambda r:errs.append(f"reqfail: {r.url}"))
    pg.goto(url,wait_until="load",timeout=60000)
    pg.wait_for_function("!document.getElementById('go').disabled",timeout=60000)
    out['boot']=pg.evaluate("()=>({go:document.getElementById('go').textContent,barrels:G.barrels})")
    pg.evaluate("window.__noAdapt=true;G.q(1);requestAnimationFrame=()=>0;G.start()")
    out['wave1']=pg.evaluate("()=>{G.P.hp=G.P.max=99999;G.step(200,.05);return G.s}")
    out['types']=pg.evaluate("""()=>{['basic','chubby','ribcage','spitter','bomber','brute','screamer','boss'].forEach(t=>G.spawn(t));
      const h=G.zi().map(z=>[z[0],z[3]]);G.step(60,.05);return {h,s:G.s}}""")
    out['systems']=pg.evaluate("""()=>{G.setCoins(500);G.turret();G.fullRage();G.rageNow();G.w('shot');G.step(40,.05);
      G.w('rocket');G.step(40,.05);G.w('laser');G.step(40,.05);return {s:G.s,d:G.d}}""")
    out['bossWave']=pg.evaluate("()=>{G.jump(5);G.step(300,.05);return G.s}")
    pg.evaluate("()=>{G.jump(2);G.P.dmg=9999;let guard=0;while(G.s.z+G.s.q>0&&guard++<60)G.step(100,.05);G.step(5,.05)}")
    pg.wait_for_timeout(1600)
    out['upgrade']=pg.evaluate("()=>{const st=G.s.state;if(st==='up')G.pick();G.step(20,.05);return {st,after:G.s}}")
    pg.evaluate("()=>{G.P.dmg=0;G.P.hp=1;G.P.inv=0;G.spawn('brute')}")
    out['death']=pg.evaluate("()=>{let guard=0;while(G.s.state==='play'&&guard++<80)G.step(50,.05);return G.s}")
    out['saves']=pg.evaluate("()=>Object.keys(localStorage)")
    out['info']=pg.evaluate("()=>G.info()")
    b.close()
print(json.dumps(out,ensure_ascii=False,indent=1))
print("ERRORS:",json.dumps(errs,ensure_ascii=False))
assert not errs, errs
print("TEST PASS")
