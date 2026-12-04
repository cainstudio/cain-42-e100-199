import json,math,sys; CH=sys.argv[1] if len(sys.argv)>1 else 'main'
R=[json.loads(l) for l in open('artifacts/e181/raw/sealed_rows.jsonl')]; C=json.load(open('artifacts/e181/raw/'+CH+'.json'))
for e in C[1:]:
    if 'sealed_vs_parent' not in e: print(e['generation'],'stop'); continue
    r=[x for x in R if x['chain']==CH and x['generation']==e['generation']]; by={}
    for x in r: by.setdefault(x['campaign'],[]).append(x['child_q']-x['parent_q'])
    m=[sum(v)/len(v) for v in by.values()]; mu=sum(m)/16; sd=math.sqrt(sum((v-mu)**2 for v in m)/15); h=2.1314495*sd/4
    t=e['sealed_vs_parent']['task_level']['mean_diff']; cl=e['sealed_vs_parent']['campaign_level']
    print(e['generation'],e['change'],len(r),'mean',round(mu,5),'rep',t,'campaign CI',round(mu-h,4),round(mu+h,4),'reported',cl['ci95'],'campaigns + / -',sum(v>0 for v in m),sum(v<0 for v in m),'task w/l',sum(x['child_q']>x['parent_q'] for x in r),sum(x['child_q']<x['parent_q'] for x in r))
