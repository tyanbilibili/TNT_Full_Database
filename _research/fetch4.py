import requests, re, os, sys, time
from lxml import html as LH
H={'User-Agent':'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'}
def wap_text(h):
    doc=LH.fromstring(h)
    for bad in doc.xpath('//script|//style|//noscript'):
        bad.getparent().remove(bad)
    t=doc.text_content(); t=re.sub(r'[ \t\r\f\v]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t); return t
items={
 'group_wap':'https://wapbaike.baidu.com/item/%E6%97%B6%E4%BB%A3%E5%B0%91%E5%B9%B4%E5%9B%A2/23799998',
 'tyt_wap':'https://wapbaike.baidu.com/item/%E5%8F%B0%E9%A3%8E%E5%B0%91%E5%B9%B4%E5%9B%A2',
 'taifengbiange_wap':'https://wapbaike.baidu.com/item/%E5%8F%B0%E9%A3%8E%E5%B0%91%E5%B9%B4%E8%9C%95%E5%8F%98%E4%B9%8B%E6%88%98',
 'wuxiang_wap':'https://wapbaike.baidu.com/item/%E8%88%9E%E8%B1%A1%E4%B9%8B%E5%B9%B4/58048724',
 'wutuobang_wap':'https://wapbaike.baidu.com/item/%E4%B9%8C%E6%89%98%E9%82%A6%E5%B0%91%E5%B9%B4/62536282',
}
for name,url in items.items():
    t0=time.time()
    try:
        r=requests.get(url,headers=H,timeout=25); r.encoding='utf-8'
        open(f'_research/raw/{name}.html','w',encoding='utf-8').write(r.text)
        t=wap_text(r.text)
        open(f'_research/raw/{name}.txt','w',encoding='utf-8').write(t)
        m=re.search(r'<title>(.*?)</title>',r.text)
        print(name, r.status_code, len(t), (m.group(1) if m else '')[:50], r.url[:90], round(time.time()-t0,1), flush=True)
    except Exception as e:
        print(name,'ERR',type(e).__name__,str(e)[:100], flush=True)
