import csv,json,os,sqlite3,tempfile
from pathlib import Path
from datetime import datetime,timezone
from fastapi.testclient import TestClient
from engine import app,policies,Example
from ops import queue,econ
P=Path('public')
d=json.loads((P/'study.json').read_text())
g=d['grid'];n=d['q']['mature']
def write(name,cols,records):
 with open(P/(name+'.csv'),'w',encoding='utf8',newline='') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(records)
(P/'schema.json').write_text(json.dumps(Example.model_json_schema(),indent=2))
stamp=datetime.now(timezone.utc).isoformat()
results=[]
def check(req,case,inp,expected,got):
 results.append([req,case,json.dumps(inp,separators=(',',':')),str(expected),str(got),'PASS' if got==expected else 'FAIL',stamp])
client=TestClient(app)
def post(data):
 response=client.post('/simulate',json=data)
 if response.status_code==422:return {'route':'422'}
 response.raise_for_status()
 return response.json()
def example(j,p,t=20,f=700):
 return dict(policy=j,pd=p,dti=t,fico=f)
with tempfile.TemporaryDirectory(dir='.') as tmp:
 os.environ['AUDIT_DB']=tmp+'/checks.sqlite'
 with open('uat_test_cases.csv',encoding='utf-8-sig') as file:
  for r in csv.DictReader(file):
   j=0 if r['scenario_id'].startswith('baseline') else int(r['scenario_id'][9])
   x=example(j,float(r['input_pd']) if r['input_pd'] else None,float(r['input_dti']),float(r['input_fico']))
   check('BR1',r['test_id'],x,{'Manual Review':'M','Approve':'A','Decline':'D','Exception Queue':'X'}[r['expected_decision']],post(x)['route'])
 for j,(a,u,_,__) in enumerate(policies):
  for k,(p,route) in enumerate([(None,'M'),(-1,'X'),(0,'A'),((a-.01)/100,'A'),(a/100,'A'),((a+.01)/100,'M'),((u-.01)/100,'M'),(u/100,'M'),((u+.01)/100,'D'),(1,'D'),(20,'X')]):
   x=example(j,p);got=post(x)
   code='CR001' if p is None else 'CR000' if route=='X' else f'CR0{j+1}'+route
   check('BR2',f'B{j}-{k}',x,[route,code],[got['route'],got['rule']])
  for k,(key,val) in enumerate([('fico',299),('dti',-1),('bad_flag',1),('policy',6),('pd','0.2')]):
   x=example(j,.18);x[key]=val
   check('BR3',f'NEG{j}-{k}',x,'422',post(x)['route'])
 for i,(t,f,why) in enumerate([(34.99,660,[]),(35,660,['DTI']),(35.01,661,['DTI']),(30,659,['FICO']),(40,640,['DTI','FICO'])]):
  for k,p in enumerate([.2,.201,.36,None]):
   x=example(3,p,t,f);result=post(x)
   expected=['CR030' if why else 'CR04A','CR04M','CR04D','CR001'][k]
   check('BR4',f'OV{i}-{k}',x,[expected,why if not k else []],[result['rule'],result['reasons']])
 def sit(i,inp,e,a):check('BR5',f'SIT{i:03}',inp,e,a)
 x=example(1,.22);res=post(x)
 with sqlite3.connect(os.environ['AUDIT_DB']) as db:
  inp,out=db.execute('SELECT input,output FROM audit WHERE rowid=?',(res.pop('event'),)).fetchone()
  sit(1,x,[dict(x,custom=None),res],[json.loads(inp),json.loads(out)])
 db.close()
 sit(2,'PD deciles',10,len(d['q']['levels']))
 sit(3,'preset replay at .22','AMMMM',''.join(post(example(j,.22))['route'] for j in range(5)))
 sit(4,'null and invalid',['CR001','CR000'],[post(example(0,p))['rule'] for p in [None,-.1]])
 sit(5,'overlay before band',['PD','OVERLAY','CR030'],post(example(3,.18,35))['trace'])
 records=list(csv.DictReader(open(P/'reconcile.csv')))
 sit(6,'80 matched outputs',80,sum(abs(float(r['difference']))<.01 for r in records))
 sit(7,'study to CSV',len(g),len(list(csv.DictReader(open(P/'grid.csv')))))
 def replay(j,fault=False):
  return [post(example(j,None if fault and i%20==0 else .22))['rule'] for i in range(100)]
 before=replay(0);during=replay(1,True)
 sit(8,'100 records / 5 null',5,during.count('CR001'))
 sit(9,'percent scale fault','X',post(example(1,20))['route'])
 restored=replay(0)
 check('BR6','RECOVERY','25 > 20 + feed fault > 25',[100,95,100],[before.count('CR01A'),during.count('CR02M'),sum(a==b for a,b in zip(before,restored))])
 for i in d['order'][:3]:
  x=dict(example(0,.18,40,610),custom=g[i]['cfg'])
  check('BR4','GRID'+str(i),x,'M' if x['custom'][2] else 'A',post(x)['route'])
rate=g[1]['M'][0]/n
logs=[]
for mode in range(7):
 log=queue(rate,mode)
 logs.extend([[mode]+r for r in log])
 check('BR7','Q'+str(mode),'30 days',True,all(r[4]==sum(t[1]-t[3] for t in log[:r[0]]) and 0<=r[5]<=r[4] for r in log))
write('queue','stress day incoming capacity done backlog overdue',logs)
write('economics','id reviewDecline expectedCount exposure expectedLoss labor contribution',([i,r,*econ(v,r)] for i,v in enumerate(g) for r in [.2,.3,.4]))
write('tests','requirement id input expected actual result UTC',results)
write('trace','BR requirement owner cases failed',([key,desc,owner,sum(r[0]==key for r in results),sum(r[0]==key and r[5]!='PASS' for r in results)] for key,desc,owner in [('BR1','Legacy routes','Policy'),('BR2','Bands and exceptions','Risk'),('BR3','Input contract','IT'),('BR4','Priority and overlay','Policy'),('BR5','Integration and data','IT'),('BR6','Rollback','IT'),('BR7','Queue balance','Operations')]))
print(len(results),[r for r in results if r[5]!='PASS'][:3])
assert all(r[5]=='PASS' for r in results)
(P/'tests.json').write_text(json.dumps(results,separators=(',',':')))

