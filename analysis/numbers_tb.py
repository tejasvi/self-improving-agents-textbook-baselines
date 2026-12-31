"""numbers_tb.py : Terminal-Bench 2.1 study -> paper/numbers_tb.tex, paper/tab_tb.tex, paper/tab_tbmodels.tex, results/summary_tb.json
Two scores: ok = the protocol's rule (runs that reach the dollar or time limit, or crash, fail); gr = the grader's result for the work present.
Contrasts: equal weight per model, 10,000 bootstrap resamples of tasks (as PILOT_PROTOCOL.md); exact McNemar tests, Holm over models."""
import json,os,random,math,collections
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=lambda f:[json.loads(l) for l in open(f'{H}/results/{f}')]
R=L('TB_stage2.jsonl'); O=[r for r in L('TB_all_runs.jsonl') if r['job'].startswith('s2_')]; S1=L('TB_stage1.jsonl'); A=L('TB_all_runs.jsonl')
MS=[('claude-haiku-5-5','Haiku~5.5'),('claude-sonnet-5-6','Sonnet~5.6'),('claude-opus-5-6','Opus~5.6'),('gemini-helium','Gemini Helium'),('gemini-4-neon','Gemini~4 Neon')]
AR=[('seed','DGM seed'),('cap16k','cap-only seed'),('L','textbook move L'),('redesign','one-shot redesign'),('evolved',"loop 3's agent")]
gr=lambda r:float((r['reward'] or 0)>=1)
limit=lambda r:bool(r['budget_out'] or r['exc'] or r['rc']!='0')
ok=lambda r:0.0 if limit(r) else gr(r)
def tab(rows,f=ok): return {(r['model'],r['arm'],r['task']):f(r) for r in rows}
D=tab(R); DG=tab(R,gr); T=sorted({r['task'] for r in R}); M=[m for m,_ in MS]; assert len(R)==2225==len(D) and len(T)==89
ref={(r['model'],r['task']) for r in R if r['refused_first']}
def con(a,b,ms=M,D=D,skip=(),T=T):
    rng=random.Random(1); d={m:{t:D[m,a,t]-D[m,b,t] for t in T if (m,a,t) in D and (m,b,t) in D and (m,t) not in skip} for m in ms}
    def est(ts):
        v=[]
        for m in ms:
            x=[d[m][t] for t in ts if t in d[m]]
            if x: v.append(sum(x)/len(x))
        return 100*sum(v)/len(v)
    B=sorted(est(rng.choices(T,k=len(T))) for _ in range(10000)); return est(T),B[250],B[9749]
N={}; sg=lambda x:f'{x:+.1f}' if abs(round(x,1))>0 else '0.0'
def put(n,c):
    N[n],N[n+'lo'],N[n+'hi']=map(sg,c); a=[abs(x) for x in c]; N[n+'Abs']=f'{a[0]:.1f}'
    if c[0]<0: N[n+'Abslo'],N[n+'Abshi']=sg(-c[2]),sg(-c[1])
C={'tbL':('L','seed'),'tbCap':('cap16k','seed'),'tbLvCap':('L','cap16k'),'tbEvoL':('evolved','L'),'tbRedL':('redesign','L'),'tbEvo':('evolved','seed'),'tbRed':('redesign','seed'),'tbEvoCap':('evolved','cap16k')}
J={}
for n,(a,b) in C.items():
    J[n]=con(a,b); put(n,J[n]); J[n+'G']=con(a,b,D=DG); put(n+'G',J[n+'G'])
put('tbLnoref',con('L','seed',skip=ref)); put('tbEvoLnoref',con('evolved','L',skip=ref)); put('tbLorig',con('L','seed',D=tab(O))); put('tbEvoLorig',con('evolved','L',D=tab(O))); put('tbEvoLGorig',con('evolved','L',D=tab(O,gr))); put('tbEvoLGnoref',con('evolved','L',D=DG,skip=ref))
S1T=sorted({r['task'] for r in S1}); put('tbTrial',con('L','seed',D=tab(S1),T=S1T)); put('tbTrialorig',con('L','seed',D=tab([r for r in A if r['job'].startswith('s1_')]),T=S1T)); N['tbTrialN']=str(len(S1T))
nt=[t for t in T if t not in S1T]; put('tbLnew',con('L','seed',T=nt)); 
def mc(a,b,m,D=D):
    x=sum(D[m,a,t]>D[m,b,t] for t in T); y=sum(D[m,a,t]<D[m,b,t] for t in T); n=x+y
    return min(1,2*sum(math.comb(n,i) for i in range(min(x,y)+1))/2**n)
def holm(P):
    q=sorted(P.items(),key=lambda z:z[1]); a=0; o={}
    for i,(k,p) in enumerate(q): a=max(a,min(1,p*(len(q)-i))); o[k]=a
    return o
hL=holm({m:mc('L','seed',m) for m in M}); hE=holm({m:mc('evolved','L',m) for m in M}); hC=holm({m:mc('cap16k','seed',m) for m in M}); hLG=holm({m:mc('L','seed',m,DG) for m in M}); hEG=holm({m:mc('evolved','L',m,DG) for m in M}); hCG=holm({m:mc('cap16k','seed',m,DG) for m in M})
N['tbHolmMax']=f'{max(hL.values()):.3f}'; N['tbHolmMaxG']=f'{max(hLG.values()):.3f}'; N['tbHolmEvoMinG']=f'{min(hEG.values()):.2f}'; J['holm']={'L':hL,'evo-L':hE,'cap':hC,'L graded':hLG,'evo-L graded':hEG,'cap graded':hCG}
G=collections.defaultdict(list)
for r in R: G[r['arm']].append(r); G[r['model'],r['arm']].append(r)
P=lambda x,f=ok:100*sum(map(f,x))/len(x); c=lambda x:sum(r['usd'] for r in x)/len(x)
rows=[]
for a,n in AR:
    x=G[a]; cut=sum(r['last']=='max_tokens' for r in x); bo=sum(r['budget_out'] for r in x); to=sum(r['exc']=='AgentTimeoutError' for r in x)
    I=lambda z:'$%s$ [$%s$, $%s$]'%tuple(map(sg,z)); g='--' if a=='seed' else I(con(a,'seed')); gg='--' if a=='seed' else I(con(a,'seed',D=DG)); lim=[r for r in x if limit(r)]
    rows.append(f"{n} & {P(x):.1f} & {g} & {P(x,gr):.1f} & {gg} & {c(x):.2f} & {cut} & {len(lim)} \\\\")
    k={'seed':'Seed','cap16k':'CapA','L':'LA','redesign':'RedA','evolved':'EvoA'}[a]; N['tbR'+k]=f'{P(x):.1f}'; N['tbG'+k]=f'{P(x,gr):.1f}'; N['tbLim'+k]=str(len(lim)); N['tbLimP'+k]=f'{sum(map(gr,lim)):.0f}'; N['tbTime'+k]=str(to); N['tbU'+k]=f'{c(x):.2f}'; N['tbCut'+k]=str(cut); N['tbBud'+k]=str(bo)
open(H+'/paper/tab_tb.tex','w').write('\n'.join(rows)+'\n')
rows=[]; ap=[]
for m,n in MS:
    e=con('L','seed',[m]); v=con('evolved','L',[m]); w=con('L','cap16k',[m]); J[m]={'L-seed':e,'evo-L':v,'L-cap':w}
    q=lambda f,D:' & '.join(f"{P(G[m,a],f):.1f}" for a,_ in AR)
    rows.append(n+' & '+q(ok,D)+' & $%s$ [$%s$, $%s$] \\\\'%tuple(map(sg,e)))
    ap.append(n+' & '+q(gr,DG)+' & $%s$ [$%s$, $%s$] & '%tuple(map(sg,con('evolved','L',[m],D=DG)))+' / '.join(str(sum(map(limit,G[m,a]))) for a,_ in AR)+f" & {sum(x==m for x,_ in ref)} \\\\")
open(H+'/paper/tab_tbgraded.tex','w').write('\n'.join(ap)+'\n')
open(H+'/paper/tab_tbmodels.tex','w').write('\n'.join(rows)+'\n')
Lg=[J[m]['L-seed'][0] for m in M]; print('per model',{m:(J[m]['L-seed'],con('L','seed',[m],D=DG),con('cap16k','seed',[m]),con('cap16k','seed',[m],D=DG)) for m in M}); N['tbLmin']=f'{min(Lg):.0f}'; N['tbLmax']=f'{max(Lg):.0f}'
sc=[r for r in G['seed'] if r['last']=='max_tokens']; assert not any(map(gr,sc)); N['tbCutPassed']='none'
N['tbNeonEvoBud']=str(sum(r['budget_out'] for r in G['gemini-4-neon','evolved']))
N['tbHeliumEvoBud']=str(sum(r['budget_out'] for r in G['gemini-helium','evolved']))
N['tbCostRatio']=f"{c(G['evolved'])/c(G['L']):.1f}"; N['tbRef']=str(len(ref)); N['tbRefTasks']=str(len({t for _,t in ref}))
rp=[r for r in A if r['job'][:3] in('t2_','q2_','g2_','x2_')]; N['tbRep']=str(len(rp)); N['tbRepG']=str(sum(r['job'][:2]=='g2' for r in rp))
N['tbUsd']='740'; J['refused']=sorted(ref); J['limit']={a:sum(map(limit,G[a])) for a,_ in AR}
import re
bad=[k for k in N if not re.fullmatch('[A-Za-z]+',k)]; assert not bad,bad
open(H+'/paper/numbers_tb.tex','w').write('% generated by analysis/numbers_tb.py\n'+''.join(f'\\newcommand{{\\{k}}}{{{v}}}\n' for k,v in sorted(N.items())))
json.dump({'numbers':N,'contrasts':J},open(H+'/results/summary_tb.json','w'),indent=1); print(json.dumps(N,indent=0)); print(open(H+'/paper/tab_tb.tex').read(),open(H+'/paper/tab_tbmodels.tex').read()); print(json.dumps(J['holm'],indent=0))
