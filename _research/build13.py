import os, re
base='_research/clean'
files=[
 ('一、时代少年团（百度百科移动版整理，2026-12）','group_wap','https://wapbaike.baidu.com/item/%E6%97%B6%E4%BB%A3%E5%B0%91%E5%B9%B4%E5%9B%A2/23799998'),
 ('二、马嘉祺（百度百科移动版整理）','majiaqi_wap','https://baike.baidu.com/item/%E9%A9%AC%E5%98%89%E7%A5%BA/17979493'),
 ('三、丁程鑫（百度百科移动版整理）','dingchengxin_wap','https://baike.baidu.com/item/%E4%B8%81%E7%A8%8B%E9%91%AB/19867860'),
 ('四、宋亚轩（百度百科移动版整理）','songyaxuan_wap','https://baike.baidu.com/item/%E5%AE%8B%E4%BA%9A%E8%BD%A9/9353842'),
 ('五、刘耀文（百度百科移动版整理）','liuyaowen_wap','https://baike.baidu.com/item/%E5%88%98%E8%80%80%E6%96%87/22107590'),
 ('六、张真源（百度百科移动版整理）','zhangzhenyuan_wap','https://baike.baidu.com/item/%E5%BC%A0%E7%9C%9F%E6%BA%90/5579766'),
 ('七、严浩翔（百度百科移动版整理）','yanhaoxiang_wap','https://baike.baidu.com/item/%E4%B8%A5%E6%B5%A9%E7%BF%94/19889467'),
 ('八、贺峻霖（百度百科移动版整理）','hejunlin_wap','https://baike.baidu.com/item/%E8%B4%BA%E5%B3%BB%E9%9C%96/19877689'),
 ('九、台风少年团（前身团体，百度百科移动版整理）','tyt_wap','https://wapbaike.baidu.com/item/%E5%8F%B0%E9%A3%8E%E5%B0%91%E5%B9%B4%E5%9B%A2'),
 ('十、台风少年蜕变之战（成团综艺，百度百科移动版整理）','taifengbiange_wap','https://wapbaike.baidu.com/item/%E5%8F%B0%E9%A3%8E%E5%B0%91%E5%B9%B4%E8%9C%95%E5%8F%98%E4%B9%8B%E6%88%98'),
 ('十一、舞象之年（百度百科移动版整理）','wuxiang_wap','https://baike.baidu.com/item/%E8%88%9E%E8%B1%A1%E4%B9%8B%E5%B9%B4/58048724'),
 ('十二、乌托邦少年（百度百科移动版整理）','wutuobang_wap','https://baike.baidu.com/item/%E4%B9%8C%E6%89%98%E9%82%A6%E5%B0%91%E5%B9%B4/62536282'),
]
out=[]
out.append('# 时代少年团 · 原始文献汇编（核对用）\n')
out.append('> 本文件为编写《时代少年团全球资料库》时抓取/整理的公开百科原文，用于核对事实与时间线，**不是本资料库的原创结论**。\n> 来源：百度百科移动版/微信百科等公开词条（2026年12月访问）；已做基础清理（去掉网页导航、图片链接与大部分引用编号），仍保留原文表述、语病与“讨论”“来源”等痕迹。\n> 百科内容由网友编辑，可能存在错误、过时或倾向性；一切以官方公告、原始报道、平台目录为准。\n')
for title,name,url in files:
    p=os.path.join(base,name+'.txt')
    if not os.path.exists(p):
        out.append(f'\n---\n\n## {title}\n\n（缺失：{name}）\n'); continue
    t=open(p,encoding='utf-8').read().strip()
    out.append(f'\n---\n\n## {title}\n\n来源：{url}\n\n{t}\n')
txt=''.join(out)
open('时代少年团全球资料库/13_原始文献汇编.md','w',encoding='utf-8').write(txt)
print('written',len(txt),'chars')
