import threading, http.server, socketserver, os, json, sys
from playwright.sync_api import sync_playwright
os.chdir('docs')
PORT=8766
Handler=http.server.SimpleHTTPRequestHandler
class Q(Handler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q)
threading.Thread(target=srv.serve_forever,daemon=True).start()
pages=['index.html','members.html','timeline.html','works.html','events.html','library.html','pages/doc-07.html','pages/member-majiaqi.html']
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=ctx.new_page()
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    for u in pages:
        pg.goto(f'http://127.0.0.1:{PORT}/{u}', wait_until='networkidle')
        pg.wait_for_timeout(700)
        info=pg.evaluate('''() => {
          const de=document.documentElement;
          const over=[...document.querySelectorAll('body *')].filter(el=>{
            const r=el.getBoundingClientRect();
            if(r.width===0||r.height===0) return false;
            if(el.closest('.table-wrap')||el.closest('table')||el.closest('pre')) return false;
            return r.right > de.clientWidth + 2 || r.left < -2;
          }).slice(0,10).map(el=>({tag:el.tagName,cls:el.className&&String(el.className).slice(0,40),w:Math.round(el.getBoundingClientRect().width),l:Math.round(el.getBoundingClientRect().left),r:Math.round(el.getBoundingClientRect().right)}));
          return {sw:de.scrollWidth, cw:de.clientWidth, bodySw:document.body.scrollWidth, over};
        }''')
        print(u, json.dumps(info, ensure_ascii=False)[:700])
        name=u.replace('/','_').replace('.html','')
        pg.screenshot(path=f'../_research/m_{name}.png', full_page=False)
    # modal mobile
    pg.goto(f'http://127.0.0.1:{PORT}/members.html', wait_until='networkidle'); pg.wait_for_selector('.member-card')
    pg.locator('.member-card').first.click(); pg.wait_for_timeout(300)
    print('modal box', pg.locator('#member-modal .modal').bounding_box())
    pg.screenshot(path='../_research/m_members_modal.png', full_page=False)
    # index search focus
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
    pg.fill('#hero-search-input','演唱会'); pg.wait_for_timeout(700)
    pg.screenshot(path='../_research/m_index_search.png', full_page=False)
    print('errs',errs)
    b.close()
srv.shutdown()
