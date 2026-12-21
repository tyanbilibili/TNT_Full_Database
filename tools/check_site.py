import json,re,os,glob
base='docs'
idx=json.load(open(base+'/data/search-index.json',encoding='utf-8'))
miss=0
pages={}
for r in idx:
    p=f"{base}/pages/{r['d']}.html"
    if not os.path.exists(p): print('missing page',p); miss+=1; continue
    if r['i']!='top':
        if p not in pages: pages[p]=open(p,encoding='utf-8').read()
        if ('id="'+r['i']+'"') not in pages[p]: print('missing anchor',p,r['i']); miss+=1
print('search records',len(idx),'missing',miss)
for f in glob.glob(base+'/data/*.json'):
    d=json.load(open(f,encoding='utf-8')); print(os.path.basename(f), type(d).__name__, len(d))
print('docs', len(json.load(open(base+'/data/docs.json',encoding='utf-8'))))
print('pages', len(glob.glob(base+'/pages/*.html')))
print('html files', len(glob.glob(base+'/*.html')))
