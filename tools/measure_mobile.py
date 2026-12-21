import threading, http.server, socketserver, os, json
from playwright.sync_api import sync_playwright
os.chdir('docs'); PORT=8767
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True); pg=ctx.new_page()
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
    info=pg.evaluate('''() => {
      const grid=document.querySelector('main .grid.cols-4');
      const cards=[...document.querySelectorAll('.member-card')].slice(0,4).map(c=>{const r=c.getBoundingClientRect();const cs=getComputedStyle(grid);return {x:Math.round(r.x),w:Math.round(r.width),r:Math.round(r.right),cols:cs.gridTemplateColumns,gap:cs.gap}});
      const nav=document.querySelector('.nav'); const nr=nav.getBoundingClientRect();
      const head=document.querySelector('.site-header').getBoundingClientRect();
      return {cards, nav:{x:Math.round(nr.x),w:Math.round(nr.width),sw:nav.scrollWidth}, headerH:Math.round(head.height)};
    }''')
    print(json.dumps(info,ensure_ascii=False))
    b.close()
srv.shutdown()
