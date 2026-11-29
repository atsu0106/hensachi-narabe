import re,json,sys
def load(p):
    t=open(p,encoding='utf-8').read()
    m=re.search(r'id="__NUXT_DATA__">(.*?)</script>',t,re.S)
    return json.loads(m.group(1))
d=load(sys.argv[1])
def R(i,depth=0):
    x=d[i]
    if isinstance(x,list):
        if len(x)==2 and x[0] in('Reactive','ShallowReactive','Ref','ShallowRef'): return R(x[1])
        return [R(j) for j in x]
    if isinstance(x,dict): return {k:R(v) for k,v in x.items()}
    return x
for i,x in enumerate(d):
    if isinstance(x,dict) and 'total' in x and 'result' in x:
        o=R(i); print('total',o['total'],'page',o['currentPage'],o['nextPage'])
        for u in o['result']:
            b=u['basic']; print(b['dcode'],b['name'],b['founderFlag'])
        break
