import re,json,glob
src=open(glob.glob('script/*.md')[0],encoding='utf-8').read()
c=src[src.index('\n## 第四部分'):src.index('\n## 第五部分')]
chs=re.split(r'\n# (第[一二三四五六七八九十]+章[：:][^\n]*)',c)
N={'白石':'澪','夏目':'阳菜','月城':'雪乃','雨宫':'纱夜'}
S=[];CN={'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,'十一':11,'十二':12,'十三':13,'十四':14,'十五':15}
def parse(body,pre,n,hero=''):
    L=re.split(r'\n### 【?章末附录',body)[0].split('\n')
    g=None;node=None;k=0;i=0;once=False
    def add(*a):
        nonlocal g,once
        S.append(list(a)+([0]*(3-len(a)))+[g] if g else list(a))
        if once: g=None;once=False
    while i<len(L):
        s=L[i].strip();i+=1
        if not s or s=='---': continue
        if s.startswith('### ▶ 玩家选择节点'):
            g=None;k+=1;node=f'{pre}{n}-{k}';opts=[]
            while i<len(L):
                t=L[i].strip();o=re.match(r'- \*\*选项 ([A-E])\*\*[：:](.*)',t)
                if o: opts.append(re.sub(r'（若[^）]*）|（→[^）]*）','',o[2]).strip().strip('「」').split('」（')[0])
                elif t and opts: break
                i+=1
            add('c',node,opts);continue
        m=re.match(r'#{2,4} (?:【)?分支 ([A-E])([：:～】]|$)',s)
        if m: g=None if m[2]=='～' else [node,m[1]];continue
        m=re.match(r'### ▶ 分支 (\d)',s)
        if m: g=['R',m[1]];continue
        m=re.match(r'## ▶ 结局.*?(HE|NE|BE)',s)
        if m: g=['E',m[1]];continue
        m=re.search(r'条件分支 ([ABC])：若第十一章',s)
        if m: g=[f'{pre}11-1',m[1]];continue
        if '条件判定' in s: g=['3-1','B'];continue
        if s.startswith('#### `[否则'): g=['!3-1','B'];continue
        if s.startswith('*(') and '第五章' in s:
            if 'A 或 C' in s: g=['!y5-1','B'];once=True
            else: g=['y5-1','B']
            continue
        m=re.match(r'- \*\*(若第三章选择 A 或 B|否则（若第三章选择 C)[^*]*\*\*[：:](.*)',s)
        if m: g=['!y3-1','C'] if m[1].startswith('若') else ['y3-1','C'];add('n',m[2]);g=None;continue
        if '变量变化' in s:
            who='';e=[]
            for w,v,d in re.findall(r'(白石|夏目|月城|雨宫)?[^`白夏月雨A-Z]{0,6}`?(AFFECTION|TRUST|HONESTY|MEMORY) *([+-]\d)',s):
                if w: who=N[w]
                e.append(['' if v in('HONESTY','MEMORY') else who or hero,v,int(d)])
            if e: add('v',e)
            continue
        if s.startswith('`['):
            if '汇合' in s:
                g=None;t=s.split(']`',1)[1].strip()
                if t: add('n',t)
            continue
        if s.startswith('#'):
            if s.startswith('## ') or s.startswith('### '): g=None
            continue
        if s.startswith('>') or s.startswith('```') or s.startswith('**实装'): continue
        m=re.match(r'\*\*【(.+?)】\*\*(.*)',s)
        if m:
            tag,rest=m[1],m[2].strip()
            if tag in('BGM','音效','地点','视角','在场人物') or '完' in tag: continue
            if tag=='时间': add('t',rest.strip('` '));continue
            if tag.startswith('背景'):
                q=re.search(r'`(BG_\w+)`(?:（([^）]*)）)?',rest)
                if q: add('b',q[1],(q[2] or '').split('・')[0])
                elif rest: add('n',rest)
                continue
            if tag=='立绘':
                head=rest.split('｜')[0][:30]
                who=[v for w,v in N.items() if w in head]
                if '木下' in head: who=['木下']
                e=re.search(r'表情[：:]`([^`]+)`',rest)
                if who: add('p',who,'退场' if '退场' in rest else (e[1] if e else ''))
                continue
            if tag in('动作','背景切换/镜头微移'): add('n',rest);continue
            txt=[rest] if rest else []
            while i<len(L) and L[i].strip() and not re.match(r'(\*\*【|`|#|>|---|\*\()',L[i].strip()):
                txt.append(L[i].strip());i+=1
            if txt: add('s',re.sub(r'画外音（(.*)）',r'\1（画外）',tag),'\n'.join(txt).replace('**',''))
            continue
        add('n',s.strip('*').replace('**',''))
def seg(a,z): 
    x=src[src.index('\n## '+a):]
    return x[:x.index('\n## '+z)] if z else x
def chapters(text,pat,pre,label,hero=''):
    c=re.split(pat,text)
    for j in range(1,len(c),2):
        S.append(['h',label+c[j]]);parse(c[j+1],pre,j//2+1,hero)
chapters(seg('第四部分','第五部分'),r'\n# (第[一二三四五六七八九十]+章[：:][^\n]*)','','')
S.append(['end','0'])
for no,a,z,pre,hero in [('1','第六部分','第七部分','m','澪'),('2','第七部分','第八部分','h','阳菜'),('3','第八部分','第九部分','y','雪乃'),('4','第九部分','第十部分','z','纱夜')]:
    S.append(['start',no])
    chapters(seg(a,z),r'\n# [^\n]*线・(第[一二三四五六七八九十]+章[：:][^\n]*)',pre,hero+'线・',hero)
    S.append(['end',no])
S.append(['start','X']);chapters(seg('第十部分','第十一部分'),r'\n# (第[一二三四五六七八九十]+场[：:][^\n]*)','x','隐藏线・');S.append(['end','X'])
S.append(['start','T']);chapters(seg('第十一部分',None),r'\n# 真结局・(第[一二三四]场[：:][^\n]*)','t','真结局・');S.append(['end','T'])
titles=[x for x in S if x[0]=='h']
d=json.dumps(S,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
open('web/index.html','w').write(open('web/template.html').read().replace('__DATA__',d))
from collections import Counter
print(len(titles),Counter(x[0] for x in S),[ (x[1],len(x[2])) for x in S if x[0]=='c'])
