import re,json,sys
def load(p):
    t=open(p,encoding='utf-8').read()
    m=re.search(r'id="__NUXT_DATA__">(.*?)</script>',t,re.S)
    return json.loads(m.group(1))
def parse(p):
    d=load(p)
    def R(i):
        x=d[i]
        if isinstance(x,list):
            if len(x)==2 and x[0] in('Reactive','ShallowReactive','Ref','ShallowRef'): return R(x[1])
            return [R(j) for j in x]
        if isinstance(x,dict): return {k:R(v) for k,v in x.items()}
        return x
    out=[]
    for i,x in enumerate(d):
        if isinstance(x,dict) and set(x)>={'basic','deviation','subjects'}:
            o=R(i); out.append(o)
    return out
if __name__=='__main__':
    for o in parse(sys.argv[1]):
        print(o['basic']['name'],o['deviation'])
        for s in o['subjects']: print('   ',s)
