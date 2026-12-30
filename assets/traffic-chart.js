/* RGW shared seven-day UTC traffic history. No external chart library. */
(function(){
"use strict";
const SVG="http://www.w3.org/2000/svg", DAY=86400000, FOUR_HOURS=14400000;
const SITE="cropcoder", COUNTER="https://cropcoder.goatcounter.com", CACHE="rgw-public-traffic-"+SITE;
const dateISO=d=>d.toISOString().slice(0,10);
function daysUTC(now=new Date()){const today=new Date(now);today.setUTCHours(0,0,0,0);return Array.from({length:7},(_,i)=>dateISO(new Date(today.getTime()-(7-i)*DAY)))}
function count(value){if(typeof value==="number"&&Number.isSafeInteger(value)&&value>=0)return value;if(typeof value==="string"&&/^\d+(?:[,\u00a0\u202f ]\d{3})*$/.test(value.trim())){const n=Number(value.replace(/[^0-9]/g,""));if(Number.isSafeInteger(n))return n}throw Error("Invalid count")}
function clean(rows,dates){const map=new Map();if(!Array.isArray(rows))return map;for(const row of rows){if(!row||!dates.includes(row.date))continue;try{map.set(row.date,count(row.views))}catch(e){}}return map}
function element(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function svg(tag,attrs,text){const e=document.createElementNS(SVG,tag);for(const [k,v] of Object.entries(attrs||{}))e.setAttribute(k,String(v));if(text!==undefined)e.textContent=text;return e}
function clear(e){while(e.firstChild)e.removeChild(e.firstChild)}
function init(){const root=document.querySelector(".rgw-traffic[data-traffic-config]");if(!root||root.dataset.trafficInitialized==="true")return;root.dataset.trafficInitialized="true";const meta=root.querySelector("#trafficMeta"),host=root.querySelector("#trafficChart");if(!meta||!host)return;
const isZH=()=>document.documentElement.lang.toLowerCase().startsWith("zh"),t=(en,zh)=>isZH()?zh:en,fmt=n=>new Intl.NumberFormat(isZH()?"zh-CN":"en-US").format(n);
const dates=daysUTC(),last=dates[6];let config=null,status="loading",visible=false,started=false,providerUnavailable=false;
let values=new Map(),origins=new Map(),snapshotDate=null,sourceLabel=null;
const fresh=()=>origins.size>0&&Array.from(origins.values()).every(x=>x==="live"||x==="cache");
function show(){clear(host);if(status==="loading"){meta.textContent=t("Loading traffic configuration…","正在加载统计配置…");return}
if(status==="disabled"){meta.textContent=t("Traffic statistics are not enabled. No counts are available.","访问统计尚未启用，暂无访问量数据。");return}
if(status==="error"){meta.textContent=t("Traffic configuration could not be loaded; no counts are available.","访问统计配置暂不可读取，无法报告访问量。");return}
const available=dates.filter(d=>values.has(d)),missing=7-available.length;
let msg=t("GoatCounter · UTC · ","GoatCounter · UTC · ")+dates[0]+" – "+last;
if(status==="fetching")msg+=" · "+t("Refreshing public counts…","正在更新公开计数…");
else if(!started)msg+=" · "+t("Counts refresh when this section becomes visible.","进入该区域后更新计数。");
if(providerUnavailable)msg+=" · "+t("Public counter partly or fully unavailable.","公开计数部分或全部不可用。");
if(available.length&&(!fresh()||Array.from(origins.values()).includes("snapshot")))msg+=" · "+t("Includes previously reported snapshot values","含先前已报告的快照值")+(snapshotDate?" ("+snapshotDate+")":"")+".";
if(!available.length){msg+=" · "+t("No valid values for this period yet.","本时段暂无有效统计值。");if(snapshotDate)msg+=" "+t("Last snapshot: ","最近快照：")+snapshotDate+"."}
else if(missing)msg+=" · "+t(missing+" dates missing.",missing+" 个日期缺失。");
meta.textContent=msg;
const summary=element("div",undefined,"rgw-traffic-summary"),reported=available.map(d=>values.get(d));
if(reported.length){let total=reported.reduce((a,b)=>a+b,0),peak=Math.max(...reported);if(Number.isSafeInteger(total)){const a=element("span");a.append(element("strong",fmt(total)),document.createTextNode(" "+(missing?t("reported visits (partial)","已报告访问量（不完整）"):t("visits in 7 days","7日访问量"))));summary.appendChild(a)}const b=element("span");b.append(element("strong",fmt(peak)),document.createTextNode(" "+t("peak reported daily visits","已报告单日最高访问量")));summary.appendChild(b);host.appendChild(summary)}
const readout=element("p",t("Select or hover a reported point to inspect its date and value.","聚焦或悬停已报告数据点以查看日期和访问量。"),"rgw-traffic-readout");readout.setAttribute("aria-live","polite");
if(available.length){const width=Math.max(300,Math.min(850,Math.round(host.clientWidth||640))),height=width<390?184:206;
const left=width<390?47:56,right=18,top=19,bottom=height-29,plotW=width-left-right,plotH=bottom-top;
const axisFmt=n=>n>=10000?new Intl.NumberFormat(isZH()?"zh-CN":"en-US",{notation:"compact",maximumFractionDigits:1}).format(n):fmt(n);
const high=Math.max(1,...reported),target=high/4,power=Math.pow(10,Math.floor(Math.log10(target))),ratio=target/power,step=Math.max(1,(ratio<=1?1:ratio<=2?2:ratio<=5?5:10)*power),maxY=Math.max(step,Math.ceil(high/step)*step);
const x=i=>left+i*plotW/6,y=n=>bottom-(n/maxY)*plotH;
const chart=svg("svg",{viewBox:"0 0 "+width+" "+height,width:"100%",role:"group","aria-label":t("Daily visits line chart for seven completed UTC days","最近7个完整UTC日期的日访问量曲线图"),class:"rgw-traffic-svg"});
chart.appendChild(svg("title",{},t("Daily visits: "+dates[0]+" to "+last,"日访问量："+dates[0]+" 至 "+last)));
for(let n=0;n<=maxY+1e-9;n+=step){const yy=y(n);chart.appendChild(svg("line",{x1:left,y1:yy,x2:width-right,y2:yy,class:n===0?"rgw-chart-axis":"rgw-chart-grid"}));chart.appendChild(svg("text",{x:left-7,y:yy+4,"text-anchor":"end",class:"rgw-chart-label"},axisFmt(n)))}
chart.appendChild(svg("line",{x1:left,y1:top,x2:left,y2:bottom,class:"rgw-chart-axis"}));
dates.forEach((d,i)=>{let xx=x(i);chart.appendChild(svg("line",{x1:xx,y1:bottom,x2:xx,y2:bottom+4,class:"rgw-chart-axis"}));chart.appendChild(svg("text",{x:xx,y:bottom+18,"text-anchor":"middle",class:"rgw-chart-label"},d.slice(5)));if(i>0&&values.has(d)&&values.has(dates[i-1]))chart.appendChild(svg("line",{x1:x(i-1),y1:y(values.get(dates[i-1])),x2:xx,y2:y(values.get(d)),class:"rgw-chart-line"}))});
dates.forEach((d,i)=>{if(!values.has(d))return;const n=values.get(d),xx=x(i),yy=y(n),label=d+" · "+fmt(n)+" "+t("visits","次访问");
const point=svg("circle",{cx:xx,cy:yy,r:4.5,class:"rgw-chart-point",tabindex:0,role:"img","aria-label":label});point.appendChild(svg("title",{},label));const update=()=>{readout.textContent=label+(origins.get(d)==="snapshot"?" · "+t("reported snapshot","先前快照"):"")};point.addEventListener("mouseenter",update);point.addEventListener("focus",update);point.addEventListener("click",update);chart.appendChild(point)});
host.append(chart,readout)}
const details=element("details",undefined,"rgw-traffic-table"),caption=element("summary",t("Daily values and missing dates","每日数值与缺失日期"));details.appendChild(caption);
const table=element("table"),thead=element("thead"),hrow=element("tr");for(const label of [t("UTC date","UTC日期"),t("Visits","访问量"),t("Source status","数据状态")]){const th=element("th",label);th.scope="col";hrow.appendChild(th)}thead.appendChild(hrow);table.appendChild(thead);const tbody=element("tbody");for(const d of dates){const tr=element("tr"),origin=origins.get(d),state=origin==="live"?t("Public counter","公开计数"):origin==="cache"?t("Cached counter","缓存计数"):origin==="snapshot"?t("Reported snapshot","先前快照"):t("Unavailable","不可用");tr.append(element("td",d),element("td",values.has(d)?fmt(values.get(d)):"—"),element("td",state));tbody.appendChild(tr)}table.appendChild(tbody);details.appendChild(table);host.appendChild(details)
}
function tracker(){if(window.__rgwGoatCounterLoaded||document.querySelector('script[data-goatcounter]'))return;window.__rgwGoatCounterLoaded=true;const s=document.createElement("script");s.async=true;s.src="https://gc.zgo.at/count.js";s.setAttribute("data-goatcounter",COUNTER+"/count");document.head.appendChild(s)}
function adopt(rows,origin){const map=clean(rows,dates);for(const [d,n] of map){values.set(d,n);origins.set(d,origin)}return map}
async function refresh(){if(started||!visible||!config||status==="disabled"||status==="error")return;started=true;
try{const c=JSON.parse(localStorage.getItem(CACHE)||"null");const age=c?Date.now()-c.at:Infinity;if(c&&c.last===last&&Number.isFinite(age)&&age>=0&&age<FOUR_HOURS&&Array.isArray(c.days)){adopt(c.days,"cache");providerUnavailable=c.partial===true;status="ready";show();return}}catch(e){}
status="fetching";show();const found=[];let failed=false;
for(let i=0;i<dates.length;i++){const d=dates[i];try{const url=new URL(COUNTER+"/counter/TOTAL.json");url.searchParams.set("start",d);url.searchParams.set("end",d);const res=await fetch(url.href,{credentials:"omit",referrerPolicy:"no-referrer",cache:"default"});if(!res.ok)throw Error("Counter unavailable");const body=await res.json();const n=count(body.count);found.push({date:d,views:n});values.set(d,n);origins.set(d,"live")}catch(e){failed=true}if(i<dates.length-1)await new Promise(r=>setTimeout(r,400))}
providerUnavailable=failed;status="ready";try{localStorage.setItem(CACHE,JSON.stringify({last,at:Date.now(),days:found,partial:failed}))}catch(e){}show()
}
if(typeof IntersectionObserver==="function"){const io=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){visible=true;io.disconnect();refresh()}});io.observe(root)}else{
const check=()=>{if(visible)return;const r=root.getBoundingClientRect();if(r.bottom>0&&r.top<window.innerHeight){visible=true;window.removeEventListener("scroll",check);window.removeEventListener("resize",check);refresh()}};window.addEventListener("scroll",check,{passive:true});window.addEventListener("resize",check);check()}
window.addEventListener("rgw:language",show);
let width=host.clientWidth;if(typeof ResizeObserver==="function")new ResizeObserver(()=>{if(Math.abs(host.clientWidth-width)>8){width=host.clientWidth;show()}}).observe(host);
show();
fetch(root.dataset.trafficConfig||"traffic.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw Error("Traffic configuration unavailable");return r.json()}).then(d=>{
if(!d||typeof d.configured!=="boolean")throw Error("Invalid configuration");
if(!d.configured||d.site_code!==SITE){status="disabled";show();return}
config=d;snapshotDate=typeof d.updated_at==="string"&&d.updated_at?d.updated_at:null;adopt(d.days,"snapshot");status="ready";tracker();show();refresh()
}).catch(()=>{status="error";show()});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();