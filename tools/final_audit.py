import threading, http.server, socketserver, os, json
from playwright.sync_api import sync_playwright
os.chdir('docs'); PORT=8770
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
pages=['index.html','members.html','timeline.html','works.html','events.html','library.html','pages/doc-07.html','pages/member-majiaqi.html','404.html']
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in [320,360,390,430,768,1280]:
        ctx=b.new_context(viewport={'width':w,'height':820},device_scale_factor=2,is_mobile=(w<700),has_touch=(w<700)); pg=ctx.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        bad=[]
        for u in pages:
            pg.goto(f'http://127.0.0.1:{PORT}/{u}', wait_until='networkidle'); pg.wait_for_timeout(200)
            r=pg.evaluate('''() => ({sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, hh:Math.round(document.querySelector('.site-header').getBoundingClientRect().height), navOk:(()=>{const a=document.querySelector('.nav a.active'); if(!a) return null; const nr=document.querySelector('.nav').getBoundingClientRect(), ar=a.getBoundingClientRect(); return ar.left>=nr.left-1 && ar.right<=nr.right+1;})()})''')
            if r['sw']>r['cw']+1: bad.append((u,r['sw'],r['cw']))
            if u=='index.html': print(w,'index',r)
        print(w,'overflow:',bad,'errors:',errs[:2]); ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True); pg=ctx.new_page()
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle'); pg.wait_for_timeout(300)
    pg.screenshot(path='../_research/final2_index_390.png', full_page=False)
    pg.fill('#hero-search-input','上海 安检'); pg.wait_for_timeout(700); pg.screenshot(path='../_research/final2_index_search_390.png', full_page=False)
    pg.goto(f'http://127.0.0.1:{PORT}/members.html', wait_until='networkidle'); pg.wait_for_selector('.member-card'); pg.wait_for_timeout(300)
    pg.screenshot(path='../_research/final2_members_390.png', full_page=False)
    pg.locator('.member-card').nth(5).click(); pg.wait_for_timeout(300)
    print('modal bbox', pg.locator('#member-modal .modal').bounding_box(), 'scrollable', pg.evaluate("(()=>{const m=document.querySelector('#member-modal .modal'); return m.scrollHeight>m.clientHeight})()"))
    pg.screenshot(path='../_research/final2_modal_390.png', full_page=False)
    pg.keyboard.press('Escape')
    pg.goto(f'http://127.0.0.1:{PORT}/works.html', wait_until='networkidle'); pg.wait_for_selector('#panel-albums table')
    pg.click('.tab[data-tab="concerts"]'); pg.wait_for_timeout(300); pg.screenshot(path='../_research/final2_works_390.png', full_page=False)
    pg.goto(f'http://127.0.0.1:{PORT}/pages/doc-07.html', wait_until='networkidle'); pg.wait_for_timeout(300)
    pg.click('.toc-mobile summary'); pg.wait_for_timeout(200); pg.screenshot(path='../_research/final2_doc_390.png', full_page=False)
    pg.goto(f'http://127.0.0.1:{PORT}/timeline.html', wait_until='networkidle'); pg.wait_for_selector('.tl-item'); pg.screenshot(path='../_research/final2_timeline_390.png', full_page=False)
    b.close()
srv.shutdown()
