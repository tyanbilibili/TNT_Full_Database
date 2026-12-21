import re, os, glob
os.makedirs('_research/clean',exist_ok=True)
heads=['早年经历','演艺经历','练习生时期','易安音乐社时期','时代少年团时期','TF家族练习生时期','台风少年团时期','个人生活','主要作品','参演电视剧','参演电影','参演电影作品','电视剧作品','电影作品','音乐专辑','综艺节目','演唱会记录','广告代言','杂志写真','社会活动','公益活动','荣誉记录','获奖记录','人物评价','人物争议','争议事件','人物事件','家庭','学业','参考资料','词条图册','音乐单曲','热门单曲','配音作品','固定综艺','嘉宾出演','网络剧','参演MV','出版图书']
def clean(name):
    t=open(f'_research/raw/{name}.txt',encoding='utf-8').read()
    t=re.sub(r'讨论','',t)
    t=re.sub(r'(?<=[\u4e00-\u9fff])\s*(?=[\u4e00-\u9fff])','',t)  # remove spaces between chinese chars (none usually)
    for h in sorted(heads,key=len,reverse=True):
        t=t.replace(h,'\n\n## '+h+'\n')
    t=re.sub(r'\n{3,}','\n\n',t)
    open(f'_research/clean/{name}.txt','w',encoding='utf-8').write(t)
    return t
for f in glob.glob('_research/raw/*_wap.txt'):
    n=os.path.basename(f)[:-4]
    t=clean(n)
    print(n, len(t))
