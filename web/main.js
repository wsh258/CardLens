import {ico,plastic} from './icons.js?v=20261213-3'
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)]
const view=$('#view'), modal=$('#sheet')
const esc=v=>String(v??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]))
const href=(url,title)=>`<a class="external" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(title)} ${ico('up',14)}</a>`
let zh=localStorage.getItem('cl-language')==='zh', dark=localStorage.getItem('cl-theme')==='dark'
const t=(a,b)=>zh?b:a, lang=pair=>pair[+zh], unknown=()=>t('Unknown','未知 Unknown')
let data,cards,quote,seq=0,answer,question='',busy=false,sort='net',filter='',search='',page,compareList=['jupiter','bybit','plasma']
const initial={amount:'12000',currency:'JPY',source:'USD',scene:'japan',cards:[],funding:'balance',monthly:'500',previous:'0',rewards:false,welcome:false,new:false,tier:'standard',chain:'Solana',infini_confirm:false,mcc:''}
let q={...initial}
const paths={home:['Home','首页'],compare:['Compare cards','卡片对比'],calculator:['Calculator','计算器'],rewards:['Rewards','福利'],reports:['Community','实测社区'],method:['Methodology','计算方法'],about:['About','关于'],advisor:['AI advisor','AI 顾问']}
const scenes={japan:['Japan','日本消费','JPY','12000','plane'],ai:['AI subscriptions','AI 订阅','USD','20','spark'],daily:['Daily spend','人民币日常','CNY','500','card'],uk:['UK','英国消费','GBP','80','globe'],travel:['Europe','欧洲旅行','EUR','250','plane'],shop:['Shopping','跨境电商','HKD','800','bag'],games:['Gaming','游戏消费','USD','60','game'],other:['Other','其他','USD','100','card']}
const fieldNames={
 issuer:['Issuer','发行方'],region:['Availability','申请地区'],kyc:['Identity checks','身份核验'],virtual:['Virtual card','虚拟开卡费'],physical:['Physical card','实体开卡费'],delivery:['Shipping','邮费'],monthly:['Monthly fee','月费'],annual:['Annual fee','年费'],lock:['Tier / lockup','等级及锁仓'],network:['Network','卡组织'],settlement:['Settlement','结算币种'],assets:['Funding assets','支持资产'],chains:['Deposit networks','充值网络'],deposit:['Deposit fee','充值费'],withdrawal:['Withdrawal fee','提现费'],gas:['Network cost','链费'],conversion:['Conversion','资产兑换'],purchase:['Purchase fee','消费费'],foreign:['Cross-border fee','跨境费'],fx:['FX fee','外汇费'],small:['Small payment','小额费'],reward:['Top reward rate','最高返还率'],cap:['Reward limits','返还上限'],eligibility:['Conditions','返还条件'],exclusions:['Exclusions','排除项'],welcome:['Welcome offer','新用户福利'],referral:['Referral','邀请奖励'],limit:['Limits','限额'],apple:['Apple Pay','Apple Pay'],google:['Google Pay','Google Pay'],paypal:['PayPal','PayPal'],effective:['Effective date','生效日']}
const reasons={fx:['Exact FX quote needed','缺实际外汇报价'],conflict:['Conflicting issuer terms','官方条款冲突'],schedule:['Incomplete fee schedule','费表不完整'],membership:['Membership cost unknown','会员费未知'],opening:['Opening cost varies','开卡费待核'],reward:['Rewards unverified','返还条件待核'],route:['Unverified funding route','充值路线待核'],gas:['Enter network cost','请填写链费'],minimum:['Below minimum deposit','低于最低充值额'],limit:['Check spending limit','请核对消费限额'],age:['Schedule needs review','费表待更新'],stale:['Outdated FX data','汇率已过期'],override:['Using your all-in FX quote','采用手填的含费报价'],noncash:['Reward valued at face value','非现金奖励按面值估算'],custom:['Using your funding quote','使用手填充值报价'],confirmed:['Using Infini personal pricing','按 Infini 个人定价页计算'],mcc:['Excluded merchant category','不计返现的商户类别'],allocated:['Annual fee allocated by spend','已按月消费分摊年费'],credit:['One-time spending credit','一次性消费抵扣'],noWelcome:['No confirmed welcome credit applied','未计入未经确认的开卡优惠']}
const parts={base:['Reference value','基准金额'],fx:['Foreign exchange','外汇成本'],purchase:['Purchase fee','消费费'],small:['Small payment','小额费'],deposit:['Top-up','充值费'],conversion:['Asset conversion','资产兑换'],gas:['Network','链费'],membership:['Membership share','会员分摊'],opening:['Card activation','开卡成本']}
const opts=(entries,val)=>Object.entries(entries).map(([k,label])=>`<option value="${esc(k)}" ${k===val?'selected':''}>${esc(label)}</option>`).join('')
const currencies=v=>opts(Object.fromEntries(data.currencies.map(x=>[x,x])),v)
const money=(v,cc=q.source)=>v==null?unknown():new Intl.NumberFormat('en-US',{style:'currency',currency:cc,minimumFractionDigits:2,maximumFractionDigits:Number(v)!==0&&Math.abs(Number(v))<.01?8:2}).format(v)
const pct=v=>v==null?unknown():Number(v).toLocaleString('en-US',{maximumFractionDigits:4})+'%'
const button=(label,action,style='line',svg='')=>`<button type="button" class="${style}" data-act="${action}">${svg?ico(svg):''}${label}</button>`
const nav=k=>`<a href="#${k}" class="${page===k?'active':''}">${lang(paths[k])}</a>`
const name=k=>cards[k].name+' · '+cards[k].edition
const brand=()=>`<a href="#home" class="brand"><img alt="" src="/assets/lens.svg" width="34" height="34">CardLens</a>`
const linkList=urls=>`<div class="links">${urls.map((url,i)=>href(url,(i+1)+' · '+new URL(url).host.replace(/^www\./,''))).join('')}</div>`
const status=()=>`<div class="source"><i class="dot ${data.fx.mode==='daily'&&!data.fx.stale?'':'warn'}"></i>${t('FX reference','参考汇率')} · ${data.fx.date} ${data.fx.mode==='daily'?'':t('· cached','· 缓存')} ${data.fx.stale?t('· stale','· 已过期'):''}</div>`
function frame(){
 document.documentElement.lang=zh?'zh-CN':'en'
 document.documentElement.dataset.theme=dark?'dark':'light'
 $('header').innerHTML=`<div class="wrap top">${brand()}<nav>${['home','compare','calculator','rewards','reports','method','about'].map(nav).join('')}</nav><div class="actions">${button(t('中文','EN'),'lang','quiet','globe')}<button class="quiet" aria-label="${t('Toggle theme','切换主题')}" data-act="theme">${ico(dark?'sun':'moon')}</button><a class="advisorLink" href="#advisor">${ico('spark')}${lang(paths.advisor)}</a><button class="quiet menu" aria-label="Menu" data-act="menu">${ico('menu')}</button></div></div>`
 $('footer').innerHTML=`<div class="wrap foot">${brand()}<div>${nav('method')}${nav('about')}${href('https://github.com/wsh258/CardLens','GitHub')}${button(t('Feedback','反馈'),'feedback','quiet')}</div></div><div class="wrap legal">${t('Estimates only. Eligibility, merchant acceptance and settlement rates vary. No transactions are processed here.','仅供费用估算，不保证申请资格、支付成功或实际结算金额。本站不处理交易。')}</div>`
}
let toastId
function toast(msg){$('#toast').textContent=msg;clearTimeout(toastId);toastId=setTimeout(()=>$('#toast').textContent='',3600)}
async function api(path,payload){
 const res=await fetch('/api/'+path,payload?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}:{})
 if(!res.ok)throw Error(({422:t('Check your inputs and remove private information.','请检查输入并移除个人隐私信息。'),429:t('Please wait a minute before retrying.','请稍候一分钟再试。'),409:t('Already received.','该记录已收到。'),503:t('Historical reference unavailable. Please retry.','历史汇率暂不可用，请重试。')})[res.status]||t('Unable to load. Please try again.','加载失败，请重试。'))
 return res.json()
}
function field(c,k){
 const v=c[k]
 if(k==='fx'&&c.fxRange)return c.fxRange.join('–')+'%'
 if(k==='fx'&&c.fxApprox)return '≈ '+c.fxApprox+'%'
 if(k==='virtual'&&c.virtualRange)return c.virtualRange
 if(k==='virtual'&&c.activation)return money(c.activation,'USD')+t(' activation',' 激活')
 if(v==null)return `<span class="unknown">${unknown()}</span>`
 if(typeof v==='boolean')return v?t('Yes','支持'):t('No','不支持')
 if(['fx','purchase','reward'].includes(k))return pct(v)
 if(['virtual','physical','delivery','annual','monthly'].includes(k))return money(v,c.settlement||'USD')
 return esc(v)
}
function hero(){return `<section class="hero"><div>${status()}<h1>${t('Which card costs less?','刷哪张卡更省钱？')}</h1><p>${t('Know the real cost of every swipe. Compare fees, FX and rewards in one place.','算清每笔消费的真实成本，同时比较手续费、汇率和返还。')}</p></div><div class="art" aria-hidden="true"><div>${plastic('pulsar',true)}</div><div>${plastic('jupiter',true)}</div></div></section>`}
const heading=(title,sub='')=>`<section class="heading"><h1>${title}</h1><p>${sub}</p></section>`
function num(k,label,attr=''){
 return `<label>${label}<input type="number" inputmode="decimal" step="any" min="0" max="100000000" name="${k}" value="${esc(q[k])}" ${attr}></label>`
}
function check(k,label){return `<label class="ck"><input name="${k}" type="checkbox" ${q[k]?'checked':''}>${label}</label>`}
function builder(full=false){
 return `<form id="calc" class="panel builder"><div class="pills">${Object.entries(scenes).slice(0,7).map(([key,s])=>button(lang(s),'scene-'+key,'pill '+(q.scene===key?'selected':''),s[4])).join('')}</div>
 <div class="core"><label>${t('Purchase amount','消费金额')}<span class="joined"><input id="amount" name="amount" required min="0.00000001" max="100000000" type="number" step="any" inputmode="decimal" value="${esc(q.amount)}"><select aria-label="${t('Purchase currency','消费币种')}" name="currency">${currencies(q.currency)}</select></span></label>
 <label>${t('Show costs in','资金计价币种')}<select name="source">${currencies(q.source)}</select></label>
 <label>${t('Funding method','资金来源')}<select name="funding">${opts({balance:t('Existing balance','已充值的结算余额'),USDC:'USDC',USDT:'USDT',quoted:t('Custom quote','自定义充值报价')},q.funding)}</select></label>
 <button class="primary" type="submit">${t('Compare costs','比较成本')} ${ico('arrow',20)}</button></div>
 <div id="fund"></div><div class="toggles">${check('rewards',t('Include eligible rewards','计算合格返还'))}${button((q.cards.length?String(q.cards.length):t('All','全部'))+t(' cards','张卡'),'pick','quiet','card')}<button type="button" data-act="more" class="quiet">${ico('filter')} ${t('More options','更多选项')} ${ico('down',14)}</button>${button(t('Reset','重置'),'reset','quiet reset')}</div>
 <section id="advanced" ${full?'':'hidden'}><div class="grid3">
 ${num('monthly',t('Expected monthly spend · USD','预计月消费 · 美元'),'required')}
 ${num('previous',t('Already spent this month · USD','本月已消费 · 美元'),'required')}
 <label>${t('KAST plan · paid annually','KAST 等级 · 年付')}<select name="tier">${opts({standard:'Standard',premium:'Premium · $1,000',private:'Private · $10,000'},q.tier)}</select></label>
 <label>${t('Merchant category · optional','商户 MCC · 选填')}<input name="mcc" value="${esc(q.mcc)}" placeholder="MCC" pattern="[0-9]{4}" maxlength="4"></label>
 ${q.cards.length===1?num('quote_fx',t('Your all-in FX fee (%)','实际含费外汇报价 (%)'),'max="100" placeholder="%"'):''}
 </div><div class="toggles">${check('new',t('First virtual card cost','计入首张虚拟卡成本'))}${check('welcome',t('Apply first-card credit','计入首卡抵扣'))}${check('infini_confirm',t('Use Infini personal pricing despite conflicting terms','已核实适用 Infini 个人定价页'))}</div>
 <p class="hint">${t('Monthly inputs are in USD per card. Select one card to override FX with an all-in quote. First-card credit requires activation. Reward mode assumes qualifying purchases and excludes unverified rewards.','月消费以单卡美元等值计算。只选一张卡可输入实际含费外汇报价。首卡抵扣需同时计入开卡成本。返还模式假设交易合格并排除条款未核实项。')}</p></section>
 <p id="issue" class="error" role="alert"></p></form><section id="results" aria-live="polite"></section>`
}
function funding(){
 const method=$('[name=funding]').value
 const chain=['USDC','USDT'].includes(method)
 if(chain)$('[name=source]').value='USD'
 $('[name=source]').disabled=chain
 $('#fund').innerHTML=method==='balance'?'':`<div class="grid3">${chain?`<label>${t('Network','区块链')}<select name="chain">${opts(Object.fromEntries(['Solana','Ethereum','Base','Arbitrum','Tron','Polygon'].map(x=>[x,x])),q.chain)}</select></label>`:num('topup_pct',t('Top-up fee (%)','充值费 (%)'),'required')+num('conversion_pct',t('Conversion (%)','兑换费用 (%)'),'required')}${num('gas',t('Actual network cost per spend','本次分摊的实际链费'),'required placeholder="0.00"')}</div><p class="hint">${t('Enter the actual fee in your display currency. USDC and USDT are entered in USD equivalent, excluding any peg movement. A custom quote replaces the funding schedule for all selected cards.','请按计价币种填写实际链费。USDC 与 USDT 以美元等值输入，未计脱锚波动。自定义充值报价替代所有选中卡片的充值规则。')}</p>`
}
function readForm(){
 if(!$('#calc'))return
 const f=new FormData($('#calc')), o={...initial,cards:q.cards,scene:q.scene}
 for(const [k,v] of f){if(v!=='')o[k]=v}
 for(const k of ['rewards','new','welcome','infini_confirm'])o[k]=f.has(k)
 q=o
}

function fxLabel(r){
 const settlement=cards[r.id].settlement
 if(!settlement)return unknown()
 if(settlement===q.currency)return t('Same currency','同币种')+' · '+settlement
 const rate=r.flags.includes('override')?q.quote_fx:cards[r.id].fx
 return q.currency+' → '+settlement+' · '+t('FX ','外汇 ')+pct(rate)
}
function cardTitle(key,r){
 const c=cards[key]
 return `<div class="cardTitle">${plastic(key)}<div><b>${c.name}</b><small>${c.edition}${key==='kast'&&q.tier!=='standard'?' → '+q.tier:''}</small>${r?`<small class="fxBasis">${fxLabel(r)}</small>`:''}</div></div>`
}
function resultTable(rows,compact=false){
 const ranked=rows.filter(r=>r.rank)
 return `<div class="panel table"><div class="tr head"><span>${t('Card & plan','卡片与等级')}</span><span>${t('FX cost','外汇成本')}</span><span>${t('Rewards','返还')}</span><span>${t('Net rate','综合费率')}</span><span>${t('Net cost','净成本')} · ${q.source}</span><span></span></div>${ranked.map(r=>`<button data-act="row-${r.id}" class="tr row ${r.rank===1?'topPick':''}"><span class="id"><span class="rank">${r.rank}</span>${cardTitle(r.id,r)}${r.rank===1?`<span class="badge">${t('Lowest','最低')}</span>`:''}</span><span>${money(r.parts.fx)}</span><span>${q.rewards?money(r.cashback):'—'}</span><span class="${Number(r.pct)<=0?'good':''}">${pct(r.pct)}</span><span class="net">${money(r.net)}</span>${ico('arrow',17)}</button>`).join('')||`<p class="empty">${t('No complete quote. Check missing terms below or adjust your assumptions.','没有可完整估算的卡片。请查看下方缺失条款，或调整选项。')}</p>`}</div>`
}
function drawResults(){
 if(!$('#results')||!quote)return
 const unranked=quote.rows.filter(r=>!r.rank)
 let ranked=quote.rows.filter(r=>r.rank)
 const sorters={net:t('Net cost','净成本'),virtual:t('Opening fee','开卡费'),purchase:t('Spend fee','消费费'),fx:t('FX cost','外汇损耗'),reward:t('Reward rate','返还率'),kyc:t('ID checks','申请门槛')}
 function value(r){
    let c=cards[r.id]
    if(sort==='net')return r.rank
    if(sort==='fx')return Number(r.parts.fx)
    if(sort==='kyc')return c.kyc||'zzzz'
    if(sort==='virtual')return Number(c.virtual??c.activation??Infinity)
    if(sort==='reward')return c.reward==null?Infinity:-Number(c.reward)
    return Number(c[sort]??Infinity)
 }
 ranked.sort((a,b)=>sort==='kyc'?value(a).localeCompare(value(b)):value(a)-value(b))
 const first=quote.rows[0]
 $('#results').innerHTML=`<div class="sectionTitle"><h2>${t('Cost comparison','费用比较')} <em>${ranked.length} / ${quote.rows.length}</em></h2><div>${button(t('Share','分享'),'share','quiet','link')}<select aria-label="Sort" id="sort">${opts(sorters,sort)}</select></div></div>
 <div class="caption">${t('Reference','市场参考')} · ${q.amount} ${q.currency} = ${money(first.parts.base)} ${q.source} · ${q.funding==='balance'?t('Balances already funded','已备齐结算余额'):q.funding} · ${q.rewards?t('Qualifying purchases only','仅计合格消费'):t('Before rewards','未扣返还')} · ${href(quote.fx.source,quote.fx.date)}</div>
 <p class="basis">${t('Lowest means the smallest net cost for this purchase. Ties share a rank. ATM withdrawals are excluded.','按本次消费的净成本排名，最低可并列。未计入 ATM 取现。')}</p>
 ${resultTable(ranked)}
 ${unranked.length?`<h3>${t('Needs confirmation','需要确认')} <em>${unranked.length}</em></h3><p class="hint">${t('Unknown terms are excluded from ranking. Select a card to see its sources.','条款不明的卡片已排除排名，点击查看来源。')}</p><div class="panel list">${unranked.map(r=>`<button class="uncertain" data-act="row-${r.id}">${cardTitle(r.id)}<span>${r.fxBand?'FX '+money(r.fxBand[0])+' – '+money(r.fxBand[1])+' · ':''}${lang(reasons[r.missing[0]])}</span>${ico('arrow',17)}</button>`).join('')}</div>`:''}
 <p class="hint">${t('Ranks use unrounded figures. Card settlement can differ from the daily reference rate. Check your regional edition.','排名使用未舍入数值。实际结算可能与每日参考价不同，请核实适用版本。')} ${nav('method')}</p>`
 $('#sort').onchange=e=>{sort=e.target.value;drawResults()}
}
async function compute(){
 const token=++seq
 if(!$('#results'))return
 $('#results').innerHTML=`<div class="empty">${t('Comparing…','计算中…')}</div>`
 $('#issue').textContent=''
 try{const r=await api('compare',q);if(token===seq){quote=r;data.fx=r.fx;drawResults()}}
 catch(err){if(token===seq&&$('#issue')){$('#issue').textContent=err.message;$('#results').innerHTML=''}}
}
function sheet(title,content){
 modal.innerHTML=`<div class="sheetTop"><h2>${title}</h2><button aria-label="Close" class="quiet" data-act="close">${ico('close',22)}</button></div>${content}`
 if(!modal.open)modal.showModal()
 modal.scrollTop=0
}
function detailBody(k){
 const c=cards[k]
 return `<div class="summary">${cardTitle(k)}<p>${lang(c.note)}</p></div>
 <h3>${t('Official sources','官方来源')}</h3>${linkList(c.sources)}<p class="hint">${t('Reviewed','核查于')} ${c.checked} · ${c.confidence==='schedule'?t('Published schedule','公开费表'):t('Partially verified','仅部分核实')} · ${t('Applications','可否申请')} ${unknown()}</p>
 <dl>${data.fields.map(f=>`<div><dt>${lang(fieldNames[f])}</dt><dd>${field(c,f)}</dd></div>`).join('')}</dl>`
}
function breakdown(k){
 const r=quote.rows.find(x=>x.id===k),c=cards[k]
 const extra=Object.entries(r.parts).filter(([key,n])=>key!=='base'&&Number(n)>0)
 const denom=extra.reduce((v,[_,n])=>v+Number(n),0)+Number(r.cashback||0)+Number(r.welcome||0)
 const fmtLine=(label,v,cl='')=>`<div class="${cl}"><dt>${label}</dt><dd>${v}</dd></div>`
 const credit=(v)=>v==null?unknown():Number(v)?'− '+money(v):money(0)
 const excluded=t('Excluded','未计入')
 const part=(f,v)=>{
  if(['deposit','conversion','gas'].includes(f)&&q.funding==='balance')return t('Already funded','已有余额')
  if(f==='opening'&&!q.new)return t('Card already held','已持卡')
  if(f==='fx'&&c.settlement===q.currency)return t('Same currency','同币种')
  if(f==='small'&&k!=='kast')return '—'
  return money(v)
 }
 sheet(t('Cost breakdown','费用明细'),`${cardTitle(k)}<div class="bigNet"><small>${t('Net cost','净成本')} · ${q.source}</small><strong>${money(r.net)}</strong><span>${pct(r.pct)}</span></div>
 <p class="basis">${fxLabel(r)} · ${t('Purchase only, no ATM fees.','仅计算刷卡消费，不含 ATM 费用。')} ${r.rank===1?t('Lowest net cost after selected fees and credits.','扣除已选抵扣并计入费用后净成本最低。'):''}</p>
 ${r.missing.concat(r.flags).map(x=>`<p class="notice">${lang(reasons[x])}</p>`).join('')}
 ${denom?`<div class="bar">${extra.concat([['reward',Number(r.cashback)+Number(r.welcome)]]).map(([n,v],i)=>`<span style="width:${Number(v)/denom*100}%;background:${n==='reward'?'#19ad79':['#3762b5','#dc9349','#758cbb','#9e7caf'][i%4]}"></span>`).join('')}</div><small>${t('Fee components in order · credits in green','各项费用按下列顺序排列 · 绿色为抵扣')}</small>`:''}
 <dl>${Object.entries(r.parts).map(([f,v])=>fmtLine(lang(parts[f]),part(f,v))).join('')}
 ${fmtLine(t('Total required','总资金消耗'),money(r.gross),'total')}
 ${fmtLine(t('Reward value','返还估值'),q.rewards?credit(r.cashback):t('Excluded','未计入'),'good')}
 ${fmtLine(t('Welcome credit','首卡抵扣'),q.new&&q.welcome?credit(r.welcome):excluded,'good')}
 ${fmtLine(t('Ongoing cost','长期净成本'),money(r.ongoing),'total')}
 ${fmtLine(t('Loss vs reference','相对参考价损耗'),money(r.loss))}
 ${fmtLine(t('Effective rate','等效汇率'),r.rate==null?unknown():r.rate+' '+q.source+'/'+q.currency)}</dl>
 <p class="hint">${lang(c.note)}</p>${linkList(c.sources)}
 <div class="buttons"><a class="line" href="#card/${k}">${t('Card details','卡片详情')} ${ico('arrow')}</a>${button(t('Edit quote','自定报价'),'single-'+k,'primary')}</div>`)
}
function pick(){
 readForm()
 sheet(t('Cards you hold','选择持有的卡片'),`<p class="hint">${t('Leave all unchecked to include every edition.','全部不选时比较所有版本。')}</p><div id="picker">${Object.keys(cards).map(k=>`<label><input type="checkbox" value="${k}" ${q.cards.includes(k)?'checked':''}>${cardTitle(k)}</label>`).join('')}</div><div class="buttons">${button(t('All cards','全部卡片'),'all')}${button(t('Apply','确认'),'apply','primary')}</div>`)
}
function compare(){
 const keys=Object.keys(cards).filter(k=>name(k).toLowerCase().includes(search.toLowerCase())&&(!filter||cards[k].settlement===filter))
 $('#directory').innerHTML=keys.map(k=>`<div class="dirItem">${cardTitle(k)}<div class="pair">FX <b>${field(cards[k],'fx')}</b></div><div class="pair">${t('Reward','返还')} <b>${field(cards[k],'reward')}</b></div><label class="ck"><input type="checkbox" data-card="${k}" ${compareList.includes(k)?'checked':''}>${t('Compare','对比')}</label><a class="quiet" href="#card/${k}">${t('Details','详情')} ${ico('arrow')}</a></div>`).join('')||`<p class="empty">${t('No matching edition.','没有匹配的卡片。')}</p>`
 $('#side').innerHTML=compareList.length?`<div class="sectionTitle"><h2>${t('Side by side','横向对比')}</h2>${button(t('Compare costs','计算成本'),'useList','primary','arrow')}</div><div class="panel scroll"><table><thead><tr><th>${t('Edition','卡片版本')}</th>${compareList.map(k=>`<th>${cardTitle(k)}</th>`).join('')}</tr></thead><tbody>${['settlement','fx','purchase','virtual','annual','reward','cap','kyc','deposit','limit'].map(f=>`<tr><th>${lang(fieldNames[f])}</th>${compareList.map(k=>`<td>${field(cards[k],f)}</td>`).join('')}</tr>`).join('')}<tr><th>${t('Source','来源')}</th>${compareList.map(k=>`<td>${href(cards[k].sources[0],cards[k].checked)}</td>`).join('')}</tr></tbody></table></div>`:''
}
function rewards(){
 return heading(t('Rewards & offers','新用户福利与奖励'),t('One-time credits and referrals stay separate from recurring rewards.','一次性抵扣、邀请奖励与持续返还分别展示。'))+`<section class="tiles">${data.offers.map(o=>`<article class="panel reward">${cardTitle(o.card)}<h2>${o.value}</h2><b>${lang(o.title)}</b><p>${lang(o.terms)}</p><small>${o.kind==='token'?t('Token','代币'):t('Spending credit','消费抵扣')} · ${t('Region','地区')} ${o.region||unknown()}</small><small>${o.status==='expired'?t('Expired','已过期'):o.expires?t('Ends ','截止 ')+o.expires+' UTC':t('End date unknown · verify eligibility','截止时间未知，需核实资格')}</small>${href(o.source,t('Official terms','查看官方条款'))}</article>`).join('')}</section>`
}

function advisor(){
 const examples=zh?['比较 Jupiter、Bybit EU 和 Plasma 在日本消费 12000 日元的费用','每月消费 500 美元，KAST 会员值得吗？','我用 USDC 充值，哪条链成本更低？']:['Compare 12000 JPY on Jupiter, Bybit EU and Plasma','Is KAST Premium worth it at $500 a month?','Which network can I use for a USDC deposit?']
 return heading(t('Ask CardLens','询问 CardLens'),t('Describe a purchase. The advisor checks the schedules and runs the calculator.','用一句话描述消费，顾问会查阅费表并调用计算器。'))+`<div class="panel advisor"><div class="sectionTitle"><h2>${ico('spark',22)} ${lang(paths.advisor)}</h2>${data.agent?href(data.agent,'ASI:One'):status()}</div>
 <form id="ask"><textarea maxlength="360" required minlength="2" name="text" aria-label="Question" placeholder="${esc(examples[0])}">${esc(question)}</textarea><div class="buttons"><small>${t('Never include card numbers, private keys or account details.','请勿输入卡号、密钥或身份信息。')} ${data.remoteModel?t('Uses external inference.','使用外部模型推理。'):''}</small><button class="primary" ${busy?'disabled':''}>${busy?t('Checking…','查询中…'):t('Ask advisor','询问顾问')} ${ico('send')}</button></div></form>
 <div class="examples">${examples.map((ex,i)=>`<button class="line" data-question="${esc(ex)}">${esc(ex)}</button>`).join('')}</div></div>
 ${answer?`<article class="panel response"><div class="source">${answer.model?esc(answer.model.model)+' · '+answer.model.latencyMs+' ms · '+answer.model.tokensPerSec+' tok/s':t('Rules engine','规则引擎')}</div><p>${esc(answer.message)}</p><small>${esc(answer.tools.join(' → '))}</small>${linkList(answer.sources)}${answer.estimate?button(t('Open calculation','打开计算结果'),'useAnswer','primary','arrow'):''}</article>`:''}`
}
async function ask(text){
 if(busy||!text.trim())return
 busy=true;question=text;answer=null;view.innerHTML=advisor()
 try{answer=await api('advise',{text,lang:zh?'zh':'en'})}catch(e){toast(e.message)}
 busy=false
 if(page==='advisor')view.innerHTML=advisor()
}
const textArea=(required=false)=>`<label>${t('Notes','备注')}<textarea name="note" ${required?'required minlength="5" maxlength="350"':'maxlength="160"'} placeholder="${t('No account details, names or private information','请勿提供卡号、姓名或其他隐私信息')}"></textarea></label><input type="text" name="website" class="trap" tabindex="-1" autocomplete="off" aria-hidden="true">`
function reportForm(){
 const n=(name,label,optional=false)=>`<label>${label}<input type="number" name="${name}" min="${optional?'0':'0.00000001'}" step="any" ${optional?'':'required'}></label>`
 sheet(t('Report a purchase','提交实测'),`<form id="report" class="stack"><label>${t('Card edition','卡片版本')}<select name="card">${opts(Object.fromEntries(Object.keys(cards).map(k=>[k,name(k)])),'jupiter')}</select></label><div class="grid2">${n('amount',t('Purchase amount','消费金额'))}<label>${t('Currency','消费币种')}<select name="currency">${currencies(q.currency)}</select></label>${n('charged',t('Actual debit','实际扣款'))}<label>${t('Debit currency','扣款币种')}<select name="source">${currencies(q.source)}</select></label></div>${n('cashback',t('Actual reward in debit currency · optional','实际返还 · 按扣款币种填写，选填'),true)}
 <label>${t('Local purchase time','当地消费时间')}<input type="datetime-local" name="at" required></label>${textArea()}
 <label class="ck"><input type="checkbox" name="consent" required>${t('I agree to publish these details after moderation. Only the UTC date is stored.','我同意审核后公开此记录，时间只保留 UTC 日期。')}</label>
 <button class="primary">${t('Send for review','提交审核')}</button></form>`)
}
async function reports(){
 view.innerHTML=heading(t('Community reports','社区实测'),t('Compare actual debits with historical daily reference rates. Reviewed observations stay separate from issuer estimates.','将实际扣款与历史参考汇率对照。审核后的用户记录与官方费率估算分开展示。'))+button(t('Report a purchase','提交一笔消费'),'report','primary','card')+'<div id="reports"></div>'
 try{
 const reports=await api('reports')
 if($('#reports'))$('#reports').innerHTML=reports.length?reports.map(r=>`<article class="panel reward">${cardTitle(r.card)}<b>${money(r.amount,r.currency)} → ${money(r.charged,r.source)}</b><p>${esc(r.note)}</p><small>${r.day} UTC · ${t('Observed loss','实际损耗')} ${pct(r.loss)} · ${t('After rewards','返还后')} ${pct(r.netLoss)} · 1 ${r.currency} = ${r.observedRate} ${r.source}</small>${href(r.sourceLink,r.benchmark)}</article>`).join(''):`<div class="empty panel">${ico('chart',32)}<h3>${t('No reviewed reports yet','还没有审核通过的实测记录')}</h3><p>${t('Only real purchases belong here. Please leave out card numbers and personal details.','仅收集真实消费，请勿填写卡号或个人信息。')}</p></div>`
 }catch(e){toast(e.message)}
}
function info(){
 const method=page==='method'
 const paras=method?[
 [['Reference amount','参考金额'],['We convert the purchase using the latest available Frankfurter daily reference. USD is the common base. The display currency is a unit of account. The card network may use a different settlement rate.','以 Frankfurter 最近可用日参考价换算消费金额，统一以美元为中间单位。显示币种只用于计价，卡组织实际结算价可能不同。']],
 [['Funding & FX','资金与外汇'],['Existing balance assumes the card already holds its settlement currency. For a custom quote, FX replaces the published FX charge. Conversion applies to the amount including spend fees, then the top-up percentage applies, then the network fee is added once. Use a fee already included in a quote only once.','已有余额假设持有卡片结算币种。手填外汇费替代官方外汇费。先对含刷卡费用的金额计入兑换费，再计算充值比例费，最后加入一次链费。报价已含费用时请勿重复填入。']],
 [['Net cost & ranking','净成本与排名'],['Net cost = reference + FX + purchase and funding costs + allocated membership + activation − eligible rewards − usable first-card credit. Effective rate = net cost ÷ purchase amount. Net rate = (net cost ÷ reference − 1) × 100%. Rates use Decimal arithmetic before display rounding.','净成本 = 基准金额 + 外汇费 + 消费与资金费用 + 会员分摊 + 开卡成本 − 合格返还 − 可用首卡抵扣。等效汇率 = 净成本 ÷ 消费金额。综合费率 = (净成本 ÷ 基准金额 − 1) × 100%。先用 Decimal 计算与排名，展示时才舍入。']],
 [['Rewards & membership','返还及会员费'],['Rewards are off by default. Enabling them assumes qualifying retail purchases and uses the reported earlier monthly spend for applicable caps. AVAX and spending credit are valued at face value. The KAST annual fee is divided by 12 and allocated by the share of expected monthly spend, capped at one month.','默认不计返还。开启时假设为合格零售消费，按本月已消费额度分段计算。AVAX 和消费抵扣按入账面值估计。KAST 年费除以 12 再乘本笔占预计月消费的比例，最多分摊一个月。']],
 [['Unknown terms','未知条款'],['A range, missing required fee or unresolved conflict keeps a card out of the exact ranking. Daily FX older than five days is excluded when conversion is needed. Schedules require review after 45 days. Community reports use the historical UTC date and never replace issuer terms.','区间、关键费率缺失或未解决的冲突会让卡片退出精确排名。需要换汇时不采用超过五天的参考价。费表每 45 天需复核。实测按 UTC 日历史汇率计算，不能代替官方条款。']]
 ]:[
 [['Know the real cost of every swipe.','每一笔消费，都能算清成本。'],['CardLens helps people who already hold several crypto cards check the cost of subscriptions, travel and online purchases. Built for Merry Shipmas 2026.','CardLens 面向已持有多张加密支付卡的用户，帮助核对订阅、旅行和网购成本。为 Merry Shipmas 2026 开发。']],
 [['How we use data','数据用途'],['The website does not require an account. It sends amounts to its own calculator and fetches currency tables without your purchase details. Feedback is private. Approved reports are public. Do not submit secrets or identifiers. Official sources are linked in each card profile.','网站免登录，金额发送至本站计算器。汇率查询不携带消费明细。反馈仅供开发者查看，审核通过的实测公开展示。不要提交密钥或身份信息。卡片详情附有官方来源。']],
 [['Scope','使用边界'],['No card applications, payment routing, token quotes or trading are offered. Verify your eligibility and terms where you live. Card designs are illustrative. CardLens has no issuer affiliation.','不受理开卡、支付、代币报价或交易。请按所在地规定核对使用资格和条款。卡面仅供示意，本站与发行方没有隶属关系。']]]
 return heading(lang(paths[page]))+`<article class="panel prose">${paras.map(([h,p])=>`<h2>${lang(h)}</h2><p>${lang(p)}</p>`).join('')}${method?href(data.fx.source,'Frankfurter · '+data.fx.date):button(t('Send feedback','提交反馈'),'feedback','primary')}</article>`
}
function render(firstQuote=null){
 seq++
 if(modal.open)modal.close()
 const [p,k]=location.hash.slice(1).split('/')
 page=Object.hasOwn(paths,p)?p:p==='card'&&Object.hasOwn(cards,k)?'card':'home'
 frame()
 if(page==='home'||page==='calculator'){
  view.innerHTML=(page==='home'?hero():heading(lang(paths.calculator),t('Set your own funding costs, reward eligibility and spending history.','自定充值成本、返还资格与月消费记录。')))+builder(page==='calculator')
  funding()
  if(firstQuote&&firstQuote.query){quote=firstQuote;drawResults()}else compute()
 }else if(page==='compare'){
  view.innerHTML=heading(lang(paths.compare),t('Choose editions to compare their published terms.','选择版本并排查看已公布条款。'))+`<div class="controls"><input type="search" value="${esc(search)}" id="search" aria-label="Search" placeholder="${t('Search cards or issuers','搜索卡片或发行商')}"><select id="filter" aria-label="Settlement">${opts({'':t('All settlement currencies','全部结算币种'),USD:'USD',EUR:'EUR',GBP:'GBP'},filter)}</select>${button(t('View comparison','查看横向对比'),'scroll','primary','down')}</div><div class="panel list" id="directory"></div><div id="side"></div>`
  compare()
 }else if(page==='card'){
  view.innerHTML=`<div class="details"><a href="#compare">${ico('back')} ${lang(paths.compare)}</a><div class="panel prose">${detailBody(k)}${button(t('Calculate this card','用此卡计算'),'single-'+k,'primary','arrow')}</div></div>`
 }else if(page==='advisor')view.innerHTML=advisor()
 else if(page==='rewards')view.innerHTML=rewards()
 else if(page==='reports')reports()
 else view.innerHTML=info()
 document.title=(page==='card'?name(k):lang(paths[page]))+' · CardLens'
}
function goCalc(){
 if(location.hash==='#calculator'){render();window.scrollTo(0,0)}else location.hash='calculator'
}
async function share(){
 readForm()
 if(!$('#calc').reportValidity())return
 const url=location.origin+'/?'+new URLSearchParams({amount:q.amount,currency:q.currency,source:q.source,scene:q.scene,cards:q.cards.join(',')})+'#calculator'
 const info=t('Share amount, currency and cards only. Custom fees and history stay private.','仅分享金额、币种和卡片，定制费率与消费历史不随链接公开。')
 sheet(t('Share scenario','分享场景'),`<p>${info}</p><input id="share" readonly value="${esc(url)}"><div class="buttons">${button(t('Copy link','复制链接'),'copy','primary','link')}</div>`)
}
document.addEventListener('click',async e=>{
 const qa=e.target.closest('[data-question]')
 if(qa)return ask(qa.dataset.question)
 const b=e.target.closest('[data-act]')
 if(!b)return
 let key=b.dataset.act
 if(key==='theme'){dark=!dark;localStorage.setItem('cl-theme',dark?'dark':'light');frame();return}
 if(key==='lang'){readForm();zh=!zh;localStorage.setItem('cl-language',zh?'zh':'en');render()}
 if(key==='menu')$('nav').classList.toggle('open')
 if(key==='reset'){q={...initial};sort='net';render()}
 if(key==='close')modal.close()
 if(key==='more')$('#advanced').hidden=!$('#advanced').hidden
 if(key==='pick')pick()
 if(key==='scroll')$('#side').scrollIntoView({behavior:'smooth'})
 if(key==='all')all('#picker input').forEach(n=>n.checked=false)
 if(key==='apply'){q.cards=all('#picker input:checked').map(n=>n.value);delete q.quote_fx;render()}
 if(key==='useList'){q.cards=[...compareList];delete q.quote_fx;goCalc()}
 if(key==='useAnswer'){q={...initial,...answer.estimate.query};goCalc()}
 if(key==='report')reportForm()
 if(key==='share')share()
 if(key==='copy'){
   $('#share').select()
   try{await navigator.clipboard.writeText($('#share').value);toast(t('Link copied','已复制'))}catch{toast(t('Copy the selected URL','请复制已选链接'))}
 }
 if(key==='feedback')sheet(t('Send feedback','提交反馈'),`<form id="feedback" class="stack">${textArea(true)}<small>${t('Private note to the developer.','仅开发者可见。')}</small><button class="primary">${t('Send','发送')}</button></form>`)
 if(key.startsWith('scene-')){
   readForm();q.scene=key.slice(6);[q.currency,q.amount]=scenes[q.scene].slice(2,4);delete q.quote_fx;render()
 }
 if(key.startsWith('row-'))breakdown(key.slice(4))
 if(key.startsWith('single-')){q.cards=[key.slice(7)];delete q.quote_fx;goCalc()}
})
document.addEventListener('change',e=>{
 const el=e.target
 if(el.name==='funding')funding()
 if(el.id==='filter'){filter=el.value;compare()}
 if(el.dataset.card){compareList=el.checked?[...compareList,el.dataset.card]:compareList.filter(k=>k!==el.dataset.card);compare()}
 if(el.closest('#calc')&&el.name!=='funding'&&$('#calc').checkValidity()){readForm();compute()}
 else if(el.name==='funding'){readForm();if($('#calc').checkValidity())compute();else{seq++;$('#results').innerHTML=''}}
})
document.addEventListener('input',e=>{
 if(e.target.id==='search'){search=e.target.value;compare()}
 if(e.target.closest('#calc')&&e.target.tagName==='INPUT'&&e.target.type!=='checkbox'){seq++;$('#results').innerHTML=''}
})
document.addEventListener('submit',async e=>{
 e.preventDefault()
 const f=e.target
 if(f.id==='calc'){readForm();await compute();return}
 if(f.id==='ask'){ask(f.elements.text.value);return}
 let obj=Object.fromEntries(new FormData(f))
 if(f.id==='report'){obj.at=new Date(obj.at).toISOString();obj.consent=!!obj.consent;if(!obj.cashback)obj.cashback=null}
 const submit=f.querySelector('button')
 submit.disabled=true
 try{
 const r=await api(f.id==='report'?'reports':'feedback',obj)
 if(r.observation)sheet(t('Awaiting review','等待审核'),`<p>${t('Observed loss','实测损耗')} ${pct(r.observation.loss)} · ${t('Effective rate','等效汇率')} ${r.observation.observedRate}</p>`)
 else {modal.close();toast(t('Thank you. Feedback received.','已收到反馈，谢谢。'))}
 }catch(err){toast(err.message);submit.disabled=false;let warn=f.querySelector('.error');if(!warn){warn=document.createElement('p');warn.className='error';f.append(warn)}warn.textContent=err.message}
})
window.addEventListener('hashchange',()=>{window.scrollTo(0,0);render()})
async function boot(){
 try{
  const seed=$('#seed')
  let bootstrap
  try{bootstrap=JSON.parse(seed.textContent)}catch{}
  seed?.remove()
  data=bootstrap?.catalog||await api('catalog');cards=data.cards
  const u=new URLSearchParams(location.search)
  for(const k of ['source','currency'])if(data.currencies.includes(u.get(k)))q[k]=u.get(k)
  if(Object.hasOwn(scenes,u.get('scene')))q.scene=u.get('scene')
  if(/^\d{1,8}(\.\d{1,8})?$/.test(u.get('amount'))&&Number(u.get('amount'))>0)q.amount=u.get('amount')
  q.cards=[...new Set((u.get('cards')||'').split(',').filter(k=>Object.hasOwn(cards,k)))]
  render(location.search?null:bootstrap?.quote)
 }catch(err){view.textContent=err.message}
}
boot()
