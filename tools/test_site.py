import threading, http.server, socketserver, os, json, time, sys
from playwright.sync_api import sync_playwright
os.chdir('docs')
PORT=8765
Handler=http.server.SimpleHTTPRequestHandler
class Q(Handler):
    def log_message(self,*a): pass
srv=socketserver.TCPServer(('127.0.0.1',PORT),Q)
threading.Thread(target=srv.serve_forever,daemon=True).start()
res={}
with sync_playwright() as p:
    browser=None
    for kw in [dict(),dict(channel='msedge'),dict(channel='chrome')]:
        try:
            browser=p.chromium.launch(**kw); print('launched',kw); break
        except Exception as e:
            print('launch fail',kw,str(e)[:100])
    if not browser:
        print('NO BROWSER'); sys.exit(1)
    pg=browser.new_page(viewport={'width':1280,'height':900})
    errs=[]
    pg.on('console', lambda m: errs.append(('console',m.type,m.text)) if m.type=='error' else None)
    pg.on('pageerror', lambda e: errs.append(('pageerror',str(e))))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html', wait_until='networkidle')
    print('title',pg.title())
    pg.fill('#hero-search-input','上海 安检'); pg.wait_for_timeout(800)
    print('search results count', pg.locator('#search-results a.sr-item').count())
    print('first result', pg.locator('#search-results a.sr-item').first.inner_text()[:120] if pg.locator('#search-results a.sr-item').count() else '')
    pg.screenshot(path='../_research/shot_index.png', full_page=True)
    pg.goto(f'http://127.0.0.1:{PORT}/members.html', wait_until='networkidle')
    pg.wait_for_selector('.member-card')
    print('member cards', pg.locator('.member-card').count())
    pg.locator('.member-card').first.click(); pg.wait_for_timeout(300)
    print('modal open', pg.locator('#member-modal.open').count(), pg.locator('#member-modal h3').inner_text())
    pg.screenshot(path='../_research/shot_members.png', full_page=False)
    pg.keyboard.press('Escape')
    pg.goto(f'http://127.0.0.1:{PORT}/timeline.html', wait_until='networkidle')
    pg.wait_for_selector('.tl-item')
    print('timeline items', pg.locator('.tl-item').count(), pg.locator('#timeline-count').inner_text())
    pg.click('#year-jump button[data-year="2026"]'); pg.wait_for_timeout(200)
    print('2026 items', pg.locator('.tl-item').count())
    pg.screenshot(path='../_research/shot_timeline.png', full_page=False)
    pg.goto(f'http://127.0.0.1:{PORT}/works.html', wait_until='networkidle')
    pg.wait_for_selector('#panel-albums table')
    print('albums rows', pg.locator('#panel-albums tbody tr').count())
    pg.click('.tab[data-tab="concerts"]'); pg.wait_for_timeout(200)
    print('concert rows', pg.locator('#panel-concerts tbody tr').count())
    pg.screenshot(path='../_research/shot_works.png', full_page=False)
    pg.goto(f'http://127.0.0.1:{PORT}/events.html', wait_until='networkidle')
    pg.wait_for_selector('.event-card')
    print('event cards', pg.locator('.event-card').count())
    pg.fill('#events-q','安检'); pg.wait_for_timeout(300); print('events filtered', pg.locator('.event-card').count())
    pg.goto(f'http://127.0.0.1:{PORT}/library.html', wait_until='networkidle')
    pg.wait_for_selector('.book')
    print('library books', pg.locator('.book').count())
    pg.goto(f'http://127.0.0.1:{PORT}/pages/doc-07.html', wait_until='networkidle')
    print('doc title', pg.locator('.doc-main h1').inner_text(), 'tables', pg.locator('.doc-main table').count())
    pg.screenshot(path='../_research/shot_doc.png', full_page=False)
    pg.goto(f'http://127.0.0.1:{PORT}/index.html?q=F1', wait_until='networkidle'); pg.wait_for_timeout(900)
    print('query results', pg.locator('#search-results a.sr-item').count())
    print('ERRORS', errs[:10])
    browser.close()
srv.shutdown()
