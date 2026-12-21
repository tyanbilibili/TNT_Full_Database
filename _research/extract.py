import re, json, sys
def extract_texts(path):
    h=open(path,encoding='utf-8').read()
    out=[]
    pat=re.compile(r'\\"text\\":\\"((?:[^"\\]|\\.)*?)\\"')
    for m in pat.finditer(h):
        s=m.group(1)
        s=s.replace('\\\\','\\').replace('\\"','"').replace('\\n','\n')
        out.append(s)
    return out
for name in ['majiaqi','group','dingchengxin','songyaxuan','liuyaowen','zhangzhenyuan']:
    t=extract_texts(f'_research/raw/{name}.html')
    joined='\n'.join(t)
    print(name, len(t), 'chars', len(joined), '| sample:', t[:3])
    open(f'_research/raw/{name}_texts.txt','w',encoding='utf-8').write(joined)
