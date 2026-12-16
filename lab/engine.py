from contextlib import closing
from pathlib import Path
import json, sqlite3, os
from typing import Annotated
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, model_validator
config=json.loads(Path(__file__).with_name("policies.json").read_text())
policies=config['presets']
class Example(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True,allow_inf_nan=False)
    policy: Annotated[int,Field(ge=0,le=4)]
    pd: float|None
    dti: Annotated[float,Field(ge=0,le=999)]
    fico: Annotated[float,Field(ge=300,le=850)]
    custom:list[int]|None=None
    @model_validator(mode='after')
    def validate_grid(self):
        if self.custom is not None:
            a,u,h,f=self.custom
            if not(15<=a<=30 and 25<=u<=40 and a<u and ((h==f==0) or (h in range(30,51,5) and f in range(620,701,20)))):
                raise ValueError("Outside lab grid")
        return self

def decide(r):
    a,u,h,f=r.custom or policies[r.policy]
    p=r.pd
    prefix='GRID-' if r.custom else f'CR0{r.policy+1}'
    reasons=[]
    trace=['PD']
    if p is None: rule,route='CR001','M'
    elif not 0<=p<=1: rule,route='CR000','X'
    else:
        trace.append('OVERLAY' if h else 'NO_OVERLAY')
        if h and p<=a/100:
            if r.dti>=h: reasons.append('DTI')
            if r.fico<f: reasons.append('FICO')
        if reasons: rule,route='CR030','M'
        else:
            trace.append('BAND')
            route='A' if p<=a/100 else 'M' if p<=u/100 else 'D'
            rule=prefix+route
    return dict(version=config['version'],cfg=[a,u,h,f],rule=rule,route=route,reasons=reasons,trace=trace+[rule])

app=FastAPI(title='Synthetic routing lab')
@app.post('/simulate')
def simulate(row:Example):
    result=decide(row)
    with closing(sqlite3.connect(os.getenv('AUDIT_DB','events.sqlite'))) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS audit(ts DEFAULT CURRENT_TIMESTAMP, input TEXT, output TEXT)')
        i=db.execute('INSERT INTO audit(input,output) VALUES(?,?)',(row.model_dump_json(),json.dumps(result))).lastrowid
    return dict(result,event=i)

