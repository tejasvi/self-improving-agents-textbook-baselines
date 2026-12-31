"""mkrep.py : after stage 2. Writes the repeat jobs fixed in PILOT_LOG.md (torch task, all arms; Gemini runs with a retried 400)."""
import json,os,collections,subprocess,sys
P=os.path.expanduser('~/pilot'); M=['claude-opus-5-6','claude-sonnet-5-6','gemini-4-neon','gemini-helium','claude-haiku-5-5']; T='torch-pipeline-parallelism'; Q=['qemu-startup','qemu-alpine-ssh']
def job(n,m,arms,tasks,c,env=None):
    subprocess.run([sys.executable,P+'/infra/mkjob.py',n,str(c),m,','.join(arms),','.join(tasks)],check=True)
    if env:
        f=f'{P}/cfg/{n}.json'; d=json.load(open(f)); d['verifier']={'env':env}; json.dump(d,open(f,'w'),indent=1)
    print(n,arms,len(tasks))
for m in M:
    job('t2_'+m,m,['seed','cap16k','L','redesign','evolved'],[T],5,{'OMP_NUM_THREADS':'1'}); job('t1_'+m,m,['seed','L'],[T],2,{'OMP_NUM_THREADS':'1'})
    job('q2_'+m,m,['seed','cap16k','L','redesign','evolved'],Q,5); d=json.load(open(f'{P}/cfg/q2_{m}.json')); d['datasets']=[{'path':P+'/tasks_fix'}]; json.dump(d,open(f'{P}/cfg/q2_{m}.json','w'),indent=1)
bad=collections.defaultdict(set)
for l in open(P+'/ledger/ledger.jsonl'):
    r=json.loads(l)
    if r['run'].startswith('s2_') and r['status']==502 and str(r.get('err')).startswith('400'): bad[r['run']].add(1)
g=collections.defaultdict(set)
for run in bad:
    m=json.load(open(f'{P}/jobs/{run}/agent/shi_meta.json')); t=run.split('/')[1].split('__')[0]
    rj=json.load(open(f'{P}/jobs/{run}/result.json'))['task_name'].split('/')[-1]
    if rj!=T and rj not in Q: g[m['model'],m['arm']].add(rj)
for (m,a),ts in sorted(g.items()): job(f'g2_{a}_{m}',m,[a],sorted(ts),8)
import glob
x=collections.defaultdict(set)
for f in glob.glob(P+'/jobs/s2_*/*/result.json'):
    r=json.load(open(f)); e=(r.get('exception_info') or {}).get('exception_type'); a=r['config']['agent']; t=r['task_name'].split('/')[-1]; m=a['model_name'].split('/')[-1]; arm=a['kwargs']['arm']
    if ((r.get('verifier_result') or {}).get('rewards') or {}).get('reward') is None and t!=T and t not in Q and t not in g.get((m,arm),()): x[m,arm].add(t)
for (m,a),ts in sorted(x.items()): job(f'x2_{a}_{m}',m,[a],sorted(ts),3)
