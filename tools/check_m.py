import threading, http.server, socketserver, os, json
from playwright.sync_api import sync_playwright
os.chdir('docs'); PORT=8769
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':360,'height':800},device_scale_factor=2,is_mobile=True,has_touch=True); pg=ctx.new_page()
    pg.goto(f'http://127.0.0.1:{PORT}/members.html', wait_until='networkidle'); pg.wait_for_selector('.member-card')
    r=pg.evaluate('''() => { const m=document.querySelector('.member-card'); const en=m.querySelector('.en'); return {html:en.outerHTML, disp:getComputedStyle(en).display, sep:getComputedStyle(en.querySelector('.sep')).display, birth:getComputedStyle(en.querySelector('.birth')).display, inner:innerWidth, mq:matchMedia('(max-width:760px)').matches}; }''')
    print(json.dumps(r,ensure_ascii=False))
    pg.screenshot(path='../_research/check_members_360.png', full_page=False)
    b.close()
srv.shutdown()
