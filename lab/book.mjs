import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
import fs from 'node:fs/promises';

import sync from 'node:fs';
const c=i=>String.fromCharCode(65+i),money='#,##0.000;[Red](#,##0.000);0.000',pct='0.00%;[Red](0.00%);0.00%';
let wb;
function sheet(name,head,note,widths,columns,rows,formats={}){
 const a=wb.worksheets.add(name),end=c(columns.length-1);
 a.showGridLines=false;
 for(let i=0;i<widths.length;i++)a.getRange(c(i)+'1').format.columnWidth=widths[i];
 for(let i of [1,2]){
  const b=a.getRange(`A${i}:${end}${i}`);b.merge();b.values=[[i===1?head:note]];
  b.format={fill:i===1?'#103E39':'#E3F0EA',font:{bold:i===1,size:i===1?16:10,color:i===1?'#FFFFFF':'#16473D'},rowHeight:i===1?33:36,verticalAlignment:'center',wrapText:true}
 }
 const h=a.getRange(`A4:${end}4`);h.values=[columns];h.format={fill:'#165C51',font:{color:'#FFFFFF',bold:true,size:10},rowHeight:34,wrapText:true,verticalAlignment:'center'};
 const range=a.getRange(`A5:${end}${4+rows.length}`);range.values=rows.map(r=>r.map(x=>String(x).startsWith('=')?null:x));
 range.format={font:{size:10,color:'#243C40'},rowHeight:26,verticalAlignment:'center',wrapText:true};
 rows.forEach((row,i)=>{
  if(i%2===0)a.getRange(`A${5+i}:${end}${5+i}`).format.fill='#EFF5F3';
  row.forEach((v,j)=>{
   let b=a.getRange(c(j)+(5+i));
   if(String(v).startsWith('=')){b.formulas=[[v]];b.format.font={color:'#0A302D',bold:true,size:10}}
   else if(typeof v==='number')b.format.font.color='#185DA2';
  });
 });
 for(let col in formats)a.getRange(`${col}5:${col}${4+rows.length}`).setNumberFormat(formats[col]);
 a.freezePanes.freezeRows(4);return a
}
async function save(file){
 await fs.mkdir('dist',{recursive:true});for(const a of wb.worksheets.items){
  let blob=await wb.render({sheetName:a.name,range:'A1:F10',format:'png',scale:1});
  await fs.writeFile('dist/'+a.name+'.png',new Uint8Array(await blob.arrayBuffer()))
 }
 const x=await SpreadsheetFile.exportXlsx(wb);await x.save('public/'+file+'.xlsx')
}
wb=Workbook.create()
const read=k=>JSON.parse(sync.readFileSync('public/'+k+'.json','utf8'))
const {q,grid:g,order}=read('study'),tests=read('tests')
const f='#,##0;[Red](#,##0);0',m='#,##0.00;[Red](#,##0.00);0.00'
sheet('Decision','01    /    Hold full rollout','Risk research    •    Blue values are inputs. Rates use booked accounts. EL covers only auto approvals.',[29,19,19,21,23],['Guardrail','Baseline','Candidate','Target','Status'],[
['Auto bad rate','=Routes!C5/Routes!B5','=Routes!C6/Routes!B6',.16,'=IF(C5<=D5,"PASS","HOLD")'],
['Auto share drop',0,'=(Routes!B5-Routes!B6)/Inputs!B5',.15,'=IF(C6<=D6,"PASS","HOLD")'],
['Review growth',0,'=Routes!D6/Routes!D5-1',.5,'=IF(C7<=D7,"PASS","HOLD")'],
['Auto EL reduction',0,'=1-Routes!G6/Routes!G5',.1,'=IF(C8>=D8,"PASS","HOLD")']
],{B:pct,C:pct,D:pct})
const inp=[['Matured rows',q.mature,'Frozen project input • matured_flag = 1'],['Daily cases',10000,'Synthetic flow'],['Analysts',100,'Illustrative headcount'],['Hours / day',8,'Per analyst'],['Productive share',.8,'Between 0 and 1'],['Minutes / review',10,'Assumption register A002'],['Labor per hour',12,'Source units, illustrative'],['Review decline',.3,'Assume random selection'],['Yield',.14,'Same illustrative period'],['Funding',.05,'Share of final EAD'],['Other costs',.01,'Share of final EAD'],['LGD multiplier',1,'Sensitivity on proxy loss'],['Candidate allocation',1,'0 to 100% of daily flow']]
const a=sheet('Inputs','02    /    Scenario settings','Source • susayold/risk-system-rule-implementation / public/study.json    |    Assumptions only, no VIB data.',[31,21,60],['Parameter','Input','Basis'],inp)
for(let i of [9,12,13,14,15,16,17])a.getRange('B'+i).setNumberFormat(pct)
const list=[0,1,2,3,4,order[0],order.find(i=>!g[i].D[0])]
sheet('Routes','03    /    Historical routing','Source • study.json    |    Cutoffs = auto / upper / DTI / FICO. Zero disables overlays. Last two rows show constrained alternatives.',[25,17,15,16,15,22,22,22,22],['ID · Cutoffs','Auto','Auto bad','Review','Decline','Auto EAD','Auto EL','Review EAD','Review EL'],list.map(i=>{let x=g[i];return ['#'+i+' · '+x.cfg.join('/'),x.A[0],x.A[1],x.M[0],x.D[0],x.A[2],x.A[3],x.M[2],x.M[3]]}),{B:f,C:f,D:f,E:f,F:f,G:m,H:f,I:m})
sheet('Workforce','04    /    Capacity and backlog','Flat daily flow    |    Edit Inputs to vary workload. FTE uses rounded daily arrivals. No opening backlog.',[23,18,18,17,16,17,17],['Scenario','Review share','In / day','Capacity','Min FTE','Gap / day','Day 30 queue'],['Baseline','Candidate','Blended'].map((t,k)=>{let i=k+5;return [t,k===2?'=B5+(B6-B5)*Inputs!B17':'=Routes!D'+i+'/Inputs!B5','=ROUND(B'+i+'*Inputs!B6,0)','=INT(Inputs!B7*Inputs!B8*60*Inputs!B9/Inputs!B10)','=ROUNDUP(C'+i+'*Inputs!B10/(Inputs!B8*60*Inputs!B9),0)','=C'+i+'-D'+i,'=MAX(0,F'+i+'*30)']}),{B:pct,C:f,D:f,E:f,F:f,G:f})
sheet('Contribution','05    /    Review sensitivity','Random approval of remaining reviews    |    Same-period estimated amounts in source units. No realized savings.',[25,22,22,22,22,22],['ID','Final EAD','Final EL','Labor','Net contribution','Expected count'],list.map((k,j)=>{let i=j+5;return ['#'+k,'=Routes!F'+i+'+(1-Inputs!B12)*Routes!H'+i,'=(Routes!G'+i+'+(1-Inputs!B12)*Routes!I'+i+')*Inputs!B16','=Routes!D'+i+'*Inputs!B10/60*Inputs!B11','=B'+i+'*(Inputs!B13-Inputs!B14-Inputs!B15)-C'+i+'-D'+i,'=Routes!B'+i+'+Routes!D'+i+'*(1-Inputs!B12)']}),{B:m,C:m,D:m,E:m,F:m})
sheet('Evidence','06    /    Executed tests','Frozen results from public/tests.csv. Expand the source CSV for full HTTP payloads and timestamps.',[12,18,54,34,34,14],['BR','Case','Input','Expected','Actual','Test'],tests.map(row=>row.slice(0,6).map(x=>x.length>55?'See tests.csv':x))).getRange('A5:F145').format.rowHeight=44
await save('Policy')


