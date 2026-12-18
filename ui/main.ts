import data from '../public/study.json'
import tests from '../public/tests.json'
import cfg from '../lab/policies.json'
import './style.css'
const {q,lookup,grid,order,presets}=data,N=q.mature,b=grid[0],best=order[0],alt=order.find(i=>!grid[i].D[0])!
const defaults={lang:'vi',policy:1,a:20,u:35,h:0,f:0,p:18.5,t:38,s:645,missing:0,vol:10000,staff:100,hours:8,util:80,time:10,days:30,opening:0,sla:1,shock:0,roll:100,decl:30,margin:14,fund:5,other:1,wage:12,lgd:100,filter:0,view:0,axis:0,segment:0,sort:0}
const bounds={policy:[0,5],a:[15,30],u:[25,40],h:[0,50],f:[0,700],p:[-100,2000],t:[0,999],s:[300,850],missing:[0,1],vol:[100,100000],staff:[1,5000],hours:[1,12],util:[1,100],time:[5,30],days:[30,90],opening:[0,1000000],sla:[1,10],shock:[0,6],roll:[0,100],decl:[10,60],margin:[0,40],fund:[0,30],other:[0,20],wage:[0,200],lgd:[50,150],filter:[0,7],view:[0,2],axis:[0,2],segment:[0,3],sort:[0,2]}
const ids=['home','rules','simulator','backtest','optimize','impact','operations','rollout','tests','docs']
let r:any,en=false,page=0,v:any,c:any,idx=1
const L=(vi,enText)=>en?enText:vi,fmt=(x,d=0)=>Number(x).toLocaleString(en?'en-US':'vi-VN',{minimumFractionDigits:d,maximumFractionDigits:d}),pct=x=>fmt(x*100,2)+'%',mn=x=>fmt(x/1e6,2)+'M',bad=x=>x[1]/x[0],auto=x=>x.A[0]/N,rev=x=>x.M[0]/N,red=x=>1-x.A[3]/b.A[3],growth=x=>rev(x)/rev(b)-1
const title=()=>en?['Overview','Policy rules','Simulator','Backtest','Optimization','Business impact','Operations','Rollout','UAT / SIT','Documents']:['Tổng quan','Quy tắc','Thử hồ sơ','Backtest','Tối ưu','Tác động','Vận hành','Triển khai','UAT / SIT','Tài liệu']
const names=()=>['Baseline · 25%','Candidate · 20%',L('Thận trọng','Conservative')+' · 15%','Overlay · 20%',L('Từ chối','Decline')+' > 30%',L('Tùy chỉnh','Custom')]
const pill=(ok,label='')=>`<span class="pill ${ok?'good':'warn'}">${label||(ok?L('Đạt','Met'):L('Chưa đạt','Not met'))}</span>`
const btn=(label,attrs)=>`<button ${attrs}>${label}</button>`
const link=(i,label=title()[i])=>`<a href="${location.search}#${ids[i]}">${label} ↗</a>`
const cards=(...list)=>`<div class="cards">${list.map(([k,a,h])=>`<div><small>${k}</small><strong>${a}</strong><small>${h||''}</small></div>`).join('')}</div>`
const box=(h,body)=>`<section><h2>${h}</h2>${body}</section>`
const note=t=>`<p class="note">${t}</p>`
const table=(cols,rows)=>`<div class="table" tabindex="0"><table><thead><tr>${cols.map(x=>'<th>'+x+'</th>').join('')}</tr></thead><tbody>${rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')}</tbody></table></div>`
const sel=(k,label,opts,values=opts.map((_,i)=>i))=>`<label>${label}<select id="${k}">${opts.map((o,i)=>`<option value="${values[i]}" ${r[k]===values[i]?'selected':''}>${o}</option>`).join('')}</select></label>`
const num=(k,label)=>`<label>${label}<input id="${k}" type="number" min="${bounds[k][0]}" max="${bounds[k][1]}" step="${['p','t','s'].includes(k)?'any':1}" value="${r[k]}"></label>`
const fields=(...xs)=>'<div class="fields">'+xs.join('')+'</div>'
const gates=x=>table([L('Giới hạn','Guardrail'),L('Mục tiêu','Target'),L('Kết quả','Result'),L('Trạng thái','Status')],[
[L('Tỷ lệ xấu tự duyệt','Auto bad rate'),'≤ 16%',pct(bad(x.A)),pill(!x.gaps[0])],
[L('Giảm tự duyệt','Auto drop'),'≤ 15 pp',fmt((auto(b)-auto(x))*100,2)+' pp',pill(!x.gaps[1])],
[L('Tăng thẩm định','Review growth'),'≤ 50%',pct(growth(x)),pill(!x.gaps[2])],
[L('Giảm EL tự duyệt','Auto EL reduction'),'≥ 10%',pct(red(x)),pill(!x.gaps[3])]])
const policy=(i)=>btn('#'+i,`data-grid="${i}"`)
const summary=x=>cards([L('Tự duyệt','Auto approval'),pct(auto(x)),fmt(x.A[0])],[L('Tỷ lệ xấu tự duyệt','Auto bad rate'),pct(bad(x.A)),fmt(x.A[1])+L(' hồ sơ xấu',' events')],[L('Thẩm định','Manual review'),fmt(x.M[0]),pct(rev(x))],[L('EL tự duyệt','Auto EL'),mn(x.A[3]),'Δ '+pct(-red(x))])
function home(){
 const diff=v.M[0]-b.M[0]
 const near=grid.filter(x=>x.gaps.filter(Boolean).length===1).length
 const narrative=idx===1&&c[0]===20&&c[1]===35&&!c[2]?L('Hạ ngưỡng PD từ 25% xuống 20% đưa thêm 391.570 hồ sơ vào hàng đợi. Tỷ lệ xấu giảm trong nhóm tự duyệt, nhưng khối lượng thẩm định tăng 150,02%.','Moving the PD cutoff from 25% to 20% sends 391,570 more cases to review. The auto bad rate falls while review volume grows 150.02%.'):L('Thay đổi so với baseline 25%','Change versus baseline 25%')+' · '+(diff>0?'+':'')+fmt(diff)+' '+L('hồ sơ thẩm định','reviews')+' ('+pct(growth(v))+'). '+L('Số hồ sơ từ chối trực tiếp','Direct declines')+' · '+fmt(v.D[0])+'.'
 return `<article class="hero"><div><small>POLICY RESEARCH &nbsp; / &nbsp; 2007–2017</small><h1>${L('Siết ngưỡng tín dụng, ai sẽ xử lý hồ sơ?','Tighter credit rules. Who handles the queue?')}</h1><p>${narrative}</p>${link(4,L('So sánh phương án','Explore alternatives'))}</div><div class="verdict"><small>${L('TÍNH KHẢ THI CỦA CHÍNH SÁCH','POLICY FEASIBILITY')}</small><strong>${q.feasible} ${L('trên','of')} ${q.unique} ${L('khả thi','feasible')}</strong><p>${fmt(near)} ${L('phương án đạt 3 trong 4 điều kiện.','policies meet 3 of 4 constraints.')}</p><p>${L('Đã đánh giá ','')}${fmt(q.tried)} ${L('cấu hình.','configurations evaluated.')}</p>${pill(q.feasible>0,q.feasible?L('CÓ PHƯƠNG ÁN KHẢ THI','FEASIBLE OPTIONS FOUND'):L('TẠM HOÃN TRIỂN KHAI TOÀN BỘ','FULL ROLLOUT ON HOLD'))}</div></article>`+
 summary(v)+`<div class="pair">${box(L('Kiểm tra giới hạn','Guardrail check'),gates(v)+note(L('Các giới hạn giả định của nghiên cứu, không phải chính sách của VIB.','Research assumptions only. No VIB policy is implied.')))}${box(L('Phân luồng hồ sơ','Routing mix'),bars()+note(L('Mẫu chỉ gồm khoản đã cho vay. EL chỉ tính cho nhóm tự duyệt.','Booked accounts only. EL here covers auto approvals only.'))+link(6))}</div>`+
 box(L('Hành trình kiểm chứng','Review path'),`<div class="actions">${[2,3,4,6,7,8].map(i=>link(i)).join('')}</div>`)
}
const routes=()=>[L('Tự duyệt','Auto'),L('Thẩm định','Review'),L('Từ chối','Decline')]
function bars(){return [b,v].map((x,i)=>`<h3>${i?names()[r.policy]:'Baseline'}</h3><div class="bar">${['A','M','D'].map(k=>`<i title="${pct(x[k][0]/N)}" style="width:${100*x[k][0]/N}%"></i>`).join('')}</div><div class="legend">${['A','M','D'].map((k,j)=>`<span>${routes()[j]} ${pct(x[k][0]/N)}</span>`).join('')}</div>`).join('')}
function config(){return fields(num('a','Auto PD (%)'),num('u','Review PD (%)'),sel('h','DTI ≥ (%)',['Off',30,35,40,45,50],[0,30,35,40,45,50]),sel('f','FICO <',['Off',620,640,660,680,700],[0,620,640,660,680,700]))+note(L('Chỉnh ngưỡng sẽ chuyển sang tùy chỉnh. Hai điều kiện bổ sung đi cùng nhau theo logic HOẶC. Ngưỡng trên luôn cao hơn ngưỡng tự duyệt.','Editing switches to custom. Overlay fields activate together with OR logic. The upper limit must exceed the auto cutoff.'))}
const prefix=()=>r.policy===5?'GRID-':'CR0'+(r.policy+1)
function rules(){return box(L('Thiết lập chính sách','Policy settings'),config()+table(['Rule','Baseline',L('Đang xem','Selected'),L('Phân luồng','Route')],[
 ['CR000','PD ∉ [0,1]','PD ∉ [0,1]','Exception'],['CR001','PD = null','PD = null',routes()[1]],['CR030','Off',c[2]?`PD ≤ ${c[0]}% ∧ (DTI ≥ ${c[2]}% ∨ FICO < ${c[3]})`:'Off',routes()[1]],
 [prefix()+'A','≤ 25%','≤ '+c[0]+'%',routes()[0]],[prefix()+'M','(25%, 35%]',`(${c[0]}%, ${c[1]}%]`,routes()[1]],[prefix()+'D','> 35%','> '+c[1]+'%',routes()[2]]])+note(L('Áp dụng từ trên xuống, dừng tại quy tắc đầu tiên khớp. CR010 và CR020 chưa kích hoạt.','First match wins. CR010 and CR020 are reserved, inactive.'))+link(2))+box(L('Quản lý thay đổi','Change control'),changes())}
function changes(){return table(['Δ','Owner',L('Kiểm soát','Control')],[['25 → 20','Risk','BR1 · BR2'],['DTI / FICO','Policy','BR4'],['PD feed','IT','BR3 · BR5'],['20 → 25','IT','BR6'],['SLA','Operations','BR7']])}
function decide([a,u,h,f],pre){
 if(r.missing)return ['CR001','M',[]]
 if(r.p<0||r.p>100)return ['CR000','X',[]]
 let why=h&&r.p<=a?[r.t>=h?'DTI':'',r.s<f?'FICO':''].filter(Boolean):[]
 if(why.length)return ['CR030','M',why]
 let k=r.p<=a?'A':r.p<=u?'M':'D';return [pre+k,k,[]]
}
function simulator(){
 return box(L('Hồ sơ giả lập','Synthetic case'),fields(num('p','PD (%)'),num('t','DTI (%)'),num('s','FICO'),sel('missing','PD',['Value','NULL']))+`<div class="actions">${btn('18.5% · Overlay','data-demo="1"')}${btn('PD = 20%','data-demo="2"')}${btn('PD = NULL','data-demo="3"')}${btn('PD = 2000%','data-demo="4"')}</div>`+note(L('Chỉ dùng số giả lập. API nhận PD dưới dạng tỷ lệ. Trình duyệt dùng phần trăm. NULL ưu tiên hơn ô PD.','Synthetic inputs only. API uses fractions, browser uses %. NULL overrides the PD field.')))+
 `<div class="pair">${[[cfg.presets[0],'CR01'],[c,prefix()]].map(([cf,pre],i)=>{let [rule,k,why]:any=decide(cf,pre);return box(i?names()[r.policy]:'Baseline',`<h2 id="route${i}">${[...routes(),'Exception']['AMDX'.indexOf(k)]}</h2><code>PD → ${rule==='CR001'||rule==='CR000'?'':(cf[2]?'OVERLAY':'NO_OVERLAY')+' → '+(why.length?'':'BAND → ')}${rule}</code><p>${why.join(' + ')|| (k==='X'?'PD ∉ [0,100]':r.missing?'NULL':`PD ${r.p}% · ${cf[0]} / ${cf[1]}%`)}</p>`)}).join('')}</div>`+box('JSON · POST /simulate',`<pre>${JSON.stringify({policy:r.policy===5?0:r.policy,pd:r.missing?null:r.p/100,dti:r.t,fico:r.s,...(r.policy===5?{custom:c}:{})},null,2)}</pre>`+note(L('Mô phỏng tại trình duyệt. API và SQLite chạy riêng trên máy cá nhân.','Runs in browser. API and SQLite are available separately for local use.')))
}

function compare(arr){
 return table(['Policy','Auto',L('Tỷ lệ xấu','Bad rate'),'Review','Decline','EL','Capture',L('Vi phạm','Breaches')],arr.map(i=>{let x=grid[i];return [policy(i)+' '+x.cfg.join('/'),pct(auto(x)),pct(bad(x.A)),fmt(x.M[0]),fmt(x.D[0]),mn(x.A[3]),pct(x.cap),x.gaps.filter(Boolean).length]}))
}
function backtest(){
 const dims=['purpose','risk_grade','dti_band','fico_band']
 return summary(v)+box(L('5 kịch bản gốc và lựa chọn hiện tại','Five original scenarios and selection'),compare([...new Set([...presets,idx])])+note(L('Chọn mã để áp dụng. Cấu hình gồm PD tự duyệt / trần review / DTI / FICO. 0 là tắt.','Choose an ID to apply. Order is auto PD / review ceiling / DTI / FICO. 0 disables overlay.')))+
 box(L('Độ ổn định theo thời gian','Stability by vintage'),table(['Vintage','Auto','Bad','Rate'],[['2007–2016',...v.early.slice(0,2).map(x=>fmt(x)),pct(bad(v.early))],['2017',...v.late.slice(0,2).map(x=>fmt(x)),pct(bad(v.late))]])+note(L('Khoảng 95% có điều kiện, 2.000 lần lấy mẫu nhị thức','Conditional 95% interval, 2,000 binomial draws')+' · '+v.ci.map(pct).join(' — ')+'. '+L('PD lấy từ kết quả cùng tập. So sánh theo năm chỉ mang tính mô tả.','PD uses same-pool events. This is descriptive, not independent validation.')))+
 box(L('Phân khúc · 5 kịch bản gốc','Segments · five original policies'),presets.includes(idx)?sel('segment',L('Nhóm','Group'),dims)+table(['Group','N','Auto','Bad rate','Review','Auto → out','Out bad'],data.seg.filter(x=>x[0]===presets.indexOf(idx)&&x[1]===dims[r.segment]).map((x:any)=>[x[2],fmt(x[3]),fmt(x[4]),x[4]?pct(x[5]/x[4]):'—',fmt(x[6]),fmt(x[7]),fmt(x[8])])):note(L('Chọn một trong 5 kịch bản gốc để xem phân khúc.','Select an original policy to inspect segments.')))
}
function frontier(){
 let points=grid.map((x,i)=>({i,x:[auto(x),rev(x),x.M[0]*r.time*r.wage/60][r.axis],y:[bad(x.A),x.A[3],x.cap][r.axis]}))
 const X=Math.max(...points.map(o=>o.x))||1,Y=Math.max(...points.map(o=>o.y))
 const efficient=points.filter(o=>!points.some(p=>{let dx=(p.x-o.x)*(r.axis===0?1:-1),dy=(p.y-o.y)*(r.axis===2?1:-1);return dx>=0&&dy>=0&&dx+dy>0}))
 const xx=o=>60+575*o.x/X,yy=o=>243-210*o.y/Y
 const fx=r.axis===2?mn:pct,fy=r.axis===1?mn:pct
 return `<svg viewBox="0 0 675 288" class="curve" role="img" aria-label="Policy frontier">${[0,.25,.5,.75,1].map(t=>`<path d="M60 ${243-t*210} H635" stroke="#dde6e9"/><text x="54" y="${247-t*210}" text-anchor="end">${fy(Y*t)}</text><text x="${60+575*t}" y="268" text-anchor="middle">${fx(X*t)}</text>`).join('')}<polyline points="${efficient.sort((a,b)=>a.x-b.x).map(o=>xx(o)+','+yy(o)).join(' ')}" fill="none" stroke="#0a8378" stroke-width="2"/>${[...points,points[idx]].map(o=>`<circle data-grid="${o.i}" cx="${xx(o)}" cy="${yy(o)}" r="${o.i===idx?7:4}" fill="${o.i===idx?'#f08e27':efficient.includes(o)?'#08776a':'#54799999'}"><title>#${o.i} · ${fx(o.x)} / ${fy(o.y)}</title></circle>`).join('')}</svg>`
}
function optimize(){
 let rows=order.filter(i=>r.view===0||(r.view===1?!grid[i].D[0]:!grid[i].gaps[0]))
 if(r.sort)rows.sort((i,j)=>r.sort===1?grid[j].cap-grid[i].cap:auto(grid[j])-auto(grid[i]))
 return box(L('Tìm phương án','Explore the grid'),config()+fields(sel('pick',L('Chọn mã phân luồng','Select routing ID'),grid.map((x,i)=>'#'+i+' · '+x.cfg.join('/'))),sel('axis','X / Y',['Auto / Bad rate','Review / Auto EL','Labor / Capture']))+frontier()+note(L('Cam là lựa chọn hiện tại. Xanh lá là biên hiệu quả theo hai trục, chưa xét điều kiện khác. Khi các điểm chồng lên nhau, chọn theo mã.','Orange marks the selection. Green marks the two-axis frontier before other limits. Use the ID selector for overlapping points.')))+
 box(L('Không có phương án đạt đủ 4 giới hạn','No policy passes all four limits'),note(L('Gần nhất','Closest')+' '+policy(best)+' · '+fmt(grid[best].D[0])+' '+L('hồ sơ từ chối. Nếu tránh từ chối trực tiếp, xem','declines. For zero direct declines see')+' '+policy(alt)+'.')+fields(sel('view',L('Lọc','Filter'),[L('Tất cả','All'),'Decline = 0','Bad ≤ 16%']),sel('sort',L('Xếp theo','Sort by'),[L('Ít vi phạm','Fewest breaches'),'Capture ↓','Auto ↓']))+compare(rows.slice(0,8))+note(L('8 kết quả đầu. Xếp theo số vi phạm rồi tổng khoảng vượt, tính theo điểm phần trăm. Các cấu hình tương đương chỉ được gộp trên mẫu lịch sử.','First eight. Default order uses breach count then sum of gaps in percentage points. Equivalent routes are pooled only on historical data.')))+box('#'+idx,gates(v))
}
function econ(x,d=r.decl){
 const s=1-d/100,e=x.A[2]+s*x.M[2],loss=(x.A[3]+s*x.M[3])*r.lgd/100,cost=x.M[0]*r.time/60*r.wage
 return [x.A[0]+s*x.M[0],e,loss,cost,e*(r.margin-r.fund-r.other)/100-loss-cost]
}
function impact(){
 const a=v.out,ad=0 /* upper >= 25%, so no baseline auto can move directly to decline */
 return box(L('Chuyển luồng so với baseline','Migration from baseline'),table(['From → To',...routes()],[[routes()[0],fmt(b.A[0]-a[0]),fmt(a[0]-ad),fmt(ad)],[routes()[1],fmt(v.into[0]),fmt(v.M[0]-a[0]+ad),fmt(v.D[0]-ad)],[routes()[2],0,0,0]])+cards([L('Rời tự duyệt','Left auto'),fmt(a[0])],['Good / Bad',fmt(a[0]-a[1])+' / '+fmt(a[1])],['EAD',mn(a[2])],['EL',mn(a[3])]))+
 box(L('Đóng góp kinh tế giả định','Illustrative contribution'),fields(num('decl',L('Từ chối sau review %','Review decline %')),num('margin',L('Lợi suất %','Yield %')),num('fund',L('Vốn %','Funding %')),num('other',L('Khác %','Other %')),num('wage',L('Chi phí / giờ','Cost / hour')),num('lgd','LGD × %'),num('time',L('Phút / hồ sơ','Minutes / case')))+
 `<div class="actions">${[L('Thận trọng','Low'),'Base',L('Tích cực','High')].map((x,i)=>btn(x,'data-econ="'+i+'"')).join('')}</div>`+
 table(['Policy','Final auto + review','EAD','EL',L('Nhân công','Labor'),L('Đóng góp','Contribution')],[[b,r.decl,'Baseline'],...[...new Set([r.decl,20,30,40])].map(z=>[v,z,'#'+idx])].map(([x,d,k]:any)=>[k+' · '+d+'%',...econ(x,d).map((n,i)=>i?mn(n):fmt(n))]))+note(L('Giả định duyệt ngẫu nhiên phần còn lại của nhóm review. Đóng góp = EAD sau review × (lợi suất − vốn − khác) − EL sau review − nhân công. Cùng kỳ giả định, đơn vị dữ liệu gốc. Không phải lợi nhuận đã ghi nhận.','Remaining reviews pass at random. Contribution = final EAD × (yield − funding − other) − final EL − labor. Same hypothetical period in source units. No realized profit is measured.')))
}
const shockIds=['base','volume-surge','staff-shortage','slower-review','missing-pd','combined','holiday-d7']
const queueFilename=()=>`queue-p${idx}-${shockIds[r.shock]}-${r.roll}pct-${r.days}d-staff${r.staff}-vol${r.vol}-h${r.hours}-util${r.util}-min${r.time}-open${r.opening}-sla${r.sla}.csv`
const shocks=()=>en?['Normal','Volume +30%','Staff −20%','Time +50%','5% missing PD','Combined','Holiday D7']:['Bình thường','Hồ sơ +30%','Nhân sự −20%','Thời gian +50%','5% thiếu PD','Kết hợp','Nghỉ ngày 7']
function queue(mode=r.shock,roll=r.roll,staff=r.staff){
 const rate=rev(b)+(rev(v)-rev(b))*roll/100,log=[],fifo=[[0,r.opening]]
 for(let t=1;t<=r.days;t++){
 let hot=t>=5&&t<=14,on=k=>hot&&(mode===k||mode===5)
 let inc=Math.round(r.vol*(on(1)?1.3:1)*(on(4)?.05+.95*rate:rate))
 let cap=mode===6&&t===7?0:Math.floor(Math.floor(staff*(on(2)?.8:1))*r.hours*60*r.util/100/(r.time*(on(3)?1.5:1)))
 fifo.push([t,inc]);let left=cap
 while(fifo.length&&left>=fifo[0][1])left-=fifo.shift()[1]
 if(fifo.length){fifo[0][1]-=left;left=0}
 log.push([t,inc,cap,cap-left,fifo.reduce((s,y)=>s+y[1],0),fifo.reduce((s,y)=>s+(t-y[0]+1>=r.sla?y[1]:0),0)])
 }
 return log
}
const peak=(log,k)=>Math.max(...log.map(x=>x[k]))
function minimumDailyStaff(){
 // Capacity is nondecreasing with headcount under each scenario. Search the
 // same modeled staffing range as the input, using the same daily FIFO.
 let [low,high]=bounds.staff
 const clears=staff=>queue(r.shock,r.roll,staff).every(row=>row[4]===0)
 if(!clears(high))return null
 while(low<high){
  const mid=Math.floor((low+high)/2)
  if(clears(mid))high=mid
  else low=mid+1
 }
 return low
}
function opsFields(){return fields(num('vol',L('Hồ sơ / ngày','Cases / day')),num('staff',L('Nhân viên','Staff')),num('hours',L('Giờ / ngày','Hours / day')),num('util',L('Hữu ích %','Utilization %')),num('time',L('Phút / hồ sơ','Minutes / case')),num('opening',L('Tồn đầu kỳ','Opening queue')),num('sla',L('SLA · ngày','SLA · days')),sel('days',L('Số ngày','Days'),[30,60,90],[30,60,90]),sel('shock',L('Cú sốc','Stress'),shocks()),num('roll','Rollout %'))}
function operations(){
 let log=queue(),max=Math.max(1,peak(log,4)),last=log.at(-1)
 let head=['Day','In','Capacity','Done','Backlog','SLA']
 const minStaff=minimumDailyStaff(),closureWithArrivals=r.shock===6&&log[6][1]>0
 const staffLabel=minStaff!==null?fmt(minStaff)
  :closureWithArrivals?L('Không khả thi','Not achievable'):L('Ngoài khoảng mô phỏng','Outside modeled range')
 const staffNote=minStaff!==null?L('Theo thiết lập đang chọn','Under selected settings')
  :closureWithArrivals?L('Ngày 7 không thẩm định','No reviews on day 7'):L('Tối đa 5.000 người','Limit: 5,000 staff')
 return box(L('Năng lực thẩm định','Review capacity'),opsFields()+cards([L('Nhân sự tối thiểu để không tồn cuối ngày','Min staff for zero daily backlog'),'<span id="min-daily-staff">'+staffLabel+'</span>',staffNote],['In / day',fmt(log[0][1])],['Capacity',fmt(log[0][2])],['Backlog · D'+r.days,fmt(last[4])])+note(L('Đây là kết quả mô phỏng theo công suất và cú sốc đã chọn, không phải đề xuất tuyển người.','This is a simulation under the selected capacity and stress assumptions, not a hiring recommendation.')))+
 box(L('Tồn cuối ngày · cam là số quá hạn','Closing backlog · orange shows overdue cases'),`<div class="hist">${log.map(([t,,,,bal,late])=>`<i title="D${t} · ${bal} / ${late}" style="height:${bal*100/max}%"><b style="height:${late*100/(bal||1)}%"></b></i>`).join('')}</div>`+note('D1 — D'+r.days+' · '+(peak(log,4)?L('Đỉnh','Peak')+' '+fmt(peak(log,4)):L('Không có hồ sơ tồn cuối ngày trong kỳ.','All daily queues cleared within the day.'))+' · FIFO · '+L('Số còn lại cuối ngày thứ SLA trở đi được tính quá hạn. Cú sốc từ ngày 5 đến 14, trừ ngày nghỉ.','Outstanding at close of SLA day counts as overdue. Stress runs D5–14 except the holiday.'))+btn('CSV ↓','id="csv"')+'<details><summary>'+L('Nhật ký ngày','Daily ledger')+'</summary>'+table(head,log)+'</details>')+
 box(L('So sánh cú sốc','Stress comparison'),table(['Stress','Peak','End',L('Quá hạn tối đa','Peak overdue'),L('Ngày hết tồn','Queue cleared')],shocks().map((s,i)=>{let x=queue(i);return [s,fmt(peak(x,4)),fmt(x.at(-1)[4]),fmt(peak(x,5)),!peak(x,4)?L('Không tồn','No backlog'):x.find(y=>y[0]>(i===6?7:14)&&!y[4])?.[0]||L('Còn tồn cuối kỳ','Still pending')]})))
}

function rollout(){
 const mix=z=>{
 const t=z/100,blend=(x,y)=>x+(y-x)*t
 const rate=blend(b.A[1],v.A[1])/blend(b.A[0],v.A[0]),drop=(auto(b)-auto(v))*t,work=growth(v)*t,el=red(v)*t
 const log=queue(r.shock,z),fault=[4,5].includes(r.shock),sla=peak(log,5)
 let ok=rate<=.16&&drop<=.15&&work<=.5&&el>=.1
 return [rate,drop,work,el,sla,z===0?'SHADOW':fault||sla?'ROLLBACK':ok?'GO':'HOLD']
 }
 const possible=Array.from({length:101},(_,k)=>k).filter(k=>mix(k)[5]==='GO')
 return box(L('Triển khai ngẫu nhiên · mô phỏng','Random allocation · rehearsal'),fields(num('roll','Rollout %'),sel('shock',L('Cú sốc','Stress'),shocks()))+note(L('Giữ cơ cấu hồ sơ. Đánh giá 101 tỷ lệ từ 0 đến 100% theo giới hạn toàn danh mục và năng lực đã chọn tại Vận hành.','Fixed mix. All 101 whole percentages tested on blended guardrails and current operations settings.'))+
 table(['Rollout','Bad','Auto ↓','Review Δ','EL ↓',L('Quá hạn tối đa','Peak overdue'),'Gate'],[...new Set([0,5,10,25,50,100,r.roll])].sort((x,y)=>x-y).map(k=>{let [a,u,m,e,s,t]:any=mix(k);return [k+'%',pct(a),pct(u),pct(m),pct(e),fmt(s),pill(t==='GO',t)]}))+note((possible.length?L('Tỷ lệ đủ điều kiện · ','Eligible rollout shares · ')+possible.map(k=>k+'%').join(', '):L('Không tỷ lệ triển khai nào từ 1% đến 100% đạt đủ điều kiện.','No rollout share from 1% to 100% meets all conditions.'))+' '+L('SHADOW chỉ theo dõi. HOLD là tạm hoãn vì chưa đạt giới hạn. ROLLBACK là đề xuất quay lại chính sách cũ khi mô phỏng lỗi dữ liệu hoặc trễ SLA.','SHADOW means observe only. HOLD means a policy limit was missed. ROLLBACK recommends the previous policy after a simulated feed fault or overdue queue.'))+link(6))+
 box(L('Giám sát sau thay đổi','Monitoring plan'),table(['Window','Owner',L('Theo dõi','Monitor')],[['D1–7','IT','PD null · exceptions · route Δ'],['D8–30','Operations','SLA · backlog · override Δ'],[L('Đủ kỳ','Matured'),'Risk','Bad rate · capture · EL']])+note(L('Sự cố giả lập đã chạy riêng qua API. 100 hồ sơ PD 22%, 5 hồ sơ mất PD ở bản thử. Phục hồi baseline và đối chiếu 100 quyết định.','Separate API rehearsal. 100 examples at 22% PD, five nulls during the test. Baseline restored and all 100 decisions compared.'))+link(8,'BR6 · RECOVERY'))
}
function evidence(){
 const rows=tests.filter(x=>!r.filter||x[0]==='BR'+r.filter)
 return cards([L('Kiểm tra kỹ thuật đạt','Technical checks passed'),tests.filter(x=>x[5]==='PASS').length+'/'+tests.length],['SIT',tests.filter(x=>x[1].startsWith('SIT')).length],['BR','7'],['UTC',tests[0][6].slice(0,10)])+box(L('Bằng chứng thực thi','Execution log'),sel('filter','BR',[L('Tất cả','All'),'BR1 · UAT','BR2 · PD','BR3 · Schema','BR4 · Overlay','BR5 · SIT','BR6 · Recovery','BR7 · Queue'])+note(L('A tự duyệt · M thẩm định · D từ chối · X ngoại lệ. 422 là lỗi đầu vào dự kiến. Kết quả kỹ thuật không cấp quyền triển khai.','A auto · M review · D decline · X exception. 422 is expected for invalid payloads. Passing tests does not authorize release.'))+table(['BR','ID','Input','Expected','Actual','Test'],rows.map(x=>[x[0],x[1],...x.slice(2,5).map(t=>'<code>'+t+'</code>'),pill(x[5]==='PASS',x[5])])))
}
const repo='https://github.com/susayold/risk-system-rule-implementation'
function docs(){
 return box(L('Hồ sơ triển khai','Delivery pack'),note(L('Tài liệu tiếng Anh, số liệu mặc định cố định tại lúc chạy. CSV tại Vận hành dùng thiết lập hiện tại.','English files reflect the frozen run. The operations CSV uses current controls.'))+`<div class="downloads">${['Policy.pdf','Policy.xlsx','grid.csv','reconcile.csv','segments.csv','months.csv','economics.csv','queue.csv','tests.csv','trace.csv','audit.json','schema.json','study.json','manifest.json'].map(x=>`<a href="./public/${x}?v=${tests[0][6].slice(0,19)}" download>${x} ↓</a>`).join('')}<a href="${repo}/blob/main/GUIDE.md">BRD · FSD · RCA ↗</a><a href="${repo}">GitHub ↗</a></div>`)+box(L('Phạm vi dữ liệu','Data scope'),cards(['Source',fmt(q.rows)],['Matured',fmt(N)],['Excluded',fmt(q.excluded)],['DTI ≥ 100',fmt(q.extreme)])+note(L('Nguồn là bản dữ liệu đóng băng của dự án. 10 mức PD ánh xạ từ tỷ lệ xấu theo nhóm điểm trên chính mẫu. Không biết kết quả của người bị từ chối. Giữ DTI cực trị theo quy ước gốc. Đây là nghiên cứu cá nhân, không phải hệ thống phê duyệt hay dữ liệu VIB.','Frozen project input. Ten PD values use observed same-pool decile rates. Rejected outcomes are unavailable. Extreme DTI retained as supplied. Personal study, no VIB data or lending authority.'))+`<code>SHA256 · ${q.sha256}</code>`)
}
function read(){
 const u=new URLSearchParams(location.search);r={...defaults}
 for(const k in bounds)if(u.has(k)){const x=Number(u.get(k)),[l,h]=bounds[k];if(x>=l&&x<=h&&(Number.isInteger(x)||['p','t','s'].includes(k)))r[k]=x}
 if(![30,60,90].includes(r.days))r.days=30
 en=u.get('lang')==='en';r.lang=en?'en':'vi'
 if(r.policy<5)[r.a,r.u,r.h,r.f]=cfg.presets[r.policy]
 if(!Object.hasOwn(lookup,[r.a,r.u,r.h,r.f].join(',')))Object.assign(r,{a:20,u:35,h:0,f:0})
 c=[r.a,r.u,r.h,r.f];idx=lookup[c.join(',')];v=grid[idx];r.pick=idx
 page=Math.max(0,ids.indexOf(location.hash.slice(1)))
}
function url(){let p=new URLSearchParams;for(const k in defaults)if(r[k]!==defaults[k]&&(!['a','u','h','f'].includes(k)||r.policy===5))p.set(k,r[k]);return location.pathname+(p.size?'?'+p:'')+'#'+ids[page]}
function render(){
 read();history.replaceState(null,'',url())
 let titles=title();document.documentElement.lang=r.lang;document.title=titles[page]+' · Credit Policy Lab | Nguyễn Phạm Khôi Nguyên'
 document.querySelector('#app').innerHTML=`<aside><div class="brand"><b>CP</b><div>Credit Policy<small>IMPLEMENTATION LAB</small></div></div><nav>${titles.map((t,i)=>`<a ${i===page?'aria-current="page"':''} href="${location.search}#${ids[i]}"><small>0${i}</small> ${t}</a>`).join('')}</nav><footer>Nguyễn Phạm Khôi Nguyên<br>Credit Risk System &amp; Policy</footer></aside>
 <main><header><div><small>RISK SYSTEMS &nbsp; / &nbsp; LAB 04</small><h2>${titles[page]}</h2></div><div class="actions"><a class="portfolio-home" href="https://susayold.github.io/financial-risk-analytics-portfolio/?lang=${r.lang}#studies">Portfolio ↗</a><a href="${repo}">GitHub ↗</a>${btn(L('Đặt lại','Reset'),'id="reset"')}${btn(L('Sao chép link','Copy link'),'id="copy"')}${btn(en?'VI':'EN','id="lang"')}</div></header>
 <div class="context">${sel('policy',L('Chính sách','Policy'),names())}<div><small>PD · DTI · FICO</small><b>#${idx} &nbsp; ${c.join(' / ')}</b></div><div><small>${L('Đề xuất triển khai','Policy recommendation')}</small>${pill(!v.gaps.some(Boolean),v.gaps.some(Boolean)?L('Tạm hoãn','On hold'):L('Đạt 4 điều kiện','All 4 limits met'))}</div></div>
 ${[home,rules,simulator,backtest,optimize,impact,operations,rollout,evidence,docs][page]()}
 <p class="end">v2.0 · ${fmt(N)} ${L('hồ sơ lịch sử · M = triệu · dữ liệu nghiên cứu','booked accounts · M = million · research only')} · Nguyễn Phạm Khôi Nguyên</p></main>`
 const active=document.querySelector<HTMLElement>('nav [aria-current]');active.parentElement.scrollLeft=active.offsetLeft-70
}
function update(){history.pushState(null,'',url());render()}
document.addEventListener('change',(e:any)=>{
 const el=e.target,k=el.id
 if(k==='pick'){const i=+el.value;r.policy=presets.includes(i)?presets.indexOf(i):5;[r.a,r.u,r.h,r.f]=grid[i].cfg;update();return}
 if(!(k in bounds))return
 if(!el.checkValidity()||el.value===''){el.value=r[k];return}
 r[k]=Number(el.value)
 if(['a','u','h','f'].includes(k)){
 r.policy=5
 if(r.u<=r.a){if(k==='u')r.a=r.u-1;else r.u=r.a+1}
 if(['h','f'].includes(k)){
 if(!r[k])r.f=r.h=0
 else {r.h ||=35;r.f ||=660}
 }}
 update();document.getElementById(k)?.focus({preventScroll:true})
})
document.addEventListener('click',async(e:any)=>{
 const el=e.target.closest('button,[data-grid]')
 if(!el)return
 const {grid:i,demo,econ:j}=el.dataset
 if(el.id==='lang')r.lang=en?'vi':'en'
 else if(el.id==='reset')r={...defaults,lang:r.lang}
 else if(el.id==='copy'){try{await navigator.clipboard.writeText(location.href);el.innerText='✓'}catch{prompt('URL',location.href)}return}
 else if(el.id==='csv'){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['Day,Incoming,Capacity,Done,Backlog,Overdue\n'+queue().join('\n')],{type:'text/csv'}));a.download=queueFilename();a.click();return
 }else if(i!==undefined){r.policy=presets.includes(+i)?presets.indexOf(+i):5;[r.a,r.u,r.h,r.f]=grid[i].cfg}
 else if(demo){Object.assign(r,{policy:demo==='1'?3:1,p:demo==='1'?18.5:demo==='4'?2000:20,t:38,s:645,missing:+(demo==='3')})}
 else if(j!==undefined){[r.margin,r.fund,r.lgd,r.decl]=[[10,6,125,40],[14,5,100,30],[16,4,80,20]][j]}
 else return
 update()
})
window.onpopstate=()=>{render();window.scrollTo(0,0)}
window.onhashchange=()=>{render();window.scrollTo(0,0)}
render()

