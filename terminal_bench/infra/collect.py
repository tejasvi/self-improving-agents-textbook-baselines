"""collect.py PREFIX -> rows.jsonl on stdout: one row per finished trial of jobs whose name starts with PREFIX."""
import json,sys,os,glob,collections
P=os.path.expanduser('~/pilot'); L=collections.defaultdict(list)
for l in open(P+'/ledger/ledger.jsonl'):
    r=json.loads(l); L[r['run']].append(r)
for f in sorted(glob.glob(f'{P}/jobs/{sys.argv[1]}*/*/result.json')):
    d=os.path.dirname(f); r=json.load(open(f)); mp=d+'/agent/shi_meta.json'
    m=json.load(open(mp)) if os.path.exists(mp) else {}
    a=r.get('config',{}).get('agent',{}); run='/'.join(d.split('/')[-2:]); c=L.get(run,[]); ok=[x for x in c if x['status']==200]
    ex=r.get('exception_info') or {}; rw=(r.get('verifier_result') or {}).get('rewards') or {}
    rc=open(d+'/agent/rc.txt').read().strip() if os.path.exists(d+'/agent/rc.txt') else None
    ae=r.get('agent_execution') or {}
    model=(a.get('model_name') or '').split('/')[-1]; cost=sum(x['usd'] for x in c)
    B={'claude-opus-5-6':2.0,'claude-haiku-5-5':.25}.get(model,1.0)
    print(json.dumps(dict(run=run,job=run.split('/')[0],task=r['task_name'].split('/')[-1],arm=(a.get('kwargs') or {}).get('arm') or a.get('name'),model=model,
      reward=rw.get('reward'),exc=ex.get('exception_type'),excmsg=(ex.get('exception_message') or '')[:200],rc=rc,calls=len(ok),errs=len(c)-len(ok),usd=round(cost,5),budget_out=cost>=B,
      inp=sum((x.get('inp') or 0)+(x.get('cw') or 0)+(0 if model.startswith('gemini') else (x.get('cr') or 0)) for x in ok),out=sum(x.get('out') or 0 for x in ok),
      last=ok[-1]['stop'] if ok else None,ncut=sum(x['stop']=='max_tokens' for x in ok),refusals=sum(x['stop']=='refusal' or not (x.get('inp') or x.get('out') or x.get('cr') or x.get('cw')) for x in ok),t0=ae.get('started_at'),t1=ae.get('finished_at'))))
