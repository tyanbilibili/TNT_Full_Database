import requests, re, sys, os, json, time
from lxml import html as LH
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}
ids={'group':'v183867278','majiaqi':'v148665245','dingchengxin':'v154491451','songyaxuan':'v157400044','liuyaowen':'v166665819','zhangzhenyuan':'v174462503'}
for name,vid in ids.items():
    url=f'https://baike.weixin.qq.com/{vid}.htm'
    r=requests.get(url,headers=H,timeout=30); r.encoding='utf-8'
    open(f'_research/raw/{name}.html','w',encoding='utf-8').write(r.text)
    doc=LH.fromstring(r.text)
    # strip scripts/styles
    for bad in doc.xpath('//script|//style|//noscript'):
        bad.getparent().remove(bad)
    text=doc.text_content()
    text=re.sub(r'[ \t\r\f\v]+',' ',text)
    text=re.sub(r'\n\s*\n+','\n',text)
    open(f'_research/raw/{name}.txt','w',encoding='utf-8').write(text)
    print(name, r.status_code, len(r.text), 'text', len(text))
# find links for yan/haoxiang and hejunlin in group page
g=open('_research/raw/group.html',encoding='utf-8').read()
links=set(re.findall(r'baike\.weixin\.qq\.com/(v\d+)\.htm',g))
print('links',sorted(links)[:50])
for kw in ['严浩翔','贺峻霖']:
    for m in re.finditer(kw,g):
        s=g[max(0,m.start()-300):m.start()+300]
        mm=re.findall(r'v\d+',s)
        if mm:
            print(kw, set(mm)); break
