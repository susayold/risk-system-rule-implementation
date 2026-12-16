from pathlib import Path
import numpy as np,pandas as pd,hashlib,json,itertools,duckdb
from engine import policies
P=Path("public")
src=Path("data/project6_policy_input.csv.gz")
cols="loan_id application_month matured_flag predicted_pd bad_flag dti fico ead lgd purpose risk_grade dti_band fico_band segment_overlay_flag expected_loss".split()
df=pd.read_csv(src,usecols=cols)
q=dict(source=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),rows=len(df),duplicates=int(df.loan_id.duplicated().sum()),missing=df.isna().sum().to_dict())
d=df[df.matured_flag==1].copy()
n=len(d)
assert n==1291521 and not q['duplicates'] and not d[cols].isna().any().any()
assert d.predicted_pd.between(0,1).all() and d.lgd.between(0,1).all() and d.ead.gt(0).all() and d.bad_flag.isin([0,1]).all()
assert np.allclose(d.expected_loss,d.predicted_pd*d.lgd*d.ead)
assert (d.segment_overlay_flag==((d.dti>=35)|(d.fico<660))).all()
months=sorted(d.application_month.unique())
q.update(mature=n,excluded=len(df)-n,levels=sorted(d.predicted_pd.unique()),start=months[0],end=months[-1],recent=months[-12],extreme=int((d.dti>=100).sum()),events=int(d.bad_flag.sum()))
P.joinpath("audit.json").write_text(json.dumps(q,indent=2))
d['dt']=np.searchsorted([30,35,40,45,50],d.dti,'right')
d['fi']=np.searchsorted([620,640,660,680,700],d.fico,'right')
d['late']=d.application_month>=months[-12]
g=duckdb.sql("""select predicted_pd,dt,fi,late,count(*) as num,sum(bad_flag) as bad,
sum(ead) as exp_amt,sum(predicted_pd*ead*lgd) as el from d group by all order by 1,2,3,4""").df()
arr=g[['num','bad','exp_amt','el']].to_numpy()
def stats(mask):
 a,b,e,l=arr[mask].sum(0)
 return [int(a),int(b),round(e,2),round(l,2)]
def masks(t,a,u,h,f):
 pdv=t.predicted_pd.to_numpy()
 ov=(t.dt.to_numpy()>=((h-30)//5+1))|(t.fi.to_numpy()<((f-620)//20+1)) if h else False
 return np.logical_and(pdv<=a/100,np.logical_not(ov)),pdv>u/100
base=masks(g,25,35,0,0)[0]
seen={};grid=[];lookup={};rng=np.random.default_rng(417)
def score(c):
 a,z=masks(g,*c)
 k=(a.tobytes(),z.tobytes())
 if k not in seen:
  seen[k]=len(grid)
  x=stats(a);y=stats(~(a|z));b=stats(base);r=stats(~base)
  rate=x[1]/x[0];drop=(b[0]-x[0])/n;growth=y[0]/r[0]-1;red=1-x[3]/b[3]
  gaps=[round(max(0,i),8) for i in [rate-.16,drop-.15,growth-.50,.10-red]]
  late=g.late.to_numpy()
  grid.append(dict(cfg=c,A=x,M=y,D=stats(z),out=stats(base&~a),into=stats(~base&a),early=stats(a&~late),late=stats(a&late),ci=(np.quantile(rng.binomial(x[0],rate,2000)/x[0],[.025,.975])).tolist(),gaps=gaps,cap=1-x[1]/q['events']))
 lookup[','.join(map(str,c))]=seen[k]
 return seen[k]
presets=[score(c) for c in policies]
for a,u in itertools.product(range(15,31),range(25,41)):
 if a<u:
  for h,f in [(0,0),*itertools.product(range(30,51,5),range(620,701,20))]:score([a,u,h,f])
order=sorted(range(len(grid)),key=lambda i:(np.count_nonzero(grid[i]['gaps']),sum(grid[i]['gaps']),-grid[i]['cap'],-grid[i]['A'][0],grid[i]['D'][0]))
q.update(unique=len(grid),tried=len(lookup),feasible=sum(not any(v['gaps']) for v in grid))
print(q,grid[order[0]],flush=True)
ref=pd.read_csv("reports/policy_scenario_impact_summary.csv")
rows=[];seg=[];hist=[]
for i,c in enumerate(policies):
 v=grid[presets[i]];x,y,z=v['A'],v['M'],v['D']
 calc=dict(total_scored_accounts=n,approved_accounts=x[0],manual_review_accounts=y[0],declined_accounts=z[0],exception_queue_accounts=0,approval_rate=x[0]/n,manual_review_rate=y[0]/n,decline_rate=z[0]/n,approved_bad_rate=x[1]/x[0],manual_review_bad_rate=y[1]/y[0],decline_bad_rate=z[1]/max(1,z[0]),bad_capture_non_approved=v['cap'],approved_ead=x[2],approved_expected_loss=x[3],approved_el_rate=x[3]/x[2],estimated_ops_hours=y[0]/6)
 for name,value in calc.items():
  old=ref.iloc[i][name];rows.append([i,name,old,value,value-old]);assert np.isclose(old,value,rtol=1e-9,atol=.01 if name=='approved_expected_loss' else 1e-9),(i,name,old,value)
 a,z=masks(d,*c)
 d['auto']=a.astype(int);d['review']=(~(a|z)).astype(int);d['ab']=a*d.bad_flag
 d['moved']=((d.predicted_pd<=.25)&~a).astype(int)
 d['mb']=d.moved*d.bad_flag
 for col in ['purpose','risk_grade','dti_band','fico_band','application_month']:
  agg=d.groupby(col).agg(N=('bad_flag','size'),approved=('auto','sum'),bad=('ab','sum'),reviews=('review','sum'),out=('moved','sum'),outBad=('mb','sum'))
  for key,r in agg.iterrows():
   (hist if col=='application_month' else seg).append([i,col,key,*map(int,r)])
for name,records in [('segments',seg),('months',hist)]:
 pd.DataFrame(records,columns='policy dimension bucket N approved approvedBad reviews movedFromAuto movedBad'.split()).to_csv(P/(name+'.csv'),index=False)
pd.DataFrame(rows,columns='policy metric original replay difference'.split()).to_csv(P/'reconcile.csv',index=False)
pd.DataFrame([dict(id=i,auto=t['cfg'][0],upper=t['cfg'][1],DTI=t['cfg'][2],FICO=t['cfg'][3],approved=t['A'][0],review=t['M'][0],decline=t['D'][0],badRate=t['A'][1]/t['A'][0],capture=t['cap'],routedEL=t['A'][3],breaches=np.count_nonzero(t['gaps'])) for i,t in enumerate(grid)]).to_csv(P/'grid.csv',index=False)
P.joinpath('study.json').write_text(json.dumps(dict(q=q,grid=grid,lookup=lookup,presets=presets,order=order,seg=seg,hist=hist),separators=(',',':'),allow_nan=False))

