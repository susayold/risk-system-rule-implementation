import {chromium} from 'playwright'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const base=process.argv[2]||'http://127.0.0.1:8491/'
const browser=await chromium.launch({executablePath:process.env.BROWSER_PATH||undefined})
try{
const p=await browser.newPage()
p.setDefaultTimeout(8000)
let errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('response',r=>{if(r.status()>=400) errors.push(r.url())})
const get=async()=>p.locator('main').innerText()
const go=async x=>{await p.goto(base+x);await p.waitForSelector('main')}
const sel=(k,x)=>p.selectOption('#'+k,String(x))
const set=async(k,x)=>{await p.fill('#'+k,String(x));await p.press('#'+k,'Tab')}
const pages=['home','rules','simulator','backtest','optimize','impact','operations','rollout','tests','docs']
let count=0
for(let width of [375,768,1366]){
 await p.setViewportSize({width,height:860})
 for(let lang of ['vi','en']){
 await go('?lang='+lang+'#home')
 for(let id of pages){
 await p.locator('nav a[href$="#'+id+'"]').click()
 await p.waitForSelector('nav a[aria-current][href$="#'+id+'"]')
 assert.equal(await p.locator('html').getAttribute('lang'),lang)
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,id+width)
 assert((await get()).length>180,id)
 assert(!/NaN|undefined|Infinity/.test(await get()),id)
 count++
 }
 }
}
console.log('views',count)
const study=JSON.parse(fs.readFileSync('public/study.json'))
const near=study.grid.filter(row=>row.gaps.filter(Boolean).length===1).length
await go('?lang=en#home')
const verdict=await p.locator('.verdict').innerText()
assert(verdict.includes(study.q.feasible+' of '+study.q.unique+' feasible'))
assert(verdict.includes(near+' policies meet 3 of 4 constraints.'))
assert(verdict.includes(study.q.tried.toLocaleString('en-US')+' configurations evaluated.'))
assert(verdict.includes('FULL ROLLOUT ON HOLD'))
await go('?lang=en#rollout')
assert((await get()).includes('No rollout share from 1% to 100% meets all conditions.'))
await go('?lang=en#simulator')
const tests=JSON.parse(fs.readFileSync('public/tests.json'))
let routes=0
for(let [br,id,input,exp,act] of tests){
 if(!['BR1','BR2','BR4'].includes(br))continue
 let x=JSON.parse(input),[a,u,h,f]=x.custom||[]
 const params=new URLSearchParams({lang:'en',policy:x.custom?5:x.policy,p:x.pd===null?0:Number((x.pd*100).toFixed(7)),t:x.dti,s:x.fico,missing:Number(x.pd===null),...(x.custom?{a,u,h,f}:{})})
 await go('?'+params+'#simulator')
 let txt=await p.locator('.pair section').last().innerText()
 let token=act.startsWith('[')?act.match(/CR\d+[AMD]?/)[0]:act.length===1?({M:'Review',A:'Auto',X:'Exception',D:'Decline'})[act]:act
 assert(txt.includes(token),id+' '+txt+' '+token)
 routes++
}
console.log('route comparisons',routes)
await go('?lang=en#operations')
const minStaff=()=>p.locator('#min-daily-staff').innerText()
assert.equal(await minStaff(),'132')
await sel('shock',5)
assert.equal(await minStaff(),'338')
await sel('shock',6)
assert.equal(await minStaff(),'Not achievable')
assert((await get()).includes('No reviews on day 7'))
await sel('shock',0)
await set('opening',10000)
assert.equal(await minStaff(),'393')
await set('opening',0)
const records=fs.readFileSync('public/queue.csv','utf8').trim().split(/\r?\n/).slice(1)
for(let i=0;i<=6;i++){
 await sel('shock',i)
 let lines=await p.locator('details tbody tr').evaluateAll(rows=>rows.map(row=>Array.from(row.cells,c=>c.textContent).join(',')))
 assert.deepEqual(lines,records.filter(x=>x.startsWith(i+',')).map(x=>x.slice(2)))
}
await sel('days',90);await set('staff',132)
assert((await get()).includes('D90'))
const queueCsv=async()=>{
 const pending=p.waitForEvent('download')
 await p.click('#csv')
 const event=await pending
 return [event.suggestedFilename(),fs.readFileSync(await event.path(),'utf8')]
}
const [holidayName,holidayCsv]=await queueCsv()
assert.match(holidayName,/^queue-p[0-9]+-holiday-d7-100pct-90d-staff132-vol10000-h8-util80-min10-open0-sla1[.]csv$/)
assert.equal(holidayCsv.split('\n').length,91)
await sel('shock',5)
const combined=await queueCsv()
assert.notEqual(combined[0],holidayName)
assert.notEqual(combined[1],holidayCsv)
await p.reload()
assert.deepEqual(await queueCsv(),combined)
await sel('shock',6)
await p.click('#lang');await p.reload();assert.equal(await p.inputValue('#staff'),'132')
await p.goBack();assert.equal(await p.locator('html').getAttribute('lang'),'en')
await p.goForward();assert.equal(await p.locator('html').getAttribute('lang'),'vi')
await go('?lang=en#rules')
await set('a',23);await set('u',28);await sel('h',30);await sel('f',660)
const d=JSON.parse(fs.readFileSync('public/study.json'))
const best=d.order[0]
assert((await get()).includes('#'+best+' '))
await p.click('nav a[href$="#home"]');assert((await get()).includes('130,594'))
await p.click('nav a[href$="#optimize"]');await p.click('button[data-grid="250"]')
assert((await get()).includes('#250 '))
await p.click('nav a[href$="#impact"]')
for(let i=0;i<5;i++){
 await sel('policy',i)
 let row=fs.readFileSync('public/economics.csv','utf8').split(/\r?\n/).find(x=>x.startsWith(i+',0.3,')).split(',')
 assert((await get()).includes((Number(row[6])/1e6).toFixed(2)+'M'))
}
await go('?lang=en&policy=999&days=0&shock=-1&time=invalid#bad')
assert.equal(await p.inputValue('#policy'),'1')
await go('?lang=en#tests');await sel('filter',5);assert.equal(await p.locator('tbody tr').count(),9)
await go('?lang=en#docs')
const links=await p.locator('a[download]').evaluateAll(links=>links.map(x=>x.href))
for(let l of links){
 let f=new URL(l).pathname.split('/').pop()
 let res=await p.request.get(l)
 assert(res.ok(),l)
 assert(fs.readFileSync('public/'+f).equals(await res.body()),f)
}
for(let f of ['index.html',...fs.readFileSync('index.html','utf8').match(/lab-assets\/[\w.-]+/g)]){
 let res=await p.request.get(base+f)
 assert(fs.readFileSync(f).equals(await res.body()),f)
}
assert.deepEqual(errors,[])
console.log('PASS',links.length,'downloads + deployed assets, 210 queue rows, economics, history, bad states, CSV, deep links')
}finally{await browser.close()}
