"""mkjob.py NAME CONCURRENCY MODELS ARMS TASKS|all  -> writes ~/pilot/cfg/NAME.json for harbor run -c"""
import sys,json,os
n,c,ms,arms,ts=sys.argv[1:6]; P=os.path.expanduser('~/pilot')
ds={'path':P+'/terminal-bench-2-1/tasks'}
if ts!='all': ds['task_names']=open(ts).read().split() if os.path.exists(ts) else ts.split(',')
cfg={'job_name':n,'jobs_dir':P+'/jobs','n_attempts':1,'n_concurrent_trials':int(c),
 'environment':{'type':'docker','delete':True},
 'agents':[({'name':'oracle'} if a=='oracle' else {'import_path':'shi_agent:ShiAgent','model_name':'vertex/'+m,'kwargs':{'arm':a}}) for m in ms.split(',') for a in arms.split(',')],
 'datasets':[ds]}
os.makedirs(P+'/cfg',exist_ok=True); json.dump(cfg,open(f'{P}/cfg/{n}.json','w'),indent=1)
