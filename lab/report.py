from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import json
from pathlib import Path
p=Path("public")
d=json.loads((p/'study.json').read_text())
g=d['grid'];n=d['q']['mature'];b,c=g[:2];best=d['order'][0];alt=next(i for i in d['order'] if not g[i]['D'][0])
cv=Canvas(str(p/'Policy.pdf'),pagesize=(595,842),invariant=1)
cv.setTitle("Credit policy implementation | Decision and evidence")
ink='#112e46';teal='#08685f';gray='#496276'
def tx(x,y,s,size=11,b=False,color=ink):
 font='Helvetica-Bold' if b else 'Helvetica'
 assert x+cv.stringWidth(s,font,size)<590,s
 cv.setFillColor(color);cv.setFont(font,size);cv.drawString(x,842-y,s)
def block(y,h,msg):
 tx(40,y,h,14,True,teal)
 for i,t in enumerate(simpleSplit(msg,'Helvetica',11,509)):tx(40,y+22+16*i,t,11,False,gray)
def page(i,label,title,sub):
 cv.setFillColor(ink);cv.rect(0,690,595,152,fill=1,stroke=0)
 tx(40,40,'CREDIT POLICY LAB    /    '+label,10,True,'#ffcf85')
 tx(40,89,title,24,True,'#ffffff');tx(40,119,sub,11,False,'#deedf2')
 tx(40,795,'Source   /   Frozen policy input, study.json, tests.csv and queue.csv     |     Research only',9,False,gray)
 tx(40,816,'NGUYEN PHAM KHOI NGUYEN     /     RISK SYSTEMS     /     2.0',9,True,teal)
 tx(510,816,f'0{i} / 03',10,True)
def table(y,rows):
 for j,row in enumerate(rows):
  yy=y+j*31
  cv.setFillColor(teal if not j else '#eaf3f4' if j%2 else '#f4f7fa')
  cv.rect(40,842-yy-30,515,30,fill=1,stroke=0)
  for x,t in zip([49,214,318,421],row):tx(x,yy+19,t,10,not j or x==49,'#ffffff' if not j else ink)
page(1,'DECISION MEMO','Hold the 20% rollout','Reduced risk in the auto-approved pool comes with a 150.02% increase in reviews.')
block(191,'Decision requested','Keep the change in shadow testing. No equivalent routing group met all four limits. Revisit review capacity and test a different queue design before considering a pilot.')
table(265,[['Historical replay','25% baseline','20% proposal','Limit / impact'],['Auto approval','79.79%','49.47%','-30.32 pp'],['Auto bad rate','17.64%','14.64%','Max 16%'],['Manual review','261,015','652,585','+391,570'],['Auto EL (millions)','1,021.72','511.29','-49.96%'],['Bad capture','30.20%','64.07%','+33.87 pp']])
block(491,'Who changes route?','Of 391,570 booked accounts moving from auto approval to review, 88,217 had the observed adverse outcome. The other 303,353 also enter the queue. No one is directly declined in either of these two replays.')
block(596,'A smaller pilot cannot meet both limits','Keeping the same mix, at most 33.33% can move to the new policy within the workload limit. At least 66.07% must move to bring the blended auto bad rate to 16%. The separate auto volume constraint allows roughly 49.5%.')
block(702,'Interpretation','The 49.96% figure measures loss exposure leaving the automatic route. It excludes subsequent review approvals and cannot be read as realized savings.')
cv.showPage()
page(2,'OPTIMIZATION','No feasible route in the grid','6,110 parameter combinations   /   371 distinct historical routes   /   10 PD values')
block(192,'Test design','Require an auto bad rate at or below 16%, auto share loss at most 15 percentage points, review growth at most 50% and auto EL reduction of at least 10%. Rank misses by count and then combined percentage-point gap.')
table(277,[['Policy / cutoffs','Auto bad','Review','Direct decline']]+[[f"#{i}   "+' / '.join(map(str,g[i]['cfg'])),f"{g[i]['A'][1]/g[i]['A'][0]:.2%}",f"{g[i]['M'][0]:,}",f"{g[i]['D'][0]:,}"] for i in [0,1,best,alt]])
block(468,'Why the nearest option is still on hold','The nearest result exceeds the bad-rate cap and moves 130,594 cases to direct decline. With no direct declines, the closest alternative exceeds both bad-rate and review limits. Columns in the first field are auto PD, review ceiling, DTI and FICO. Zero disables the overlay.')
block(583,'Stability check',f"At 20%, the auto bad rate was {c['early'][1]/c['early'][0]:.2%} through 2016 and {c['late'][1]/c['late'][0]:.2%} in 2017. The pooled 95% conditional binomial interval is {c['ci'][0]:.2%} to {c['ci'][1]:.2%}. That interval does not capture time drift or selection effects.")
block(690,'Data boundary','1,291,521 matured accounts out of 1,347,681. PD was assigned using event rates in the same pool. This is a descriptive routing exercise. Rejected outcomes, actual staff costs and independent validation are unavailable.')
cv.showPage()
page(3,'OPERATIONS & CONTROLS','What breaks at 10,000 cases a day?','Simulated flow   /   8 hours per analyst   /   80% productive time   /   10 minutes per case')
table(183,[['Daily simulation','Baseline','Candidate','Change'],['Cases for review','2,021','5,053','+3,032'],['Capacity (100 staff)','3,840','3,840','0'],['Minimum analysts','53','132','+79'],['Day 30 backlog','0','36,390','+36,390']])
block(381,'Illustrative economics','Assume 30% of reviews decline at random, 14% yield, 5% funding, 1% other costs and 12 per labor hour. Estimated post-review EL changes from 1,337.28M to 1,184.15M. Contribution changes from 66.49M to 89.84M in source units. Actual review outcomes are unknown.')
block(494,'Incident exercise','The API replayed 100 synthetic records at 22% PD. After switching to the 20% rules, five missing scores entered the exception review path. Restoring the old configuration and clean feed reproduced all 100 baseline decisions.')
block(605,'Controls before a pilot','IT should check feed scale and missingness immediately. Operations should track daily backlog and SLA. Risk should compare matured outcomes by cohort. Keep simulated release gates separate from technical tests and obtain an independent review.')
block(708,'Reproduction','Use public/reconcile.csv for 80 historical checks and public/tests.csv for individual assertions. Run the local API only with synthetic inputs.')
cv.save()

