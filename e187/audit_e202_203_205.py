import json,random
from cain.cain2027.e184 import engine_domain as D
import math
rng=random.Random(202);ab=set("abcXYZ123")
P=["".join(rng.choice(sorted(ab)) for _ in range(rng.randint(3,9))) for _ in range(150)]
sig=lambda p:tuple(D.run_seq(p,x) for x in P)
for n in(202,203,205):
    dv=json.load(open(f'artifacts/e{n}/E{n}_DEV_TASKS.json'))['dev'];se=json.load(open(f'artifacts/e{n}/E{n}_SEALED_TASKS.json'))['sealed'];r=json.load(open(f'artifacts/e{n}/E{n}_RUN_REPORT.json'))
    ok=all(p in D.PRIMS for f in se.values() for t in f for p in t['program']);tot=dis=ov=0;bad=0
    for f in se:
        ds={sig(t['program']) for t in dv[f]};s=[sig(t['program']) for t in se[f]];tot+=len(s);dis+=len(set(s));ov+=sum(x in ds for x in s)
        bad+=sum(1 for t in se[f] if [D.run_seq(t['program'],x) for x in t['inputs']]!=t['outputs'])
    print(n,'primitives known',ok,'sealed',tot,'distinct behaviours',dis,'also in dev',ov,'task/program mismatches',bad)
    q=r['controls'] if 'controls' in r else {}
    for k,c in r['controls'].items():
        w,l=c['child_only'],c['parent_only'];m=w+l;p=sum(math.comb(m,i) for i in range(w,m+1))/2**m if m else 1
        assert abs(p-c['p_one_sided'])<1e-9*max(1,p),(n,k)
    print('   ',{f:(v['sealed_curve_l4'],) for f,v in r['families'].items()})
print('--- deduplicated')
for n in(202,203,205):
    se=json.load(open(f'artifacts/e{n}/E{n}_SEALED_TASKS.json'))['sealed'];r=json.load(open(f'artifacts/e{n}/E{n}_RUN_REPORT.json'));W=L=0;K=None
    for f,v in r['families'].items():
        c=v['controls'];K=list(c)
        d4=c.get('depth4') or c.get('depth4_solved') or next((c[k] for k in c if 'depth4' in k),None)
        if isinstance(d4,dict): d4=d4.get('solved') or d4.get('solved_uids') or d4.get('uids')
        fin=set(v['final_l4']);d4=set(d4 or []);seen=set()
        for t in se[f]:
            g=sig(t['program'])
            if g in seen: continue
            seen.add(g);a=t['uid'] in fin;b=t['uid'] in d4;W+=a and not b;L+=b and not a
    m=W+L;print(n,'control keys',K,'distinct-task final vs depth4:',W,L,'p',sum(math.comb(m,i) for i in range(W,m+1))/2**m if m else 1)
