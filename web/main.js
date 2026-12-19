import {ico} from './icons.js?v=20261216-4'
import {compareCost} from './savings.js?v=20261216-4'
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)]
const view=$('#view'), modal=$('#sheet')
const esc=v=>String(v??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]))
const href=(url,title)=>`<a class="external" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(title)} ${ico('up',14)}</a>`
// Browsers may block storage in a third-party review frame.
function preference(key,value){
 try{
  if(value===undefined)return localStorage.getItem(key)
  localStorage.setItem(key,value)
 }catch{return null}
}
let zh=preference('cl-language')==='zh', dark=preference('cl-theme')==='dark'
const t=(a,b)=>zh?b:a, lang=pair=>pair[+zh], unknown=()=>t('Not verified','尚未核实')
let data,cards,quote,seq=0,answer,question='',busy=false,sort='net',scope='',sheetCurrency='',filter='',search='',page,compareList=['jupiter','bybit','plasma']
const initial={amount:'12000',currency:'JPY',source:'USD',scene:'japan',cards:[],funding:'balance',monthly:'500',previous:'0',rewards:false,welcome:false,new:false,tier:'standard',chain:'Solana',ai_direct:false,ai_used:'0',plasma_activation:'unknown',kast_issuance:'unknown',etherfi_issuance:'unknown',mcc:''}
let q={...initial}
const paths={demo:['Agent demo','演示视频'],trial:['Try CardLens on ASI:One','在 ASI:One 试用 CardLens'],home:['Home','首页'],compare:['Compare cards','卡片对比'],calculator:['Calculator','计算器'],rewards:['Rewards','福利'],reports:['Community','实测社区'],method:['Methodology','计算方法'],about:['About','关于'],advisor:['AI advisor','AI 顾问']}
const scenes={japan:['Japan','日本消费','JPY','12000','plane'],ai:['AI subscriptions','AI 订阅','USD','20','spark'],daily:['Daily spend','人民币日常','CNY','500','card'],uk:['UK','英国消费','GBP','80','globe'],travel:['Europe','欧洲旅行','EUR','250','plane'],shop:['Shopping','跨境电商','HKD','800','bag'],games:['Gaming','游戏消费','USD','60','game'],other:['Other','其他','USD','100','card']}
const fieldNames={channel:['BIN / channel · sheet','BIN / 通道 · 参考表'],
 issuer:['Issuer','发行方'],region:['Availability','申请地区'],kyc:['Identity checks','身份核验'],virtual:['Virtual card','虚拟开卡费'],physical:['Physical card','实体开卡费'],delivery:['Shipping','邮费'],monthly:['Monthly fee','月费'],annual:['Annual fee','年费'],lock:['Tier / lockup','等级及锁仓'],network:['Network','卡组织'],settlement:['Settlement','结算币种'],assets:['Funding assets','支持资产'],chains:['Deposit networks','充值网络'],deposit:['Deposit fee','充值费'],withdrawal:['Withdrawal fee','提现费'],gas:['Network cost','链费'],conversion:['Conversion','资产兑换'],purchase:['Purchase fee','消费费'],foreign:['Cross-border fee','跨境费'],fx:['FX fee','外汇费'],small:['Small payment','小额费'],refund:['Refund fee','退款费'],reversal:['Reversal fee','撤销费'],reward:['Reward rate','消费返还率'],cap:['Reward limits','返还上限'],eligibility:['Conditions','返还条件'],exclusions:['Exclusions','排除项'],welcome:['Welcome offer','新用户福利'],referral:['Referral','邀请奖励'],limit:['Limits','限额'],apple:['Apple Pay','Apple Pay'],google:['Google Pay','Google Pay'],paypal:['PayPal','PayPal'],effective:['Effective date','生效日']}
const reasons={paused:['New applications paused','已暂停新申请'],program:['Plan-specific rate','按具体卡种计费'],merchant:['Depends on the merchant','按商户条件计费'],conversion:['Conversion quote required','需扣币报价'],fx:['Exact FX quote needed','缺实际外汇报价'],ceilings:['FX and cross-border fees up to 1.5% each','换汇费与跨境费各最高 1.5%'],account:['Depends on account and merchant country','按扣款账户及商户所在地计费'],dcsSwap:['DCS converts USDT at a variable rate','DCS 的 USDT 入账按浮动汇率兑换'],unsupportedAI:['ChatGPT and Claude unsupported','不支持 ChatGPT 和 Claude'],billing:['Choose a qualifying AI billing method','需指定合格的 AI 订阅扣款方式'],schedule:['Incomplete fee schedule','费表不完整'],membership:['Membership cost unknown','会员费未知'],opening:['First-card price required','缺首卡价格'],reward:['No applicable reward rate for this purchase','本次消费缺少适用的返还率'],route:['Unverified funding route','充值路线待核'],gas:['Enter network cost','请填写链费'],minimum:['Below minimum deposit','低于最低充值额'],limit:['Exceeds the spending limit','超出消费限额'],age:['Schedule needs review','费表待更新'],stale:['Outdated FX data','汇率已过期'],override:['Using your all-in FX quote','采用手填的含费报价'],noncash:['Credits and tokens valued at award','抵扣金和代币按入账价值估算'],custom:['Using your funding quote','使用手填充值报价'],mcc:['Excluded merchant category','不计返现的商户类别'],allocated:['Annual fee allocated by spend','已按月消费分摊年费'],credit:['One-time spending credit','一次性消费抵扣'],noWelcome:['No confirmed welcome credit applied','未计入未经确认的开卡优惠']}
const parts={base:['Reference value','基准金额'],fx:['Foreign exchange','外汇成本'],purchase:['Purchase fee','消费费'],small:['Small payment','小额费'],deposit:['Top-up','充值费'],conversion:['Asset conversion','资产兑换'],gas:['Network','链费'],membership:['Membership share','会员分摊'],opening:['Card activation','开卡成本']}
const opts=(entries,val)=>Object.entries(entries).map(([k,label])=>`<option value="${esc(k)}" ${k===val?'selected':''}>${esc(label)}</option>`).join('')
const currencies=v=>opts(Object.fromEntries(data.currencies.map(x=>[x,x])),v)
const money=(v,cc=q.source)=>v==null?unknown():new Intl.NumberFormat('en-US',{style:'currency',currency:cc,minimumFractionDigits:2,maximumFractionDigits:Number(v)!==0&&Math.abs(Number(v))<.01?8:2}).format(v)
const pct=v=>v==null?unknown():Number(v).toLocaleString('en-US',{maximumFractionDigits:4})+'%'
const button=(label,action,style='line',svg='')=>`<button type="button" class="${style}" data-act="${action}">${svg?ico(svg):''}${label}</button>`
const nav=k=>`<a href="#${k}" class="${page===k?'active':''}">${lang(paths[k])}</a>`
const name=k=>cards[k].name+' · '+cards[k].edition
const brand=()=>`<a href="#home" class="brand"><img alt="" src="/assets/lens.svg" width="34" height="34">CardLens</a>`
const sourceNames=[
 [/announcements\/article\/102688/i,'AI subscription voucher','AI 订阅现金券'],
 [/10721182|833743|1830-what|activation-fee/i,'Card issuance','开卡条件'],
 [/10339297|genesis-card/i,'Welcome offer','新人福利'],
 [/10339275/i,'Merchant fees','商户附加费'],
 [/10622095/i,'ATM costs','取现费用'],
 [/15641715/i,'Referral terms','邀请规则'],
 [/262374|card-cashback/i,'Rewards by tier','分档返还'],
 [/604957/i,'Euro payments','欧元结算'],
 [/304414|foreign-exchange|fees-fx|fx-fee/i,'FX rates','换汇规则'],
 [/suspension-of-biyapay|12560603803533/i,'Application status','申卡状态'],
 [/12560603803519|helpCenter\/431|gc7\/100745|hyperbeat.org\/fees/i,'Pricing','费率表'],
 [/fees-and-limits|fees-and-spending|14524303|98500627|76000088413|card-fees-limits|legal\/fees/i,'Fees & limits','费率与限额'],
 [/rewards-and-referrals/i,'Rewards & referrals','返现与邀请'],
 [/cashback-update/i,'Reward changes','返现调整公告'],
 [/card-rewards|how-cashback|15653216/i,'Reward terms','返现规则'],
 [/15506168/i,'Standard activation & rewards','Standard 激活与返现'],
 [/17578851/i,'Activation','激活规则'],
 [/11784729/i,'Supported assets','支持的资产'],
 [/personal\/cards/i,'Card comparison','各卡种费表'],
 [/pricing/i,'Pricing','定价表'],
 [/card-international/i,'International terms','国际版条款'],
 [/\/terms/i,'Terms','使用条款'],
 [/jupiter-card|17340045|what-is-the-solid|76000089559/i,'Card guide','用卡说明'],
 [/how-to-apply/i,'Eligibility','申请条件'],
 [/faq/i,'FAQ','常见问题']
]
function sourceTitle(url){
 const host=new URL(url).host.replace(/^www\./,'')
 const label=sourceNames.find(([pattern])=>pattern.test(url))
 return label?t(label[1],label[2])+' · '+host:host
}
const linkList=urls=>`<div class="links">${urls.map(url=>href(url,sourceTitle(url))).join('')}</div>`
const status=()=>`<div class="source"><i class="dot ${data.fx.mode==='daily'&&!data.fx.stale?'':'warn'}"></i>${t('FX reference','参考汇率')} · ${data.fx.date} ${data.fx.mode==='daily'?'':t('· cached','· 缓存')} ${data.fx.stale?t('· stale','· 已过期'):''}</div>`
function frame(){
 document.documentElement.lang=zh?'zh-CN':'en'
 document.documentElement.dataset.theme=dark?'dark':'light'
 $('header').innerHTML=`<div class="wrap top">${brand()}<nav>${['home','compare','calculator','rewards','reports','method','about'].map(nav).join('')}</nav><div class="actions">${button(t('中文','EN'),'lang','quiet','globe')}<button class="quiet" aria-label="${t('Toggle theme','切换主题')}" data-act="theme">${ico(dark?'sun':'moon')}</button><a class="advisorLink" href="#advisor">${ico('spark')}${lang(paths.advisor)}</a><button class="quiet menu" aria-label="Menu" data-act="menu">${ico('menu')}</button></div></div>`
 $('footer').innerHTML=`<div class="wrap foot">${brand()}<div>${nav('demo')}${nav('method')}${nav('about')}${href('https://github.com/wsh258/CardLens','GitHub')}${button(t('Feedback','反馈'),'feedback','quiet')}</div></div><div class="wrap legal">${t('Estimates only. Eligibility, merchant acceptance and settlement rates vary. No transactions are processed here.','仅供费用估算，不保证申请资格、支付成功或实际结算金额。本站不处理交易。')}</div>`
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
 if(k==='channel')return esc(channel(c)||'—')
 if(k==='purchase'&&c.perPurchaseUSD)return money(c.perPurchaseUSD,'USD')+t(' each',' / 笔')
 if(k==='fx'&&c.id==='etherfi')return t('0% EUR · 0.5% other','欧元 0% · 其他 0.5%')
 if(k==='fx'&&c.id==='startale')return t('Up to 1.5%','最高 1.5%')
 if(k==='fx'&&c.id==='wirex')return t('Account quote','按账户报价')
 if(k==='fx'&&c.fxRange)return c.fxRange.join('–')+'%'
 if(k==='fx'&&c.fxApprox)return '≈ '+c.fxApprox+'%'
 if(k==='virtual'&&c.virtualRange)return c.virtualRange
 if(k==='virtual'&&c.activation)return money(c.activation,'USD')+t(' activation',' 激活')
 if(k==='foreign'&&v==='0')return '0%'
 if(k==='small'&&v==='0')return t('None','免收')
 if(k==='reward'&&c.id==='infini')return '1.5% · AI 30%'
 if(v==null)return '—'
 if(typeof v==='boolean')return v?t('Yes','支持'):t('No','不支持')
 if(['fx','purchase','reward'].includes(k))return pct(v)
 if(['virtual','physical','delivery','annual','monthly'].includes(k))return money(v,c.settlement||'USD')
 return esc(v)
}
function artwork(key,placement='list'){
 const art=cards[key].art
 const large=placement!=='list'
 const alt=placement==='detail'?esc(art.label):''
 const load=large?'eager':'lazy'
 return `<span class="cardArt" data-art="${esc(key)}"><img alt="${alt}" width="342" height="216" src="/assets/cards/${esc(art.file)}" decoding="async" loading="${load}"${placement==='hero'?' fetchpriority="high"':''}></span>`
}
function hero(){
 const example=data.agent?`<a class="external" href="#trial/bin">${t('Try BIN 454924 on ASI:One','在 ASI:One 试查卡段 454924')} ${ico('arrow',15)}</a> <a class="external" href="#demo">${t('Watch demo','观看演示')}</a>`:''
 return `<section class="hero"><div>${status()}<h1>${t('Which card costs less?','刷哪张卡更省钱？')}</h1><p>${t('Compare fees, FX and rewards.','比较手续费、汇率和返现。')} ${example}</p></div><div class="art" aria-hidden="true"><div>${artwork('krak','hero')}</div><div>${artwork('jupiter','hero')}</div></div></section>`
}
const heading=(title,sub='')=>`<section class="heading"><h1>${title}</h1><p>${sub}</p></section>`
function num(k,label,attr=''){
 return `<label>${label}<input type="number" inputmode="decimal" step="any" min="0" max="100000000" name="${k}" value="${esc(q[k])}" ${attr}></label>`
}
function check(k,label){return `<label class="ck"><input name="${k}" type="checkbox"${k==='rewards'?' aria-label="'+t('Include eligible rewards','计算合格返还')+'"':''} ${q[k]?'checked':''}>${label}</label>`}
function rewardState(on){
 return on?t('Rewards on','已计返还'):t('Rewards off','未计返还')
}
function excludedFees(query){
 const items=['ATM']
 if(query.funding==='balance')items.push(t('top-up','充值费'))
 if(!query.new)items.push(t('opening','开卡费'))
 return t('Excludes ','未计 ')+items.join(zh?'、':' · ')
}
function builder(full=false){
 return `<form id="calc" class="panel builder"><div class="pills">${Object.entries(scenes).slice(0,7).map(([key,s])=>button(lang(s),'scene-'+key,'pill '+(q.scene===key?'selected':''),s[4])).join('')}</div>
 <div class="core"><label>${t('Purchase amount','消费金额')}<span class="joined"><input id="amount" name="amount" required min="0.00000001" max="100000000" type="number" step="any" inputmode="decimal" value="${esc(q.amount)}"><select aria-label="${t('Purchase currency','消费币种')}" name="currency">${currencies(q.currency)}</select></span></label>
 <label>${t('Show costs in','资金计价币种')}<select name="source">${currencies(q.source)}</select></label>
 <label>${t('Funding method','资金来源')}<select name="funding">${opts({balance:t('Existing balance','已充值的结算余额'),USDC:'USDC',USDT:'USDT',quoted:t('Custom quote','自定义充值报价')},q.funding)}</select></label>
 <button class="primary" type="submit">${t('Compare costs','比较成本')} ${ico('arrow',20)}</button></div>
 <div id="fund"></div><div class="toggles">${check('rewards',`<span class="rewardSwitch">${rewardState(q.rewards)}</span>`)}${button((q.cards.length?String(q.cards.length):t('All','全部'))+t(' cards','张卡'),'pick','quiet','card')}<button type="button" data-act="more" class="quiet">${ico('filter')} ${t('More options','更多选项')} ${ico('down',14)}</button>${button(t('Reset','重置'),'reset','quiet reset')}</div>
 ${q.scene==='ai'?`<div class="billing">${check('ai_direct',t('First monthly ChatGPT or Claude charge, billed directly','ChatGPT 或 Claude 官网直付，本月该服务首笔月费'))}
 <label id="ai-credit" ${q.ai_direct&&q.rewards?'':'hidden'}>${t('Infini AI cashback already earned this month · USD','本月已获 Infini AI 返现 · 美元')}<input name="ai_used" type="number" value="${esc(q.ai_used)}" step="any" min="0" max="10" inputmode="decimal"></label></div>`:''}
 <section id="advanced" ${full?'':'hidden'}><div class="grid3">
 ${num('monthly',t('Expected monthly spend · USD','预计月消费 · 美元'),'required')}
 ${num('previous',t('Already spent this month · USD','本月已消费 · 美元'),'required')}
 <label>${t('KAST plan · paid annually','KAST 等级 · 年付')}<select name="tier">${opts({standard:'Standard',premium:'Premium · $1,000',private:'Private · $10,000'},q.tier)}</select></label>
 <label>${t('Merchant category · optional','商户 MCC · 选填')}<input name="mcc" value="${esc(q.mcc)}" placeholder="MCC" pattern="[0-9]{4}" maxlength="4"></label>
 ${q.cards.length===1?num('quote_fx',t('FX rate markup (%)','换汇费率 (%)，不含小额费'),'max="100" placeholder="%"'):''}
 </div><div class="toggles">${check('new',t('First virtual card cost','计入首张虚拟卡成本'))}${check('welcome',t('Apply first-card credit','计入首卡抵扣'))}</div>
 <div class="grid3 issuance" ${q.new?'':'hidden'}>
 ${!q.cards.length||q.cards.includes('plasma')?`<label>${t('Plasma · $10 activation','Plasma · 激活时的 10 美元')}<select name="plasma_activation">${opts({unknown:t('Choose app terms','按应用显示选择'),balance:t('Stays in balance · $0 fee','留作余额 · 费用 $0'),fee:t('Charged as a fee · $10','扣作费用 · $10')},q.plasma_activation)}</select></label>`:''}
 ${!q.cards.length||q.cards.includes('kast')?`<label id="kast-issuance" ${q.tier==='standard'?'':'hidden'}>${t('KAST Standard · issuance','KAST Standard · 开卡费')}<select name="kast_issuance">${opts({unknown:t('Choose regional fee','选择适用地区的价格'),'0':'$0','2':'$2'},q.kast_issuance)}</select></label>`:''}
 ${!q.cards.length||q.cards.includes('etherfi')?`<label>ether.fi Core · ${t('first virtual card','首张虚拟卡')}<select name="etherfi_issuance">${opts({unknown:t('Choose regional fee','选择适用地区的价格'),'0':'$0','10':'$10'},q.etherfi_issuance)}</select></label>`:''}
 </div>
 <p class="hint">${t('Enter prior eligible spending in USD for the applicable cap. Jupiter shares one cap across cards. Select one card to override FX with an all-in quote. First-card credit requires activation. Reward mode assumes qualifying purchases and excludes unverified rewards.','本月已消费填写相应额度下的合格消费等值美元。Jupiter 多张卡共用同一额度。只选一张卡可输入实际含费外汇报价。首卡抵扣需同时计入开卡成本。返还模式假设交易合格并排除条款未核实项。')}</p></section>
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
 for(const k of ['rewards','new','welcome','ai_direct'])o[k]=f.has(k)
 q=o
 const rewardLabel=$('.rewardSwitch')
 if(rewardLabel)rewardLabel.textContent=rewardState(q.rewards)
}

function fxLabel(r){
 const settlement=cards[r.id].settlement
 if(!settlement)return t('Account-specific pricing','按账户计费')
 if(settlement===q.currency)return t('Same currency','同币种')+' · '+settlement
 const rate=r.flags.includes('override')?pct(q.quote_fx):r.id==='etherfi'?(q.currency==='EUR'?(r.parts.fx==null?unknown():'0%'):'0.5%'):field(cards[r.id],'fx')
 return q.currency+' → '+settlement+' · '+t('FX ','换汇 ')+rate
}
function cardTitle(key,r,inDirectory=false){
 const c=cards[key]
 return `<div class="cardTitle">${artwork(key)}<div><b>${c.name}</b><small>${c.edition}${key==='kast'&&q.tier!=='standard'?' → '+q.tier:''}</small>${inDirectory&&channel(c)&&channel(c)!==c.edition?`<small class="routeName">${esc(channel(c))}</small>`:''}${r?`<small class="fxBasis">${fxLabel(r)}</small><small class="excludedFees">${excludedFees(quote.query)}</small>`:''}</div></div>`
}
function resultTable(rows,compact=false){
 const ranked=rows.filter(r=>r.rank)
 return `<div class="panel table"><div class="tr head"><span>${t('Card & plan','卡片与等级')}</span><span>${t('FX cost','外汇成本')}</span><span>${t('Rewards','返还')}</span><span>${t('Net rate','综合费率')}</span><span>${t('Net cost','净成本')} · ${q.source}</span><span></span></div>${ranked.map(r=>`<button data-act="row-${r.id}" class="tr row ${r.rank===1?'topPick':''}"><span class="id"><span class="rank">${r.rank}</span>${cardTitle(r.id,r)}${r.rank===1?`<span class="badge">${t('Lowest','最低')}</span>`:''}</span><span>${money(r.parts.fx)}</span><span>${q.rewards?money(r.cashback):'—'}</span><span class="${Number(r.pct)<=0?'good':''}">${pct(r.pct)}</span><span class="net">${money(r.net)}</span>${ico('arrow',17)}${sheetSummary(r)}</button>`).join('')||`<p class="empty">${t('No card can be ranked for this purchase. See the reasons below.','本次消费暂无可精确排名的卡片，原因见下方。')}</p>`}</div>`
}
function sheetSummary(r,showValue=false){
 const rates=r.sheetRates||[]
 if(!rates.length)return ''
 const rows=rates.map(rate=>`<span class="sheetQuote" data-ref="${rate.row}">${rates.length>1?esc(rate.alias)+' · ':''}${t('Cost ','汇损 ')}<b>${sheetValue(rate.cost)}</b> · ${t('After rewards ','返后净收益 ')}<b>${sheetValue(rate.gain)}</b></span>`).join('')
 const estimate=rates[0]
 const totals=estimate.beforeRewards
 const curr=quote.query.currency
 const value=showValue&&totals.length?`<strong class="sheetTotal">${t('Before rewards ','返现前约 ')}${estimate.lowerBound?'≥ ':zh?'':'≈ '}${totals.map(v=>money(v,curr)).join(' – ')} ${curr}</strong>`:''
 return `<span class="sheetEstimate"><span class="sourceLabel">${t('Sheet','整理表')} · ${curr}</span>${rows}${value}</span>`
}
function outsideRow(r){
 const c=cards[r.id]
 const note=sheetSummary(r,true)
 return `<button class="uncertain" data-act="row-${r.id}">${cardTitle(r.id)}${note||`<span class="noSheet">${c.references.length?t('Sheet covers USD, CNY, JPY, EUR and GBP','整理表涵盖美元、人民币、日元、欧元和英镑'):t('Issuer limits only','仅有官方费率上限')}</span>`}<span class="whyOutside">${unrankedReason(r)}</span>${ico('arrow',17)}</button>`
}
function referencePanel(r){
 const info=sheetSummary(r,true)
 if(!info)return ''
 return `<div class="rateEvidence">${info}<small>${t('The sheet gives a combined cost before rewards and a separate net gain under its own assumptions. This example excludes custom inputs and does not affect the ranking.','表内综合汇损用于试算返现前金额，净收益沿用表内返现假设。此处不叠加自填费用，也不改变条款排名。')}</small></div>`
}
function unrankedReason(r){
 const c=cards[r.id]
 if(r.missing[0]==='opening'&&c.virtualRange&&!(r.id==='kast'&&q.tier!=='standard'))return c.virtualRange+t(' · select regional fee',' · 请选择地区费用')
 if(r.missing[0]==='fx'&&r.fxBand)return `${field(c,'fx')} · ${t('fees','费用')} ${money(r.fxBand[0])} – ${money(r.fxBand[1])}`
 if(r.missing[0]==='fx'&&c.fxApprox)return t('Network FX ','卡组织换汇费 ')+field(c,'fx')+t(' · quote varies',' · 随结算变动')
 return lang(reasons[r.missing[0]])
}
let currentCard=''
function savingsMarkup(){
 if(quote.rows.length<2||!quote.best.length)return ''
 if(!quote.rows.some(row=>row.id===currentCard))currentCard=''
 const choices={'':t('Select your card','选择当前用卡')}
 for(const row of quote.rows)choices[row.id]=name(row.id)
 return `<div class="savingsBox">
 <label for="currentCard">${t('Your current card','目前使用的卡')}<select id="currentCard">${opts(choices,currentCard)}</select></label>
 <output id="switchSaving" for="currentCard" aria-live="polite"></output></div>`
}
function refreshSavings(){
 const out=$('#switchSaving')
 if(!out)return
 if(!currentCard){out.textContent=t('See how much you could save on this purchase.','选一张卡，看看这笔消费换卡能省多少。');return}
 const rows=quote.rows.map(r=>({id:r.id,net:r.rank?(r.exactNet??r.net):null}))
 const result=compareCost(rows,currentCard)
 if(!result){
  out.textContent=t('This card cannot be ranked yet. Check the missing terms below.','这张卡暂时无法精确排名，请查看下方缺少的条件。')
  return
 }
 if(result.bestId===currentCard){
  out.textContent=quote.best.length>1?t('Your card ties for the lowest cost.','这张卡并列最低，换卡不会更省。'):t('Your card already costs the least.','这张卡已经最省。')
  return
 }
 const diff=Number(result.saving)<1e-8?'&lt; '+money('0.00000001'):esc(money(result.saving))
 out.innerHTML=`<strong>${t('Save ','可省 ')}${diff}</strong><span>${t('with ','改用 ')}${esc(name(result.bestId))}</span>`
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
    if(sort==='purchase')return Number(r.parts.purchase)
    if(sort==='kyc')return c.kyc||'zzzz'
    if(sort==='virtual')return Number(c.virtual??c.activation??Infinity)
    if(sort==='reward')return c.reward==null?Infinity:-Number(c.reward)
    return Number(c[sort]??Infinity)
 }
 ranked.sort((a,b)=>sort==='kyc'?value(a).localeCompare(value(b)):value(a)-value(b))
 const first=quote.rows[0]
 $('#results').innerHTML=`<div class="sectionTitle"><h2>${t('Cost comparison','费用比较')} <em>${quote.rows.length} ${t('editions','个版本')}</em></h2><div>${button(t('Share','分享'),'share','quiet','link')}<select aria-label="Sort" id="sort">${opts(sorters,sort)}</select></div></div>
 <div class="caption">${t('Reference','市场参考')} · ${q.amount} ${q.currency} = ${money(first.parts.base)} ${q.source} · ${q.funding==='balance'?t('Balances already funded','使用已有余额'):q.funding} · ${rewardState(quote.query.rewards)} · ${href(quote.fx.source,quote.fx.date)}</div>
 <p class="basis">${t('Lowest means the smallest net cost for this purchase. Ties share a rank. ATM withdrawals are excluded.','按本次消费的净成本排名，最低可并列。未计入 ATM 取现。')}</p>
 <div class="coverageBar"><span>${ranked.length} ${t('ranked by terms','个按条款计价')}</span>${unranked.length?`<button type="button" data-act="estimates">${unranked.length} ${t('more rates & estimates ↓','个其他费率与估算 ↓')}</button>`:''}<a href="#compare/all">${t('All currency rates','全部币种费率')} →</a></div>
 ${savingsMarkup()}
 ${resultTable(ranked)}
 ${unranked.length?`<h3 id="otherRates">${t('Other rates & estimates','其他费率与估算')} <em>${unranked.length}</em></h3><p class="hint">${t('Sheet estimates use the purchase currency and may include funding or conversion costs. Net gains reflect the sheet’s reward assumptions. These figures stay outside the issuer ranking.','按支付币种展示整理表综合汇损，可能已含充值和兑换。净收益沿用表内的返现条件。估算不影响上方条款排名。')}</p><div class="panel list">${unranked.map(outsideRow).join('')}</div>`:''}
 <p class="hint">${t('Ranks use unrounded figures. Card settlement can differ from the daily reference rate. Check your regional edition.','排名使用未舍入数值。实际结算可能与每日参考价不同，请核实适用版本。')} ${nav('method')}</p>`
 refreshSavings()
 if($('#currentCard'))$('#currentCard').onchange=e=>{currentCard=e.target.value;refreshSavings()}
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
function scanTime(s){
 const runner=s.runner==='luxor'?'Luxor Sandbox':t('CardLens server','CardLens 服务器')
 return `${runner} · ${esc(s.at)}${s.stale?t(' · delayed',' · 更新延迟'):''}`
}
function sourceRows(k){
 const c=cards[k],s=data.sourceCheck,states=s?.cards[k]
 if(!states)return linkList(c.sources)
 const labels={
  observed:t('Figures found','已提取数值'),changed:t('Figures changed · review needed','页面数值有变化，待复核'),
  manual:t('Manual check needed','需人工查看'),unavailable:t('Scan unavailable','本次未能读取'),pending:t('Not scanned yet','待扫描')
 }
 return `<div class="sourceRows">${c.sources.map((url,i)=>`<div>${href(url,sourceTitle(url))}<span class="${states[i]==='changed'?'changed':''}">${labels[states[i]]}</span></div>`).join('')}</div>
 <small class="scanTime">${t('Page scan','页面监测')} · ${scanTime(s)}</small>
 <small>${t('Scans look for amounts and percentages. Reviewed terms stay in use until checked again.','自动监测只检查网页中的金额和百分比。比价继续采用最近核实的条款。')}</small>`
}
function scanSummary(){
 const s=data.sourceCheck
 if(!s)return ''
 const c=s.counts
 return `<section class="monitor"><h2>${t('Issuer page monitoring','官网页面监测')}</h2>
 <small>${scanTime(s)}</small>
 <p>${t('Found amounts or rates on '+(c.observed+c.changed)+' of '+Object.values(c).reduce((a,b)=>a+b,0)+' pages.','共监测 '+Object.values(c).reduce((a,b)=>a+b,0)+' 个页面，其中 '+(c.observed+c.changed)+' 个提取到金额或百分比。')}
 ${t('Changes detected','数值变化')} ${c.changed} · ${t('Manual checks','需人工查看')} ${c.manual} · ${t('Unavailable','未能读取')} ${c.unavailable}${c.pending?' · '+t('Pending','待扫描')+' '+c.pending:''}</p>
 <p>${t('A page edit may affect a different card or offer. Check the review date and issuer links on the relevant card before relying on a quote.','页面上的改动可能只影响其他卡片或活动。请在对应卡片详情中核对条款复核日期和官方链接。')}</p></section>`
}
function detailBody(k){
 const c=cards[k]
 const published=f=>c[f]!=null||(f==='fx'&&(c.fxRange||c.fxApprox||k==='wirex'))||(f==='virtual'&&(c.activation||c.virtualRange))
 const known=data.fields.filter(published),other=data.fields.filter(f=>!published(f))
 return `<div class="summary"><div class="cardProfile"><div>${artwork(k,'detail')}<small>${href(c.art.page,t('Image · ','卡图来源 · ')+c.art.credit)}</small></div>
 <div><h1>${esc(c.name)}</h1><small>${esc(c.edition)}</small><p>${lang(c.note)}</p></div></div>
 <small>${t('Card design can vary by market and issue date.','卡面可能随发行地区和批次变化。')}</small></div>
  ${sheetDetails(c)}
  ${highlights(c)}
 <h3>${t('Official sources','官方来源')}</h3>${sourceRows(k)}<p class="hint">${t('Terms reviewed','条款复核日期')} ${c.checked} · ${c.confidence==='schedule'?t('Published schedule','公开费表'):t('Conditional pricing','按交易条件计费')} · ${t('Check application eligibility with the issuer.','申请资格以发行方审核为准。')}</p>
 <dl>${known.map(f=>`<div><dt>${lang(fieldNames[f])}</dt><dd>${field(c,f)}</dd></div>`).join('')}</dl>
  ${other.length?`<details class="gaps"><summary>${t('Other items to check with the issuer','其他需向发卡方确认的条款')} (${other.length})</summary><p>${other.map(f=>lang(fieldNames[f])).join(' · ')}</p></details>`:''}`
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
  if(f==='opening'&&q.new&&v==null&&c.virtualRange&&!(k==='kast'&&q.tier!=='standard'))return c.virtualRange
  if(f==='opening'&&!q.new)return t('Card already held','已持卡')
  if(f==='fx'&&v==null)return hasFX(c)?field(c,'fx'):t('Use the card quote','以卡内报价为准')
  if(f==='fx'&&c.settlement===q.currency)return t('Same currency','同币种')
  if(f==='small'&&k!=='kast')return '—'
  return money(v)
 }
 sheet(t('Cost breakdown','费用明细'),`${cardTitle(k)}${r.net!=null?`<div class="bigNet"><small>${t('Net cost','净成本')} · ${q.source}</small><strong>${money(r.net)}</strong><span>${pct(r.pct)}</span></div>`:`<h3>${t('Issuer conditions','官方计费条件')}</h3>`}
 <p class="basis">${fxLabel(r)} · ${t('Purchase only, no ATM fees.','仅计算刷卡消费，不含 ATM 费用。')} ${r.rank===1?t('Lowest net cost after selected fees and credits.','扣除已选抵扣并计入费用后净成本最低。'):''}</p>
 ${!r.rank?referencePanel(r):''}
 ${r.missing.concat(r.flags).map(x=>`<p class="notice">${x==='fx'&&c.fxApprox?t('Network FX varies. Enter the actual quote for exact ranking.','卡组织换汇费随结算变动，输入实际报价即可精确排序。'):lang(reasons[x])}</p>`).join('')}
 ${denom?`<div class="bar">${extra.concat([['reward',Number(r.cashback)+Number(r.welcome)]]).map(([n,v],i)=>`<span style="width:${Number(v)/denom*100}%;background:${n==='reward'?'#19ad79':['#3762b5','#dc9349','#758cbb','#9e7caf'][i%4]}"></span>`).join('')}</div><small>${t('Fee components in order · credits in green','各项费用按下列顺序排列 · 绿色为抵扣')}</small>`:''}
 <dl>${Object.entries(r.parts).filter(([f,v])=>v!=null||f==='fx'&&hasFX(c)).map(([f,v])=>fmtLine(lang(parts[f]),part(f,v))).join('')}
 ${r.gross!=null?fmtLine(t('Total required','总资金消耗'),money(r.gross),'total'):''}
 ${q.rewards&&r.cashback==null?'':fmtLine(t('Reward value','返还估值'),q.rewards?credit(r.cashback):t('Excluded','未计入'),'good')}
 ${fmtLine(t('Welcome credit','首卡抵扣'),q.new&&q.welcome?credit(r.welcome):excluded,'good')}
 ${r.ongoing!=null?fmtLine(t('Ongoing cost','长期净成本'),money(r.ongoing),'total'):''}
 ${r.loss!=null?fmtLine(t('Loss vs reference','相对参考价损耗'),money(r.loss)):''}
 ${r.rate!=null?fmtLine(t('Effective rate','等效汇率'),r.rate+' '+q.source+'/'+q.currency):''}</dl>
 ${r.rank?referencePanel(r):''}
 <p class="hint">${lang(c.note)}</p>${linkList(c.sources)}
 <div class="buttons"><a class="line" href="#card/${k}">${t('Card details','卡片详情')} ${ico('arrow')}</a>${button(t('Edit quote','自定报价'),'single-'+k,'primary')}</div>`)
}
function pick(){
 readForm()
 sheet(t('Cards you hold','选择持有的卡片'),`<p class="hint">${t('Leave all unchecked to include every edition.','全部不选时比较所有版本。')}</p><div id="picker">${Object.keys(cards).map(k=>`<label><input type="checkbox" value="${k}" ${q.cards.includes(k)?'checked':''}>${cardTitle(k)}</label>`).join('')}</div><div class="buttons">${button(t('All cards','全部卡片'),'all')}${button(t('Apply','确认'),'apply','primary')}</div>`)
}

function channel(c){
 return c.channel?lang(c.channel):c.issuer||''
}
function detailsFor(c){
 const id=c.id==='jupiter-dcs'?'jupiter':c.id
 return data.offers.filter(o=>o.card===id&&o.status!=='expired')
}
function sheetValue(v){
 if(zh)return esc(v)
 return esc(v.replaceAll('法币','Fiat ').replaceAll('原生','Native ').replaceAll('欧/英','EEA/UK ').replaceAll('实测点差','Spread ').replaceAll('币转','conversion').replaceAll('含','incl. ').replaceAll('充值','load').replaceAll('交易费',' spend fee').replaceAll('负收益','Negative').replaceAll('转换',' conversion').replaceAll('余额',' balance').replaceAll('/笔',' each').replaceAll('存','hold ').replaceAll('指定','Eligible ').replaceAll('日常','regular'))
}
const brackets=[['USD','usd'],['CNY / JPY','cnyJpy'],['EUR / GBP','eurGbp']]
function sheetDetails(c){
 if(!c.references.length)return ''
 const notes=c.references.map(r=>`<div class="refBlock">
 <div class="refHeader"><b>${esc(r.alias)}</b><small>${t('Row','第')} ${r.row}${t('',' 行')} · ${esc(r.level)} · ${t('Group','象限')} ${r.group}</small></div>
 <div class="refRates"><div><b>${t('Currency','币种')}</b><b>${t('Cost','汇损')}</b><b>${t('Net gain','净收益')}</b></div>
 ${brackets.map(([title,k])=>`<div><span>${title}</span><span>${sheetValue(r[k][0])}</span><span>${sheetValue(r[k][1])}</span></div>`).join('')}</div>
 <p>${esc(lang(r.origin))} · ${esc(zh?r.network:r.network.replace('白金','Platinum'))} · ${esc(r.type)}</p>
 <p>${t('Channel in sheet','表内通道')} · ${esc(lang(r.channel))}</p>
 <p>${t('Entry rewards in sheet','表内入门档')} · ${esc(lang(r.entry))}</p>
 ${r.invite?`<p class="notice">${t('Check in app','需核实活动')} · ${esc(lang(r.invite))}</p>`:''}</div>`).join('')
 return `<details class="refDetails" open><summary>${t('Original comparison estimates','整理表原始估算')} · USD / CNY / JPY / EUR / GBP</summary>
 ${notes}
 <p class="hint">${t('These figures describe the product family in the comparison sheet. They may combine card versions, funding charges, promotions and exchange spreads. Issuer terms determine the ranking.','下列数据按整理表的产品口径保留，可能混合不同卡版、充值、活动和汇差。开卡等级由原表划分。精算排名采用对应版本的适用条款。')}</p></details>`
}
function highlights(c){
 const items=detailsFor(c)
 const stats=['network','purchase','fx','reward','settlement','virtual','annual','monthly','conversion','refund','deposit','welcome'].filter(k=>c[k]!=null||k==='fx'&&(c.fxRange||c.fxApprox)||k==='virtual'&&(c.activation||c.virtualRange)).slice(0,4)
 return `<div class="keyTerms">
 ${stats.map(k=>`<div><small>${lang(fieldNames[k])}</small><b>${field(c,k)}</b></div>`).join('')}</div>
 ${c.channel?`<p class="refBin"><strong>${t('BIN / channel','BIN / 发卡通道')}</strong> · ${esc(channel(c))} <small>${t('Comparison sheet · a prefix may be shared by several issuers.','整理表线索 · 卡段可能由多个发卡项目共用。')}</small></p>`:''}
 ${items.length?`<h3>${t('Offers and conditions','福利与适用条件')}</h3>${items.map(o=>`<p class="perk"><b>${esc(o.value)} · ${esc(lang(o.title))}</b><br>${esc(lang(o.terms))} ${href(o.source,t('Terms','条款'))}</p>`).join('')}`:''}`
}
const sampleBins=[
 ['454924',['Shared','共用卡段']],
 ['442601',['Debit','借记卡']],
 ['493724',['Prepaid','预付卡']]
]
const isSample=value=>sampleBins.some(([bin])=>bin===value)
function showSample(bin){
 if(bin&&!isSample(bin))return
 search=$('#search').value=bin
 scope=$('#scope').value=''
 filter=$('#filter').value=''
 // Only a public preset can enter the URL. Typed searches stay in this tab.
 history.replaceState(null,'',bin?'#compare/'+bin:'#compare')
 compare()
}
function matchesCard(c){
 const ref=c.references[0], needle=search.trim().toLowerCase()
 const tags=[c.id,c.name,c.edition,c.issuer,c.region,c.network,...(c.channel||[]),...c.references.map(r=>r.alias)]
 if(/^\d+$/.test(needle)&&!(channel(c).match(/\d{6,8}/g)||[]).some(bin=>bin.startsWith(needle)))return false
 if(filter&&c.settlement!==filter)return false
 if(needle&&!tags.filter(Boolean).join(' ').toLowerCase().includes(needle))return false
 if(scope==='perks')return Boolean(detailsFor(c).length)
 if(scope==='schedule')return c.confidence==='schedule'
 if(scope==='paused')return c.status==='paused'
 if(scope==='bin')return /\d{6}/.test(channel(c))
 return !scope||ref?.level.startsWith(scope)||(scope==='Lv.2'&&ref?.level==='Lv.1~2')
}
function hasFX(c){
 return c.fx!=null||c.fxRange||c.fxApprox
}
function editionValue(c,ref,key,column){
 let v=ref[key][column]
 if(ref.row===29&&key!=='usd'){
  const program=c.id==='jupiter'?'Rain ':'DCS '
  v=v.split(' / ').find(x=>x.startsWith(program))?.slice(program.length)||v
 }
 return sheetValue(v)
}
function sheetGrid(c,filterKey=''){
 const cols=brackets.filter(([,k])=>!filterKey||filterKey===k)
 return c.references.map(ref=>`<div class="sheetStrip" data-ref="${ref.row}">
  <div class="entryTerm"><small>${t('Sheet · entry rewards','整理表 · 入门返现')}${c.references.length>1?' · '+esc(ref.alias):''}</small><b>${esc(lang(ref.entry))}</b></div>
  ${cols.map(([title,k])=>`<div class="sheetCell" data-group="${k}"><small>${title}</small><span>${t('Cost','汇损')} <b>${editionValue(c,ref,k,0)}</b></span><span class="sheetGain">${t('Net gain','净收益')} <b>${editionValue(c,ref,k,1)}</b></span></div>`).join('')}
 </div>`).join('')
}
function directoryRow(k){
 const c=cards[k]
 const marker=c.status==='paused'?`<span class="closedLabel">${t('Existing holders','仅存量')}</span>`:''
 const fields=['fx','purchase','reward'].filter(f=>f==='fx'?hasFX(c):c[f]!=null||f==='purchase'&&c.perPurchaseUSD)
 const terms=fields.length?fields.map(f=>`<span>${f==='fx'?'FX':f==='reward'?t('Reward','返现'):t('Purchase','消费费')} <b>${field(c,f)}</b></span>`).join(''):`<span>${c.condition?lang(reasons[c.condition]):t('Account pricing','按账户计费')}</span>`
 return `<div class="dirItem fullFees${sheetCurrency?' focusCurrency':''}">
 <a class="productLink" href="#card/${k}">${cardTitle(k,undefined,true)}${marker}</a>
 <div class="issuerTerms"><small>${t('Issuer terms','官方条款')}</small>${terms}</div>
 <label class="ck"><input type="checkbox" data-card="${k}" ${compareList.includes(k)?'checked':''}>${t('Compare','对比')}</label><a class="quiet" href="#card/${k}">${t('Details','详情')} ${ico('arrow')}</a>
 ${sheetGrid(c,sheetCurrency)}</div>`
}
function sideSheet(){
 const row=(label,render)=>`<tr class="sideEstimate"><th>${label}</th>${compareList.map(id=>`<td>${cards[id].references.map(ref=>`<div>${cards[id].references.length>1?esc(ref.alias)+' · ':''}${render(ref,cards[id])}</div>`).join('')||'—'}</td>`).join('')}</tr>`
 return row(t('Entry rewards · sheet','入门返现 · 整理表'),ref=>esc(lang(ref.entry)))+
 brackets.map(([label,key])=>row(label+t(' · sheet',' · 整理表'),(ref,c)=>t('Cost ','汇损 ')+editionValue(c,ref,key,0)+'<br>'+t('Net gain ','净收益 ')+editionValue(c,ref,key,1))).join('')
}
function directoryControls(){
 return `<div class="controls"><input type="search" value="${esc(search)}" id="search" aria-label="${t('Search','搜索卡片')}" aria-describedby="binHelp" maxlength="60" autocomplete="off" placeholder="${t('Card, issuer or BIN prefix','卡名、发行方或 BIN 前缀')}">
 <div class="binExamples" role="group" aria-label="${t('Sample BINs','示例卡段')}">
 <span id="binHelp">${t('Try a public BIN','试查公开卡段')}</span>
 ${sampleBins.map(([bin,kind])=>`<button type="button" data-bin="${bin}" aria-pressed="false" aria-controls="directory"><b>${bin}</b> ${lang(kind)}</button>`).join('')}
 <button type="button" id="clearSearch" data-bin="" hidden>${t('Clear filters','清除筛选')}</button>
 </div>
 <select id="filter" aria-label="${t('Settlement','结算币种')}">${opts({'':t('All currencies','全部结算币种'),USD:'USD',EUR:'EUR',GBP:'GBP'},filter)}</select>
 <select id="scope" aria-label="${t('Filter by','筛选条件')}">${opts({'':t('All editions','全部版本'),schedule:t('Published schedule','公开费表'),perks:t('Offers with terms','有官方福利'),bin:t('6–8 digit BIN','有 6–8 位卡段'),paused:t('Existing holders only','仅存量用户'),'Lv.1':t('Sheet · Lv.1','表内门槛 · Lv.1'),'Lv.2':t('Sheet · Lv.2','表内门槛 · Lv.2'),'Lv.3':t('Sheet · Lv.3','表内门槛 · Lv.3')},scope)}</select>
 ${button(t('View comparison','查看横向对比'),'scroll','primary','down')}</div>
 <div class="dirBar"><div class="viewSwitch">${[['',t('All rates','全部费率')],...brackets.map(([label,id])=>[id,label])].map(([id,label])=>`<button type="button" data-currency="${id}" aria-pressed="${id===sheetCurrency}">${esc(label)}</button>`).join('')}</div><small id="matchCount" role="status"></small></div>
 <p class="hint" id="lensNote"></p><div class="panel list" id="directory"></div><div id="side"></div>`
}
function compare(){
 const keys=Object.keys(cards).filter(k=>matchesCard(cards[k]))
 const query=search.trim()
 all('[data-bin]:not(#clearSearch)').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.bin===query)))
 $('#clearSearch').hidden=!(query||scope||filter)
 $('#matchCount').textContent=keys.length+' / '+Object.keys(cards).length+t(' editions',' 个版本')
 $('#lensNote').textContent=t('Issuer FX is one fee. The sheet estimates total costs and net gains by currency. Search only with a public prefix.','官方 FX 为单项换汇费，整理表列出各币种综合汇损和净收益。请仅用公开卡段查询。')
 if(/^\d{6,8}$/.test(query)){
  const shared=query==='454924'
  $('#lensNote').textContent=shared
   ?t('KAST and ether.fi share 454924 in the sheet. Check the program and edition before comparing fees.','整理表中的 KAST 与 ether.fi 共用 454924。比较费用前请确认发卡项目和版本。')
   :t('Prefix matches come from the comparison sheet. Confirm the edition with your issuer.','卡段匹配来自整理表，请向发卡方确认具体版本。')
  if(shared&&data.agent)$('#lensNote').insertAdjacentHTML('beforeend',` <a class="external" href="#trial/bin">${t('Check this prefix on ASI:One','在 ASI:One 核对这个卡段')} ↗</a>`)
 }
 $('#directory').innerHTML=keys.map(directoryRow).join('')||`<p class="empty">${t('No matching edition.','没有匹配的卡片。')}</p>`
 $('#side').innerHTML=compareList.length?`<div class="sectionTitle"><h2>${t('Side by side','横向对比')}</h2>${button(t('Compare costs','计算成本'),'useList','primary','arrow')}</div><div class="panel scroll"><table><thead><tr><th>${t('Edition','卡片版本')}</th>${compareList.map(k=>`<th>${cardTitle(k)}</th>`).join('')}</tr></thead><tbody>${sideSheet()}${['network','channel','settlement','fx','purchase','virtual','annual','reward','cap','welcome','referral','kyc','deposit','conversion','refund','limit'].filter(f=>compareList.some(k=>field(cards[k],f)!=='—')).map(f=>`<tr><th>${lang(fieldNames[f])}</th>${compareList.map(k=>`<td>${field(cards[k],f)}</td>`).join('')}</tr>`).join('')}<tr><th>${t('Source','来源')}</th>${compareList.map(k=>`<td>${href(cards[k].sources[0],cards[k].checked)}</td>`).join('')}</tr></tbody></table></div>`:''
}
function rewards(){
 return heading(t('Rewards & offers','新用户福利与奖励'),t('One-time credits and referrals stay separate from recurring rewards.','一次性抵扣、邀请奖励与持续返还分别展示。'))+`<section class="tiles">${data.offers.map(o=>`<article class="panel reward">${cardTitle(o.card)}<h2>${o.value}</h2><b>${lang(o.title)}</b><p>${lang(o.terms)}</p><small>${o.kind==='token'?t('Token','代币'):o.kind==='waiver'?t('Fee waiver','费用减免'):o.kind==='campaign'?t('Promotion','活动'):t('Spending credit','消费抵扣')} · ${t('Region','地区')} ${o.region||unknown()}</small><small>${o.status==='expired'?t('Expired','已过期'):o.expires?t('Ends ','截止 ')+o.expires+' UTC':t('End date unknown · verify eligibility','截止时间未知，需核实资格')}</small>${href(o.source,t('Official terms','查看官方条款'))}</article>`).join('')}</section>`+sheetOffers()
}
function sheetOffers(){
 const notes=Object.values(cards).filter(c=>c.references.some(r=>r.invite))
 return `<h2>${t('Invitations to verify','待核实的邀请福利')}</h2><p class="hint">${t('The comparison sheet reports these offers. Check your account for dates and eligibility. None are subtracted from costs.','以下来自整理表，请核对账户中的时间和资格，计算成本时不扣除。')}</p><div class="tiles">${notes.map(c=>`<article class="panel reward sheetOffer">${cardTitle(c.id)}<p>${esc(lang(c.references.find(r=>r.invite).invite))}</p><a href="#card/${c.id}">${t('Check card terms','核对卡片条款')} →</a></article>`).join('')}</div>`
}

const trials={
 jpy:[['Japan trip','日本消费'],['Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.','比较 Jupiter Rain、Bybit EU 和 Plasma One 消费 12000 日元的成本。'],['Could you tell which card cost less and why?','你能看出哪张卡更省，以及原因吗？']],
 bin:[['BIN lookup','卡段查询'],['Which card programs match BIN 454924?','卡段 454924 对应哪些卡？'],['Did the two programs match the website? Was it clear why a prefix alone is inconclusive?','结果和网页上两个项目一致吗？能否理解为什么卡段不能唯一确定卡片？']],
 plan:[['Membership','会员成本'],['Is KAST Premium worth it at 500 USD per month?','每月消费 500 美元，KAST 会员值得吗？'],['Was the annual fee clear in the monthly estimate?','你能看懂年费如何分摊到每个月吗？']],
 ai:[['AI subscription','AI 订阅'],['Compare 20 USD for a direct monthly ChatGPT subscription with rewards on Infini and Bybit EU.','官网直付月费 20 美元订阅 ChatGPT，算上返现，比较 Infini 和 Bybit EU。'],['Could you tell which rewards apply and which cards are excluded?','你能看出哪些卡可获返现、哪些卡不适用吗？']]
}
function agentPrompt(question,showProfile=false){
 const address=showProfile&&data.agent?.match(/^https:\/\/asi1\.ai\/ai\/(agent1[a-z0-9]{59})$/)?.[1]
 const profile=address?href('https://agentverse.ai/agents/details/'+address+'/profile',t('Agentverse profile','Agentverse 公开资料')):''
 return `<p id="trialQuestion">${esc(lang(question))}</p>
 <div class="trialActions">${button(t('Copy question','复制问题'),'trialCopy','line')}
  <a class="primary" href="${esc(data.agent)}" target="_blank" rel="noopener noreferrer">${t('Open ASI:One','打开 ASI:One')} ${ico('up',17)}</a>
  ${profile}
 </div>
 <small>${t('ASI:One requires sign-in. Use sample amounts only. Never share card or account details.','ASI:One 需要登录。请只用示例金额，切勿提供卡号或账户信息。')}</small>`
}
function agentDemo(){
 const chapters=[
  [8,'A bill in Tokyo','东京消费'],
  [37,'A shared BIN','共用卡段'],
  [63,'Subscription rewards','订阅返现'],
  [91,'Annual fees','会员年费'],
  [116,'Missing details','缺少金额'],
  [141,'Check the math','复核计算'],
 ]
 return `<article class="demoPage">
  <div class="demoHead"><h1>${t('CardLens on ASI:One','CardLens 实录')}</h1>
  <p>${t('Five questions in one chat, followed by a check in the web calculator. Recorded 19 December 2026.','同一段 ASI:One 对话的五次问答与网页复算，录制于 2026 年 12 月 19 日。')}</p></div>
  <video id="fetchVideo" controls preload="none" playsinline poster="/assets/fetch-cover.jpg" src="/assets/fetch-demo.mp4" aria-label="${t('CardLens live walkthrough','CardLens 实际操作演示')}">
  <track label="English" kind="captions" srclang="en" src="/assets/fetch-en.vtt">
  <track label="简体中文" kind="subtitles" srclang="zh-CN" src="/assets/fetch-zh.vtt" ${zh?'default':''}>
  </video>
  <div class="demoChapters">${chapters.map(([sec,en,cn])=>`<button type="button" data-jump="${sec}" aria-controls="fetchVideo"><b>${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')}</b> ${t(en,cn)}</button>`).join('')}</div>
  <div class="trialActions">
   ${href('https://asi1.ai/shared-chat/64375665-9f77-4a32-b60b-40d682ce7333',t('Read all five replies','查看五轮共享对话'))}
   ${href('/assets/fetch-demo.mp4',t('Open MP4','打开 MP4 视频'))}
   <a href="#compare/454924" class="external">${t('Test BIN 454924','试查 454924')}</a>
  </div>
  <small>${t('The chat was captured as timed screenshots with synthetic English narration. Check current terms before relying on a price.','对话按实际时间截屏录制，配有英文合成旁白和中文字幕。示例费用请以最新条款为准。')}</small>
  ${data.agent?`<section class="panel trialBody">
   <h2>${t('Try the first question','复测第一道问题')}</h2>
   ${agentPrompt(trials.jpy[1],true)}
   <a class="external" href="#trial/bin">${t('Try a different question','换个问题试试')} ${ico('arrow',15)}</a>
  </section>`:''}
 </article>`
}
function trial(key){
 const item=trials[key]
 if(!data.agent)return heading(lang(paths.trial))+`<p>${t('The external chat is unavailable.','外部聊天暂不可用。')} ${nav('advisor')}</p>`
 return `<article class="trial">
 <div class="trialIntro"><img src="/assets/lens.svg" alt="" width="44" height="44"><h1>${lang(paths.trial)}</h1></div>
 <p>${t('Pick one example. Copy the question, open CardLens in ASI:One and send it there. Come back here to share what happened.','任选一个示例，复制问题，在 ASI:One 中打开 CardLens 并发送。体验后回到这里反馈。')}</p>
 <div class="panel trialBody">
 <nav aria-label="${t('Examples','示例')}">${Object.entries(trials).map(([id,tr])=>`<a href="#trial/${id}" class="line" ${key===id?'aria-current="page"':''}>${lang(tr[0])}</a>`).join('')}</nav>
 ${key==='bin'?`<p class="hint"><a class="external" href="#compare/454924">${t('Check the same public prefix in Compare cards','在卡片对比中查看同一公开卡段')} ↗</a></p>`:''}
 ${agentPrompt(item[1])}
 <a class="external" href="#demo">${t('Watch the demo or read the shared chat','观看实录或查看共享对话')} ${ico('arrow',15)}</a>
 </div>
 <section class="panel trialBody">
 <h2>${lang(item[2])}</h2>
 <form id="trialFeedback" data-case="${key}">
 <label>${t('What worked or got in your way?','哪里好用，哪里卡住了？')}<textarea required name="note" minlength="5" maxlength="315" placeholder="${t('Tell us what you expected and what you saw.','请写下你的预期和实际看到的结果。')}"></textarea></label>
 <input type="text" name="website" class="trap" tabindex="-1" autocomplete="off" aria-hidden="true">
 <small>${t('Only the example name and your note go to CardLens. We do not import your chat.','仅向开发者发送示例名称和这条反馈，不会读取聊天记录。')}</small>
 <button class="primary">${t('Send private feedback','发送私密反馈')}</button>
 </form></section></article>`
}
function advisor(){
 const examples=zh?['比较 Jupiter、Bybit EU 和 Plasma 在日本消费 12000 日元的费用','每月消费 500 美元，KAST 会员值得吗？','我用 USDC 充值，哪条链成本更低？']:['Compare 12000 JPY on Jupiter, Bybit EU and Plasma','Is KAST Premium worth it at $500 a month?','Which network can I use for a USDC deposit?']
 return heading(t('Ask CardLens','询问 CardLens'),t('Describe a purchase. The advisor checks the schedules and runs the calculator.','用一句话描述消费，顾问会查阅费表并调用计算器。'))+`<div class="panel advisor"><div class="sectionTitle"><h2>${ico('spark',22)} ${lang(paths.advisor)}</h2>${data.agent?href(data.agent,'ASI:One'):status()}</div>
 <form id="ask"><textarea maxlength="360" required minlength="2" name="text" aria-label="Question" placeholder="${esc(examples[0])}">${esc(question)}</textarea><div class="buttons"><small>${t('Never include card numbers, private keys or account details.','请勿输入卡号、密钥或身份信息。')} ${data.remoteModel?t('Uses external inference.','使用外部模型推理。'):''}</small><button class="primary" ${busy?'disabled':''}>${busy?t('Checking…','查询中…'):t('Ask advisor','询问顾问')} ${ico('send')}</button></div></form>
 <div class="examples">${examples.map((ex,i)=>`<button class="line" data-question="${esc(ex)}">${esc(ex)}</button>`).join('')}</div>
 ${data.agent?`<a class="external trialLink" href="#trial">${t('Try a sample question on ASI:One','在 ASI:One 试试示例问题')} ${ico('arrow',16)}</a>`:''}</div>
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
 [['Rewards & membership','返还及会员费'],['Rewards are off by default. Enabling them assumes qualifying retail purchases and uses the reported earlier monthly spend for applicable caps. Jupiter uses the shared base cap. Infini Standard and Cashi use special subscription rates only for eligible direct billing. Credits and tokens use their value at award. The KAST annual fee is divided by 12 and allocated by the share of expected monthly spend, capped at one month.','默认不计返还。开启时假设为合格零售消费，按本月已消费额度分段计算。Jupiter 按账户共用基础返现额度。Infini Standard 与 Cashi 的订阅优惠仅按符合条件的直付月费计算。代币和抵扣金按入账价值估计。KAST 年费除以 12 再乘本笔占预计月消费的比例，最多分摊一个月。']],
 [['Which terms apply','条款依据'],['We use the latest effective schedule for the edition, issuer and balance currency. A fixed fee takes priority over a promotional headline. We show ranges and estimates separately from exact rankings. Daily FX older than five days is excluded when conversion is needed. Schedules require review after 45 days. Community reports use the historical UTC date and never replace issuer terms.','按卡片版本、发行方和余额币种匹配最新已生效的官方费表，优先采用正式条款。区间费率和近似费率单独显示，缺少必要金额时不参与精确排名。需要换汇时不采用超过五天的参考价。费表每 45 天需复核。实测按 UTC 日历史汇率计算，不能代替官方条款。']]
 ]:[
 [['Know the real cost of every swipe.','每一笔消费，都能算清成本。'],['CardLens helps people who already hold several crypto cards check the cost of subscriptions, travel and online purchases. Built for Merry Shipmas 2026.','CardLens 面向已持有多张加密支付卡的用户，帮助核对订阅、旅行和网购成本。为 Merry Shipmas 2026 开发。']],
 [['How we use data','数据用途'],['The website does not require an account. It sends amounts to its own calculator and fetches currency tables without your purchase details. Feedback is private. Approved reports are public. Do not submit secrets or identifiers. Official sources are linked in each card profile.','网站免登录，金额发送至本站计算器。汇率查询不携带消费明细。反馈仅供开发者查看，审核通过的实测公开展示。不要提交密钥或身份信息。卡片详情附有官方来源。']],
 [['Scope','使用边界'],['No card applications, payment routing, token quotes or trading are offered. Verify your eligibility and terms where you live. Card artwork is attributed on each profile. CardLens has no issuer affiliation.','不受理开卡、支付、代币报价或交易。请按所在地规定核对使用资格和条款。卡图出处见卡片详情，本站与发行方没有隶属关系。']]]
 return heading(lang(paths[page]))+`<article class="panel prose">${paras.map(([h,p])=>`<h2>${lang(h)}</h2><p>${lang(p)}</p>`).join('')}${method?href(data.fx.source,'Frankfurter · '+data.fx.date)+scanSummary():button(t('Send feedback','提交反馈'),'feedback','primary')}</article>`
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
  if(isSample(k)||k==='all'){search=k==='all'?'':k;scope='';sheetCurrency='';filter=''}
  view.innerHTML=heading(lang(paths.compare),t('Compare issuer terms or explore the 31-row reference sheet by currency.','按条款对比卡片，或按币种查看 31 条整理表记录。'))+directoryControls()
  compare()
 }else if(page==='card'){
  view.innerHTML=`<div class="details"><a href="#compare">${ico('back')} ${lang(paths.compare)}</a><div class="panel prose">${detailBody(k)}${button(t('Calculate this card','用此卡计算'),'single-'+k,'primary','arrow')}</div></div>`
 }else if(page==='demo')view.innerHTML=agentDemo()
 else if(page==='advisor')view.innerHTML=advisor()
 else if(page==='trial')view.innerHTML=trial(Object.hasOwn(trials,k)?k:'jpy')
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
 const jump=e.target.closest('[data-jump]')
 if(jump){
  const player=$('#fetchVideo')
  player.currentTime=Number(jump.dataset.jump)
  try{await player.play()}catch{player.focus()}
  return
 }
 const sample=e.target.closest('[data-bin]')
 if(sample){
  showSample(sample.dataset.bin)
  if(!sample.dataset.bin)$('#search').focus({preventScroll:true})
  return
 }
 const segment=e.target.closest('[data-currency]')
 if(segment){
  sheetCurrency=segment.dataset.currency
  all('[data-currency]').forEach(b=>b.setAttribute('aria-pressed',String(b===segment)))
  compare()
  return
 }
 const qa=e.target.closest('[data-question]')
 if(qa)return ask(qa.dataset.question)
 const b=e.target.closest('[data-act]')
 if(!b)return
 let key=b.dataset.act
 if(key==='trialCopy'){
  const prompt=$('#trialQuestion')
  try{await navigator.clipboard.writeText(prompt.textContent);toast(t('Question copied','问题已复制'))}
  catch{const selection=window.getSelection();selection.selectAllChildren(prompt);toast(t('Copy the selected question','请复制已选问题'))}
  return
 }
 if(key==='theme'){dark=!dark;preference('cl-theme',dark?'dark':'light');frame();return}
 if(key==='lang'){readForm();zh=!zh;preference('cl-language',zh?'zh':'en');render()}
 if(key==='menu')$('nav').classList.toggle('open')
 if(key==='reset'){currentCard='';q={...initial};sort='net';render()}
 if(key==='close')modal.close()
 if(key==='more')$('#advanced').hidden=!$('#advanced').hidden
 if(key==='pick')pick()
 if(key==='estimates')$('#otherRates')?.scrollIntoView({behavior:'smooth'})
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
   readForm();q.scene=key.slice(6);if(q.scene!=='ai'){q.ai_direct=false;q.ai_used='0'}
   [q.currency,q.amount]=scenes[q.scene].slice(2,4);delete q.quote_fx;render()
 }
 if(key.startsWith('row-'))breakdown(key.slice(4))
 if(key.startsWith('single-')){q.cards=[key.slice(7)];delete q.quote_fx;goCalc()}
})
document.addEventListener('change',e=>{
 const el=e.target
 if(el.name==='funding')funding()
 if(el.name==='rewards')$('.rewardSwitch').textContent=rewardState(el.checked)
 if(el.name==='new')$('.issuance').hidden=!el.checked
 if(el.name==='tier'&&$('#kast-issuance'))$('#kast-issuance').hidden=el.value!=='standard'
 if($('#ai-credit'))$('#ai-credit').hidden=!($('[name=ai_direct]').checked&&$('[name=rewards]').checked)
 if(el.id==='scope'){scope=el.value;compare()}
 if(el.id==='filter'){filter=el.value;compare()}
 if(el.dataset.card){compareList=el.checked?[...compareList,el.dataset.card]:compareList.filter(k=>k!==el.dataset.card);compare()}
 if(el.closest('#calc')&&el.name!=='funding'&&$('#calc').checkValidity()){readForm();compute()}
 else if(el.name==='funding'){readForm();if($('#calc').checkValidity())compute();else{seq++;$('#results').innerHTML=''}}
})
document.addEventListener('input',e=>{
 if(e.target.id==='search'){
  if(location.hash.startsWith('#compare/'))history.replaceState(null,'','#compare')
  search=e.target.value
  compare()
 }
 if(e.target.closest('#calc')&&e.target.tagName==='INPUT'&&e.target.type!=='checkbox'){seq++;$('#results').innerHTML=''}
})
document.addEventListener('submit',async e=>{
 e.preventDefault()
 const f=e.target
 if(f.id==='calc'){readForm();await compute();return}
 if(f.id==='ask'){ask(f.elements.text.value);return}
 let obj=Object.fromEntries(new FormData(f))
 if(f.id==='trialFeedback'){
  if(obj.note.trim().length<5){toast(t('Please write at least five characters.','请至少写五个字。'));return}
  obj.note='[ASI:One '+f.dataset.case+'] '+obj.note.trim()
 }
 if(f.id==='report'){obj.at=new Date(obj.at).toISOString();obj.consent=!!obj.consent;if(!obj.cashback)obj.cashback=null}
 const submit=f.querySelector('button')
 submit.disabled=true
 try{
 const r=await api(f.id==='report'?'reports':'feedback',obj)
 if(r.observation)sheet(t('Awaiting review','等待审核'),`<p>${t('Observed loss','实测损耗')} ${pct(r.observation.loss)} · ${t('Effective rate','等效汇率')} ${r.observation.observedRate}</p>`)
 else if(f.id==='trialFeedback'){f.innerHTML='<p role="status">'+t('Thank you. Your feedback was received.','已收到你的反馈，谢谢。')+'</p>'}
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
