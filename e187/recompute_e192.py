import json,math
A=json.load(open('artifacts/e192/E192_ANALYSIS.json'));n=bad=0
for lab in('main','rep'):
    D=[json.loads(l) for l in open(f'artifacts/e192/raw/{lab}.jsonl')];assert len({d['d'] for d in D})==48
    def ser(a,b,cells): return [sum((sum(c[a])-sum(c[b]))/30 for c in d['cells'] if (c['drift'],c['k']) in cells)/len(cells) for d in D]
    T=2.0117405137297668
    def st(x): m=sum(x)/48;s=math.sqrt(sum((v-m)**2 for v in x)/47);return m,m-T*s/48**.5
    c13=[(r,k) for r in(1,3) for k in(2,4)];c6=[(6,2),(6,4)]
    for key,(a,b,c) in {'adapt_vs_scratchx':('adapt','scratchx',c13),'adapt_vs_frozen':('adapt','frozen',c13),'adapt_vs_scratchx_drift6':('adapt','scratchx',c6),'prune_vs_adapt':('prune','adapt',c13+c6)}.items():
        m,lo=st(ser(a,b,c));r=A['salts'][lab]['contrasts'][key];n+=2;bad+=abs(m-r['mean'])>1e-9;bad+=abs(lo-r['lo'])>1e-6
    for (r,k) in c13: # same direction in the equal-or-less-search cells?
        s=[(d['cells'],) for d in D]; q=[c for d in D for c in d['cells'] if (c['drift'],c['k'])==(r,k)]
        more=sum(c['cost']['adapt']>c['cost']['scratchx'] for c in q); sub=[(sum(c['adapt'])-sum(c['scratchx']))/30 for c in q if c['cost']['adapt']<=c['cost']['scratchx']]
        print(lab,(r,k),'adapt used more search in',more,'/48; gain where it did not:',round(sum(sub)/len(sub),4) if sub else None,len(sub))
print(n-bad,'/',n)
