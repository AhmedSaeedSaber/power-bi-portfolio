import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

export function csv(file) {
  const s=fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'');
  const rows=[]; let row=[], value='', quoted=false;
  for (let i=0;i<s.length;i++) {
    const ch=s[i];
    if (quoted) {
      if (ch==='"') {
        if (s[i+1]==='"') {value+='"';i++;}
        else quoted=false;
      } else value+=ch;
    } else if (ch==='"' && value==='') quoted=true;
    else if (ch===',') {row.push(value);value='';}
    else if (ch==='\n'||ch==='\r') {
      if (ch==='\r'&&s[i+1]==='\n') i++;
      row.push(value); rows.push(row); row=[]; value='';
    } else value+=ch;
  }
  if(quoted) throw Error('Unclosed CSV field in '+file);
  if(value!==''||row.length) {row.push(value);rows.push(row);}
  const headings=rows.shift();
  if (!headings) throw Error('Empty CSV '+file);
  const invalid=rows.findIndex(r=>r.length!==headings.length);
  if(invalid>=0) throw Error('Wrong field count in '+file+' at record '+(invalid+2));
  return {headings,rows};
}
function records(file) {
  const {headings,rows}=csv(file);
  return rows.map(r=>Object.fromEntries(headings.map((h,i)=>[h,r[i]])));
}
export function writeCsv(dir,name,columns,rows) {
  fs.mkdirSync(dir,{recursive:true});
  const encode=(v)=>{
    const s=String(v??'');
    return /[,\n\r"]/.test(s)?'"'+s.replaceAll('"','""')+'"':s;
  };
  fs.writeFileSync(path.join(dir,name+'.csv'),columns.join(',')+'\n'+rows.map(r=>r.map(encode).join(',')).join('\n')+'\n');
}
const day = 86400000;
const date = n=>new Date(n).toISOString().slice(0,10);
const month = s=>s.slice(0,7);
const dateN = s=>Date.parse(s.slice(0,10)+'T00:00:00Z');
const monthN = s=>+s.slice(0,4)*12 + +s.slice(5,7);
const number = (v)=>v===''||v==='NA'||v==null?null:Number(v);
const sumBy = (map,key,val)=>map.set(key,(map.get(key)??0)+val);
const weekdays=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
function calendar(dir,start,end) {
  const data=[];
  for(let n=dateN(start);n<=dateN(end);n+=day) {
    const d=date(n), wd=(new Date(n).getUTCDay()+6)%7;
    const monday=date(n-wd*day);
    data.push([d,+d.slice(0,4),month(d),Number(d.slice(0,7).replace('-','')),weekdays[wd],wd+1,monday]);
  }
  writeCsv(dir,'dim_date',['Date','Year','Month','MonthKey','Weekday','WeekdayNo','WeekStart'],data);
  return data;
}

export function olist(source, out) {
  const read = (name)=>records(path.join(source,name+'.csv'));
  const raw=read('olist_orders_dataset');
  const customers=read('olist_customers_dataset');
  const products=read('olist_products_dataset');
  const sellers=read('olist_sellers_dataset');
  const reviews=read('olist_order_reviews_dataset');
  const names=new Map(read('product_category_name_translation').map(r=>[r.product_category_name,r.product_category_name_english]));
  const customerByOrderKey=new Map(customers.map(r=>[r.customer_id,r.customer_unique_id]));
  const latest=new Map();
  for(const r of reviews) {
    const order=latest.get(r.order_id);
    const compare=(v)=>v.review_answer_timestamp+'|'+v.review_creation_date+'|'+v.review_id+'|'+v.review_score;
    if(!order || compare(r)>compare(order)) latest.set(r.order_id,r);
  }
  const orders=raw.filter(r=>r.order_status!=='canceled');
  const orderById=new Map(orders.map(r=>[r.order_id,r]));
  const originalItems=read('olist_order_items_dataset');
  const items=originalItems.filter(r=>orderById.has(r.order_id));
  const itemOrderIds=new Set(items.map(r=>r.order_id));
  const first=new Map();
  const customerOrders=new Map(), customerLast=new Map(), customerRevenue=new Map();
  for(const r of orders) {
    if(!itemOrderIds.has(r.order_id)) continue;
    const customer=customerByOrderKey.get(r.customer_id), when=month(r.order_purchase_timestamp);
    if(!first.has(customer)||first.get(customer)>when) first.set(customer,when);
    sumBy(customerOrders,customer,1);
    const last=r.order_purchase_timestamp.slice(0,10);
    if(!customerLast.has(customer)||customerLast.get(customer)<last) customerLast.set(customer,last);
  }
  const anchor=[...customerLast.values()].reduce((latest,d)=>d>latest?d:latest,'');
  for(const item of items) sumBy(customerRevenue,customerByOrderKey.get(orderById.get(item.order_id).customer_id),Math.round(Number(item.price)*100));
  const ranks=new Map([...customerRevenue].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).map(([id],index)=>[id,index+1]));
  const rfm=(id)=>{
    if(!customerLast.has(id)) return 'No item purchase';
    const recency=(dateN(anchor)-dateN(customerLast.get(id)))/day;
    const frequency=customerOrders.get(id), monetary=customerRevenue.get(id)/100;
    return recency<=180&&frequency>=2&&monetary>=150?'Champions':
      recency<=180?'Recent / promising':
      recency<=365&&frequency>=2&&monetary>=150?'At risk / valuable':
      recency<=365?'At risk':frequency>=2?'Lost / repeat':'Lost';
  };
  const delayNames=['On time or early','1–3 days late','4–7 days late','8+ days late','Unknown'];
  const orderRows=orders.map(r=>{
    const when=r.order_purchase_timestamp.slice(0,10);
    const received=r.order_delivered_customer_date, estimated=r.order_estimated_delivery_date;
    const delay=received&&estimated?(dateN(received)-dateN(estimated))/day:null;
    const delivery=received?(dateN(received)-dateN(when))/day:null;
    const segment=delay===null?4:delay<=0?0:delay<=3?1:delay<=7?2:3;
    const cohort=first.get(customerByOrderKey.get(r.customer_id));
    const observed=delivery!==null && delivery>=0 ? delivery : null;
    const deliveryRank=observed===null?5:observed<=3?0:observed<=7?1:observed<=14?2:observed<=21?3:4;
    return [r.order_id,r.customer_id,customerByOrderKey.get(r.customer_id),when,r.order_approved_at.slice(0,10),
      r.order_delivered_carrier_date.slice(0,10),received.slice(0,10),estimated.slice(0,10),r.order_status,observed,['0–3 days','4–7 days','8–14 days','15–21 days','22+ days','Unknown'][deliveryRank],deliveryRank,
      delay,delayNames[segment],segment,delay===null?null:delay>0,latest.get(r.order_id)?.review_score,cohort,cohort?monthN(when)-monthN(cohort):null];
  });
  const facts=items.map(r=>[r.order_id,r.order_item_id,r.product_id,r.seller_id,r.price,r.freight_value]);
  const productRows=products.map(r=>[r.product_id,r.product_id.slice(0,12),(names.get(r.product_category_name)??'uncategorized').replaceAll('_',' ')]);
  const orderTotal=items.reduce((s,r)=>s+Math.round(Number(r.price)*100),0)/100;
  const audit=[['Source orders',raw.length],['Duplicate order IDs',raw.length-new Set(raw.map(r=>r.order_id)).size],['Canceled orders',raw.length-orders.length],
    ['Included orders missing delivery date',orders.filter(o=>!o.order_delivered_customer_date).length],['Source item rows',originalItems.length],['Included item rows',items.length],['Orders with included items',itemOrderIds.size],['Revenue control (BRL)',orderTotal],['Review records',reviews.length]];
  writeCsv(out,'dim_order',['OrderId','CustomerKey','Customer','OrderDate','ApprovedDate','CarrierDate','DeliveredDate','EstimatedDate','Status',
    'DeliveryDays','DeliveryBand','DeliveryBandSort','DelayDays','DelayBand','DelayBandSort','IsLate','ReviewScore','CohortMonth','MonthsSinceFirst'],orderRows);
  writeCsv(out,'fact_sales',['OrderId','ItemNumber','ProductId','SellerId','Price','Freight'],facts);
  writeCsv(out,'dim_product',['ProductId','Product','Category'],productRows);
  writeCsv(out,'dim_seller',['SellerId','Seller','SellerState'],sellers.map(r=>[r.seller_id,r.seller_id.slice(0,12),r.seller_state]));
  writeCsv(out,'dim_customer',['CustomerKey','Customer','City','State','RFMSegment','CustomerRank'],customers.map(r=>[r.customer_id,r.customer_unique_id,r.customer_city.replace(/(?:^|\s)\p{L}/gu,c=>c.toUpperCase()),r.customer_state,rfm(r.customer_unique_id),ranks.get(r.customer_unique_id)]));
  writeCsv(out,'data_quality',['Metric','Value'],audit);
  calendar(out,'2016-01-01','2018-12-31');
}

function generator(seed) {
  return ()=>{ seed=(Math.imul(seed,1664525)+1013904223)>>>0; return seed/4294967296; };
}
function rossmannDemo() {
  const random=generator(582251), stores=[], rows=[];
  for(let store=1;store<=84;store++) {
    const type='abcd'[(store-1)%4], assortment=(store%6===0?'b':store%3===0?'c':'a');
    const distance=store%21===0?null:Math.floor(40+random()**2*14000);
    const promo2=store%3===0||store%5===0?1:0;
    stores.push({Store:store,StoreType:type,Assortment:assortment,CompetitionDistance:distance,
      Promo2:promo2,PromoInterval:promo2?'Feb,May,Aug,Nov':'',Promo2SinceYear:promo2?'2013':null,Promo2SinceWeek:promo2?'18':null});
    const base=350+random()*600, growth=0.87+random()*0.36;
    for(let n=dateN('2013-01-01');n<=dateN('2015-07-31');n+=day) {
      const d=date(n), md=d.slice(5), wd=new Date(n).getUTCDay();
      const holiday=md==='12-25'||md==='12-26'?'c':md==='01-01'||md==='05-01'?'a':'0';
      const open=wd!==0&&(holiday==='0'||store%19===0)&&!(store===11&&month(d)==='2014-05');
      const school=Number(md>='07-10'&&md<='08-20'||md>='12-22');
      const promo=Number(open&&(Math.floor((n/day+3)/7)+store)%3===0&&wd<6);
      const visits=open?Math.round(base*(1+0.24*promo+0.06*school+0.12*(md>='11-15'))*(0.81+0.38*random())*(d.startsWith('2015')?growth:1)):0;
      const sales=Math.round(visits*(7.8+0.42*promo+0.95*random()+0.66*(type==='b')));
      rows.push({Store:store,Date:d,Sales:sales,Customers:visits,Open:Number(open),Promo:promo,StateHoliday:holiday,SchoolHoliday:school});
    }
  }
  return {stores,rows};
}
export function rossmann(source,out) {
  const assumptions = JSON.parse(fs.readFileSync(new URL('./assumptions.json', import.meta.url), 'utf8'));
  const {planGrowthRate} = assumptions;
  if (!Number.isFinite(planGrowthRate) || planGrowthRate < -1) {
    throw new Error('planGrowthRate in tools/assumptions.json must be a finite decimal rate of at least -1.');
  }
  const {stores,rows} = source?{stores:records(path.join(source,'store.csv')),rows:records(path.join(source,'train.csv'))}:rossmannDemo();
  writeCsv(out,'dim_store',['Store','StoreType','Assortment','CompetitionDistance','DistanceBand','DistanceSort','Promo2','PromoInterval','Promo2StartYear','Promo2StartWeek'],
    stores.map(r=>{
      const d=number(r.CompetitionDistance), band=d==null?4:d<500?0:d<2000?1:d<5000?2:3;
      return [+r.Store,r.StoreType,({a:'Basic',b:'Extra',c:'Extended'})[r.Assortment]??r.Assortment,d,['Under 0.5 km','0.5–2 km','2–5 km','5+ km','Unknown'][band],band,+r.Promo2,r.PromoInterval,number(r.Promo2SinceYear),number(r.Promo2SinceWeek)];
    }));
  const monthDays=new Map(), monthSales=new Map();
  const facts=rows.map(r=>{
    const d=r.Date, store=+r.Store, key=store+'|'+month(d), sales=+r.Sales;
    sumBy(monthDays,key,1); sumBy(monthSales,key,sales);
    return [store,d,sales,+r.Customers,+r.Open,+r.Promo,r.Promo==1?'Promotion':'Regular',r.StateHoliday,
      ({'0':'No state holiday',a:'Public holiday',b:'Easter',c:'Christmas'})[r.StateHoliday]??'Unknown',
      r.SchoolHoliday==1?'School holiday':'School in session'];
  });
  writeCsv(out,'fact_store_day',['Store','Date','Sales','Customers','Open','Promo','PromoDay','StateHoliday','Holiday','SchoolHoliday'],facts);
  const dates=calendar(out,'2013-01-01','2015-12-31');
  const months=[...new Map(dates.map(d=>[d[2],d[3]]))];
  writeCsv(out,'dim_month',['Month','MonthKey'],months);
  const plan=[];
  for(const r of stores) for(let i=1;i<=7;i++) {
    const suffix='-'+String(i).padStart(2,'0'), base=r.Store+'|2014'+suffix, next=r.Store+'|2015'+suffix;
    const days=new Date(Date.UTC(2015,i,0)).getUTCDate();
    if(monthDays.get(base)!==days||monthDays.get(next)!==days) continue;
    const historical=monthSales.get(base);
    plan.push([+r.Store,201500+i,historical,(historical*(1+planGrowthRate)).toFixed(2),monthSales.get(next)]);
  }
  writeCsv(out,'plan',['Store','MonthKey','Base2014','PlanSales','ComparableActual'],plan);
  writeCsv(out,'dataset_info',['Dataset'],[[source?'Official Kaggle competition data':'Generated Rossmann-style demo']]);
}

export function adherence(out) {
  const random=generator(91352);
  const days=calendar(out,'2026-10-05','2026-11-08');
  const teams=['Harbor','Juniper','Maple','Summit'], rows=[],agents=[], intervals=[];
  for (let i=0;i<48;i++) {
    const hh=String(Math.floor(i/2)).padStart(2,'0'), mm=i%2?'30':'00';
    intervals.push([i,hh+':'+mm,hh+':00',Math.floor(i/2)]);
  }
  for(let a=1;a<=72;a++) {
    const teamIndex=Math.floor((a-1)/18), team=teams[teamIndex];
    agents.push([a,'Agent '+String(a).padStart(3,'0'),team,team.toLowerCase()+'.lead@example.com']);
    const propensity=0.025+random()*0.04;
    for(const [d,, , , , weekday] of days) {
      if((weekday+(a%7))%7>=5) continue;
      const start=15+(a%5);
      for(let i=0;i<18;i++) {
        const interval=start+i;
        const scheduled=i===7||i===8?'Meal':i===3||i===13?'Break':i===11&&a%5===0?'Coaching':'Phone';
        const misalignment=propensity+0.025*teamIndex+0.11*(interval>=24&&interval<=26)+0.03*(weekday===1);
        const misses=random()<misalignment;
        const actual=misses?(scheduled==='Phone'?(random()<0.52?'Admin':'Break'):(random()<0.8?'Phone':'Admin')):scheduled==='Phone'&&random()<0.12?'Idle':scheduled;
        const paid=scheduled==='Meal'?0:30;
        const conforms=actual===scheduled||scheduled==='Phone'&&actual==='Idle';
        const deviation=conforms?Math.floor(random()*(random()<0.92?6:12)):30;
        const adhered=conforms&&deviation<=5?30:0;
        rows.push([a,d,interval,scheduled,actual,30,30,paid,deviation,adhered,conforms?30:0,paid&&actual==='Phone'?30:0,paid&&actual==='Idle'?30:0,paid&&['Coaching','Admin','Break','Meal'].includes(actual)?30:0]);
      }
    }
  }
  writeCsv(out,'dim_agent',['AgentKey','Agent','Team','LeadUPN'],agents);
  writeCsv(out,'dim_interval',['IntervalKey','Interval','Hour','HourSort'],intervals);
  writeCsv(out,'dim_status',['Status','StatusGroup'],[['Phone','Productive'],['Idle','Idle'],['Coaching','Shrinkage'],['Admin','Shrinkage'],['Break','Shrinkage'],['Meal','Shrinkage']]);
  writeCsv(out,'fact_interval_status',['AgentKey','Date','IntervalKey','ScheduledStatus','ActualStatus','ScheduledMinutes','ActualMinutes','PaidMinutes',
    'DeviationMinutes','AdheredMinutes','ConformedMinutes','ProductiveMinutes','IdleMinutes','ShrinkageMinutes'],rows);
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const [kind,source,out] = process.argv.slice(2);
  const output=out??path.resolve('data');
  if(kind==='olist'&&source) olist(source,output);
  else if(kind==='rossmann') rossmann(source==='demo'?null:source,output);
  else if(kind==='adherence') adherence(output);
  else throw Error('Usage: node prepare.mjs olist|rossmann|adherence <source folder or demo> <output folder>');
}
