import math
def _gstats(g):
    n=len(g); m=sum(g)/n
    if n<2: return m,-math.inf
    v=sum((x-m)**2 for x in g)/(n-1)
    return m, m-1.645*math.sqrt(v/n)

def _left(api):
    return api.budget()['left']

def research(g, api):
    parent=api.parent()
    cands=[]
    try:
        d=api.diagnose(parent,'main',16)
        cands=list(api.targeted(d['id'],parent))
    except Exception:
        cands=[]
    for _ in range(8):
        cands.append(api.jitter(parent,0.1,True,0.35))
    total=len(cands)
    alive=cands[:]
    pos=0; L=8
    try:
        while len(alive)>1 and _left(api) >= (len(alive)+1)*L:
            end=pos+L
            p=api.score(parent,'main',pos,end)
            if len(p)<L: break
            stats=[]
            for i,c in enumerate(alive):
                s=api.score(c,'main',pos,end)
                gg=[a-b for a,b in zip(s,p)]
                m,ucb=_gstats(gg)
                stats.append((m,ucb,i))
            ranked=sorted(stats,key=lambda t:-t[0])
            surv=[t for t in ranked if t[1]>=0]
            if len(surv)<2: surv=ranked[:2]
            surv=surv[:max(2,len(ranked)//2)]
            alive=[alive[t[2]] for t in surv]
            pos=end; L*=2
        if len(alive)==0:
            return {'submitted':False,'successor':None,'outcome':'no_survivors','n_candidates':total}
        best=alive[0]
        n=_left(api)//2
        if n<4:
            return {'submitted':False,'successor':None,'outcome':'no_confirm_budget','n_candidates':total}
        p=api.score(parent,'conf',0,n)
        s=api.score(best,'conf',0,n)
        gg=[a-b for a,b in zip(s,p)]
        m,ucb=_gstats(gg)
        if m>0 and ucb>0:
            return {'submitted':True,'successor':best,'outcome':'promoted','n_candidates':total}
        return {'submitted':False,'successor':None,'outcome':'not_significant','n_candidates':total}
    except Exception:
        return {'submitted':False,'successor':None,'outcome':'budget_or_error','n_candidates':total}
