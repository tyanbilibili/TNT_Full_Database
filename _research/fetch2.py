import requests, re, os, sys, json, time
from lxml import html as LH
H={'User-Agent':'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'}
os.makedirs('_research/raw',exist_ok=True)
def get(url,name):
    r=requests.get(url,headers=H,timeout=30); r.encoding='utf-8'
    open(f'_research/raw/{name}.html','w',encoding='utf-8').write(r.text)
    return r.text
def wap_text(h):
    doc=LH.fromstring(h)
    for bad in doc.xpath('//script|//style|//noscript'):
        bad.getparent().remove(bad)
    text=doc.text_content()
    text=re.sub(r'[ \t\r\f\v]+',' ',text)
    text=re.sub(r'\n\s*\n+','\n',text)
    return text
h=get('https://wapbaike.baidu.com/item/%E4%B8%A5%E6%B5%A9%E7%BF%94/19889467','yanhaoxiang_wap')
t=wap_text(h)
print(len(h), len(t)); open('_research/raw/yanhaoxiang_wap.txt','w',encoding='utf-8').write(t)
print(t[:1200])
