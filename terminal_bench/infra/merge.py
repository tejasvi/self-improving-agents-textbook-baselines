"""merge.py ALLROWS -> final_s1.jsonl, final_s2.jsonl. Repeats replace originals whatever they scored (PILOT_LOG.md)."""
import json,sys,collections
R=[json.loads(l) for l in open(sys.argv[1])]; T='torch-pipeline-parallelism'; rep=collections.Counter()
for st in ('1','2'):
    D={(r['model'],r['arm'],r['task']):r for r in R if r['job'].startswith(f's{st}_')}; n0=len(D)
    for r in R:
        if r['job'][:3] in ((f't{st}_',) if st=='1' else ('t2_','q2_','g2_','x2_')):
            k=(r['model'],r['arm'],r['task']); assert k in D,k
            rep[st,r['job'][:2],r['arm'],(D[k]['reward'] or 0)>=1,(r['reward'] or 0)>=1]+=1; D[k]=r
    assert len(D)==n0; print('stage',st,n0)
    with open(f'final_s{st}.jsonl','w') as f:
        for r in D.values(): f.write(json.dumps(r)+'\n')
print('repeats: (stage, kind, arm, original passed, repeat passed): n')
for k,v in sorted(rep.items()): print('  ',k,v)
print('ungraded in final stage 2:',[(r['model'],r['arm'],r['task']) for r in map(json.loads,open('final_s2.jsonl')) if r['reward'] is None])
