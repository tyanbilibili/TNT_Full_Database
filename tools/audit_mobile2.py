import threading, http.server, socketserver, os, json
from playwright.sync_api import sync_playwright
os.chdir('docs'); PORT=8768
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
pages=['index.html','members.html','timeline.html','works.html','events.html','library.html','pages/doc-07.html','pages/member-majiaqi.html','404.html']
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in [320,360,390,430,768]:
        ctx=b.new_context(viewport={'width':w,'height':800},device_scale_factor=2,is_mobile=(w<700),has_touch=(w<700)); pg=ctx.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        bad=[]
        for u in pages:
            pg.goto(f'http://127.0.0.1:{PORT}/{u}', wait_until='networkidle'); pg.wait_for_timeout(250)
            r=pg.evaluate('''() => ({sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, hh:Math.round(document.querySelector('.site-header').getBoundingClientRect().height), navActive:(()=>{const a=document.querySelector('.nav a.active'); if(!a) return null; const nr=document.querySelector('.nav').getBoundingClientRect(), ar=a.getBoundingClientRect(); return ar.left>=nr.left-1 && ar.right<=nr.right+1;})()})''')
            if r['sw']>r['cw']+1: bad.append((u,r['sw'],r['cw']))
            if u=='index.html': print(w,'index',r)
        print(w,'overflow pages:',bad,'errors:',errs[:3])
        if w in (360,390):
            pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle'); pg.wait_for_timeout(300)
            pg.screenshot(path=f'../_research/final_index_{w}.png', full_page=False)
            pg.goto(f'http://127.0.0.1:{PORT}/members.html', wait_until='networkidle'); pg.wait_for_timeout(300)
            pg.screenshot(path=f'../_research/final_members_{w}.png', full_page=False)
            pg.goto(f'http://127.0.0.1:{PORT}/library.html', wait_until='networkidle'); pg.wait_for_timeout(300)
            pg.screenshot(path=f'../_research/final_library_{w}.png', full_page=False)
            pg.goto(f'http://127.0.0.1:{PORT}/works.html', wait_until='networkidle'); pg.wait_for_timeout(300)
            pg.screenshot(path=f'../_research/final_works_{w}.png', full_page=False)
            pg.goto(f'http://127.0.0.1:{PORT}/pages/doc-07.html', wait_until='networkidle'); pg.wait_for_timeout(300)
            pg.screenshot(path=f'../_research/final_doc_{w}.png', full_page=False)
        ctx.close()
    b.close()
srv.shutdown()
