import requests, re, os, sys, json, time
from lxml import html as LH
H={'User-Agent':'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36'}
os.makedirs('_research/raw',exist_ok=True)
def wap_text(h):
    doc=LH.fromstring(h)
    for bad in doc.xpath('//script|//style|//noscript'):
        bad.getparent().remove(bad)
    text=doc.text_content()
    text=re.sub(r'[ \t\r\f\v]+',' ',text)
    text=re.sub(r'\n\s*\n+','\n',text)
    return text
items={
 'majiaqi_wap':'https://wapbaike.baidu.com/item/%E9%A9%AC%E5%98%89%E7%A5%BA/17979493',
 'dingchengxin_wap':'https://wapbaike.baidu.com/item/%E4%B8%81%E7%A8%8B%E9%91%AB/19867860',
 'songyaxuan_wap':'https://wapbaike.baidu.com/item/%E5%AE%8B%E4%BA%9A%E8%BD%A9/9353842',
 'liuyaowen_wap':'https://wapbaike.baidu.com/item/%E5%88%98%E8%80%80%E6%96%87/22107590',
 'zhangzhenyuan_wap':'https://wapbaike.baidu.com/item/%E5%BC%A0%E7%9C%9F%E6%BA%90/5579766',
 'hejunlin_wap':'https://wapbaike.baidu.com/item/%E8%B4%BA%E5%B3%BB%E9%9C%96/19877689',
 'group_wap':'https://wapbaike.baidu.com/item/%E6%97%B6%E4%BB%A3%E5%B0%91%E5%B9%B4%E5%9B%A2/23799998',
 'tyt_wap':'https://wapbaike.baidu.com/item/%E5%8F%B0%E9%A3%8E%E5%B0%91%E5%B9%B4%E5%9B%A2',
 'taifengbiange_wap':'https://wapbaike.baidu.com/item/%E5%8F%B0%E9%A3%8E%E5%B0%91%E5%B9%B4%E8%9C%95%E5%8F%98%E4%B9%8B%E6%88%98',
 'wuxiang_wap':'https://wapbaike.baidu.com/item/%E8%88%9E%E8%B1%A1%E4%B9%8B%E5%B9%B4/58048724',
 'wutuobang_wap':'https://wapbaike.baidu.com/item/%E4%B9%8C%E6%89%98%E9%82%A6%E5%B0%91%E5%B9%B4/62536282',
 'sanchonglou_wap':'https://wapbaike.baidu.com/item/%E5%8F%81%E9%87%8D%E6%A5%BC/63168883',
 'jiaguan_wap':'https://wapbaike.baidu.com/item/%E5%8A%A0%E5%86%A0/65580165',
}
for name,url in items.items():
    try:
        r=requests.get(url,headers=H,timeout=30); r.encoding='utf-8'
        h=r.text
        open(f'_research/raw/{name}.html','w',encoding='utf-8').write(h)
        t=wap_text(h)
        open(f'_research/raw/{name}.txt','w',encoding='utf-8').write(t)
        m=re.search(r'<title>(.*?)</title>',h)
        print(name, r.status_code, len(h), len(t), (m.group(1) if m else '')[:40], r.url[:100])
    except Exception as e:
        print(name,'ERR',type(e).__name__,str(e)[:80])
    time.sleep(0.5)
