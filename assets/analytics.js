/* Site-owner analytics only. No public counter query, graph, or visit cache. */
(function(){
"use strict";
const KEY="rgw-analytics-disabled";
const script=document.currentScript;
if(!script)return;
const production=location.protocol==="https:"&&location.hostname==="cropcoder.github.io"&&location.pathname.startsWith("/RGW/");
if(!production)return;
function excluded(){
  if(navigator.globalPrivacyControl===true||navigator.doNotTrack==="1"||navigator.doNotTrack==="yes"||window.doNotTrack==="1")return true;
  try{return localStorage.getItem(KEY)==="1"}catch(e){return true}
}
try{localStorage.removeItem("rgw-public-traffic-cropcoder")}catch(e){}
if(excluded())return;
if(window.__rgwGoatCounterLoaded||document.querySelector("script[data-goatcounter]"))return;
fetch(new URL("../traffic.json",script.src).href,{cache:"no-cache",credentials:"same-origin",referrerPolicy:"no-referrer"})
.then(r=>{if(!r.ok)throw Error("Analytics config unavailable");return r.json()})
.then(c=>{
  if(!c||c.configured!==true||c.site_code!=="cropcoder"||excluded())return;
  if(window.__rgwGoatCounterLoaded||document.querySelector("script[data-goatcounter]"))return;
  window.__rgwGoatCounterLoaded=true;
  const s=document.createElement("script");
  s.async=true;s.src="https://gc.zgo.at/count.js";s.referrerPolicy="no-referrer";
  s.setAttribute("data-goatcounter","https://cropcoder.goatcounter.com/count");
  s.setAttribute("data-goatcounter-settings",JSON.stringify({path:location.pathname,referrer:"",no_events:true}));
  document.head.appendChild(s);
}).catch(()=>{});
})();
