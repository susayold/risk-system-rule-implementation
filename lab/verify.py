"""Verify a published snapshot, or the recalculated outputs in replay mode."""
import argparse

# The evidence checks below use assertions. Never emit a success receipt when
# Python's optimization mode would compile those checks out.
if not __debug__:
    raise SystemExit("Verification requires assertions: unset PYTHONOPTIMIZE and omit -O/-OO.")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--replay", action="store_true", help="check recalculated outputs without comparing their snapshot hashes")
args = parser.parse_args()

from pathlib import Path
import json,hashlib,csv,math
from openpyxl import load_workbook
from ops import econ,queue
from engine import policies
P=Path('public')
def read(k):return json.loads((P/(k+'.json')).read_text())
if not args.replay:
 for f,h in read('manifest').items():
  assert hashlib.sha256((P/f).read_bytes()).hexdigest()==h,f
s=read('study');g=s['grid'];q=s['q'];tests=read('tests')
assert hashlib.sha256(Path('data/project6_policy_input.csv.gz').read_bytes()).hexdigest()==q['sha256']
assert len(tests)==len(set(x[1] for x in tests))==141 and all(x[5]=='PASS' for x in tests)
assert len(s['lookup'])==6110 and len(g)==371 and all(any(x['gaps']) for x in g)
assert [g[i]['cfg'] for i in s['presets']]==policies
for v in g:
 assert sum(v[k][0] for k in 'AMD')==q['mature']
 assert sum(v[k][1] for k in 'AMD')==q['events']
 assert v['A'][0]==g[0]['A'][0]-v['out'][0]+v['into'][0]
 assert v['out'][0]<=v['M'][0]
w=load_workbook(P/'Policy.xlsx',data_only=True)
assert len(w.sheetnames)==6
for sheet in w:
 for row in sheet:
  assert all(c.data_type!='e' for c in row)
assert [w['Decision'][f'E{i}'].value for i in range(5,9)]==['PASS','HOLD','HOLD','PASS']
assert w['Workforce']['G6'].value==queue(g[1]['M'][0]/q['mature'])[-1][4]
for i,k in enumerate([0,1,2,3,4,s['order'][0],next(j for j in s['order'] if not g[j]['D'][0])],5):
 x=g[k]
 for cell,target in zip(list(w['Routes'].rows)[i-1][1:],[*x['A'][:2],x['M'][0],x['D'][0],*x['A'][2:],*x['M'][2:]]):
  assert math.isclose(cell.value,target,rel_tol=1e-8)
 assert math.isclose(w['Contribution'][f'E{i}'].value,econ(x)[-1],abs_tol=.1)
assert [r[1].value for r in list(w['Evidence'].rows)[4:]]==[r[1] for r in tests]
print('Verified manifest or replay, workbook, 371 route groups and 141 checks')

