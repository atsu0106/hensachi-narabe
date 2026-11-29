import sys,json,re
sys.path.insert(0,'.')
from diff import parse
U={}
for l in open('dl/univs.txt'):
    c,n,f=l.split(); U[n]=(c[1:],int(f))
fam=set(open('famous.txt').read().split())
sel=[l.split()[1] for l in open('dl/univs.txt') if l.strip()]
def cat(fac,sub):
    s=fac+' '+sub
    if re.match(r'[文理]科[一二三]類',sub):
        return {'文科一類':'法・政治','文科二類':'経済・経営・商','文科三類':'文・人文','理科一類':'理工・情報','理科二類':'理工・情報','理科三類':'医学科'}[sub[:4]]
    if '医学部' in fac and '獣医' not in fac and sub in('','医','医学'): return '医学科'
    if re.search('心理|コミュニケーション',fac): return '文・人文' if '心理' in fac else '社会・政策'
    rules=[('医','看護・医療'),('歯','歯学'),('薬','薬学'),('看護|保健|医療|リハビリ|栄養','看護・医療'),('獣医|農|生物資源|畜産|水産|生命環境','農・獣医'),
      ('法学|^法|政治','法・政治'),('経済|経営|商学|^商|ビジネス|会計','経済・経営・商'),('教育|教員|発達','教育'),
      ('理工|工学|^工|情報|理学|^理|数理|科学|システム|デザイン工|建築','理工・情報'),
      ('外国語|国際|グローバル|英語','国際・外国語'),('文学|^文|人文|文化|心理|哲学|史学','文・人文'),('社会|総合政策|政策|コミュニティ|観光','社会・政策'),
      ('スポーツ|体育|健康','スポーツ・健康'),('芸術|美術|音楽|メディア','芸術・メディア')]
    for pat,name in rules:
        if re.search(pat,fac): return name
    return 'その他'
out=[]
for n in sel:
    c,f=U[n]
    import os
    if not os.path.exists(f'pages/{c}.html'): continue
    try: fl=parse(f'pages/{c}.html')
    except Exception as e: print('ERR',n,e,file=sys.stderr); continue
    for o in fl:
        fac=o['basic']['name']
        g={};RT={}
        for s in o['subjects']:
            m=re.fullmatch(r'(\d+)%',s.get('rate') or '')
            if m: RT.setdefault(s['facultySubject'],[]).append((int(m.group(1)),s['exam']))
            if not re.fullmatch(r'[0-9.]+',s['deviation'] or ''): continue
            g.setdefault(s['facultySubject'],[]).append(s)
        for fs,rows in g.items():
            if f in(1,2):
                pre=[r for r in rows if '前期' in r['exam']]
                if pre: rows=pre
            best=max(rows,key=lambda r:float(r['deviation']))
            rt=0;re_=''
            bm=re.fullmatch(r'(\d+)%',best.get('rate') or '')
            cand=RT.get(fs,[])
            if bm: rt,re_=int(bm.group(1)),best['exam']
            elif cand:
                pref=[c_ for c_ in cand if '前期' in c_[1]] if f in(1,2) else [c_ for c_ in cand if '共テ' in c_[1] and '併用' not in c_[1]]
                rt,re_=max(pref or cand)
            parts=fs.split('｜',1)
            dept=parts[1] if len(parts)>1 else ''
            if dept==parts[0]: dept=''
            if not dept and parts[0]+'学部'!=fac and parts[0]!=fac.replace('学部',''): dept=parts[0]
            out.append({'u':n,'k':c,'t':f,'fam':n in fam,'f':fac,'d':dept.replace('－','・'),'x':float(best['deviation']),'e':best['exam'],'c':cat(fac,dept),'r':rt,'re':re_})
for o in out:
    if o['u']=='東京大学' and re.match(r'[文理]科[一二三]類',o['d']): o['f'],o['d']=o['d'],''
    if o['c']=='その他':
        c2=cat(o['d'],'')
        if c2!='その他' and c2!='看護・医療': o['c']=c2
seen=set();o2=[]
for o in out:
    if o['u']=='東京大学':
        if o['f'] in seen: continue
        seen.add(o['f'])
    o2.append(o)
out=o2
names=list(dict.fromkeys(o['u'] for o in out))
cats=list(dict.fromkeys(o['c'] for o in out))
comp={'src':'旺文社 大学受験パスナビ（偏差値は河合塾提供・第3回全統共通テスト・記述模試／更新日2026年11月25日）','cats':cats,
 'univ':[[n,U[n][0],U[n][1],1 if n in fam else 0] for n in names],
 'rows':[[names.index(o['u']),o['f'],o['d'],o['x'],o['e'],cats.index(o['c']),o['r'],o['re']] for o in out]}
json.dump(comp,open('game/data.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out))
from collections import Counter
print(Counter(o['c'] for o in out))
