import json,math
A=json.load(open('artifacts/e186/E186_ANALYSIS.json'))['salts']; bad=0;n=0
def chk(a,b):
    global bad,n; n+=1; bad+=abs(a-b)>1e-9
for lab in('main','rep'):
    D=[json.loads(l) for l in open(f'artifacts/e186/raw/{lab}.jsonl')]
    assert len(D)==len({d['d'] for d in D})==64
    s=lambda d,g,k='0':sum(d['gens'][g]['sealed'][k])/30
    m=lambda f:sum(map(f,D))/64
    for g in range(6): chk(m(lambda d:s(d,g)),A[lab]['curve'][g])
    for g in range(5):
        x=[s(d,g+1)-s(d,g) for d in D]; mu=sum(x)/64; sd=math.sqrt(sum((v-mu)**2 for v in x)/63)
        chk(mu,A[lab]['steps'][g]['mean']); chk(mu-1.9983405425207412*sd/8,A[lab]['steps'][g]['lo'])
    for k in('0','1','3','6'): chk(m(lambda d:s(d,5,k)-s(d,0,k)),A[lab]['drift'][k]['mean'])
    chk(m(lambda d:(sum(d['gens'][5]['sealed']['0'])-sum(d['gens'][5]['rand']))/30),A[lab]['vs_random']['mean'])
    c=[k for k in D[0] if k not in('d','levels','gens')]; print(lab,'other keys',c)
    for k in c:
        if isinstance(D[0][k],list) and len(D[0][k])==30: print(k,m(lambda d:s(d,5)-sum(d[k])/30),A[lab]['vs_compute']['mean'])
    for g in range(6): print(g,[sum(sum(d['gens'][g]['sealed']['0'][6*l:6*l+6]) for d in D)/(6*64) for l in range(5)])
print(n-bad,'/',n)
