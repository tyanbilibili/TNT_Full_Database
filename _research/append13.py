import re
def fmt(name,title):
    t=open(f'_research/raw/{name}_texts.txt',encoding='utf-8').read()
    t=re.sub(r'\n(?=[，。；、！？：》”’])','',t)
    t=re.sub(r'\n+','\n',t)
    for h in ['组合经历','主要作品','音乐专辑','热门单曲','综艺节目','演唱会记录','广告代言','杂志写真','荣誉记录','社会活动','组合评价','组合争议','人物经历','早年经历','演艺经历','主要作品','人物关系','人物评价','人物争议','人物事件','获奖记录','音乐单曲','参演电视剧','参演电影','音乐专辑','社会活动','公益活动','早年经历','个人生活','参考资料','基本信息','目录']:
        t=t.replace('\n'+h+'\n','\n\n### '+h+'\n')
    return t
parts=[]
pairs=[('group','时代少年团（微信百科镜像，含2026-12更新）'),('majiaqi','马嘉祺（微信百科镜像）'),('dingchengxin','丁程鑫（微信百科镜像）'),('songyaxuan','宋亚轩（微信百科镜像）'),('liuyaowen','刘耀文（微信百科镜像）'),('zhangzhenyuan','张真源（微信百科镜像）')]
for n,title in pairs:
    t=fmt(n,title)
    parts.append(f'\n---\n\n## 附：{title}\n\n来源：https://baike.weixin.qq.com/ （微信百科/搜狗百科镜像，2026-12访问）\n\n{t}\n')
add=''.join(parts)
p='时代少年团全球资料库/13_原始文献汇编.md'
old=open(p,encoding='utf-8').read()
open(p,'w',encoding='utf-8').write(old+add)
print('appended',len(add),'chars; total',len(old)+len(add))
