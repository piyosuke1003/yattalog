const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const ui=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
for(const [,code] of ui.matchAll(/<script>([\s\S]*?)<\/script>/g))new vm.Script(code);
assert(!/gmail\.com|@group\.calendar|AKfy|script\.google\.com|AndroidLog|piyosuke/.test(ui.replace('https://github.com/piyosuke1003/yattalog/releases/latest/download/Yattalog.apk','')));
const js=fs.readFileSync(require('node:path').join(__dirname,'../calendar-v1.js'),'utf8');
const eventMap=new Map(),writes=[],requests=[];
let account='owner',collision=false;
const mockGoogle={accounts:{oauth2:{hasGrantedAllScopes:()=>true,initTokenClient:args=>({requestAccessToken:()=>args.callback({access_token:'TEST',expires_in:3600})})}}};
const mockFetch=async(url,opts)=>{
  requests.push([url,opts.method||'GET']);
  if(url.includes('calendarList'))return Response.json(account==='owner'?{items:[{id:'personal',primary:true,summary:'main'},{id:'exact',summary:'やったこと リスト'}]}:{items:[]});
  if(opts.method==='POST'){let e=JSON.parse(opts.body);writes.push(e);if(eventMap.has(e.id)||collision)return new Response('',{status:409});eventMap.set(e.id,e);return Response.json(e)}
  let found=eventMap.get(url.split('/').pop());return found?Response.json(found):new Response('',{status:404})
};
const ctx={window:{google:mockGoogle},google:mockGoogle,navigator:{onLine:true},URLSearchParams,TextEncoder,crypto:require('node:crypto').webcrypto,fetch:mockFetch,Date,Promise,Error};
vm.createContext(ctx);vm.runInContext(js,ctx);(async()=>{
const args=['試験',Date.UTC(2026,10,23,5),Date.UTC(2026,10,23,6)];await ctx.writeRecord(...args);await ctx.writeRecord(...args);
assert.equal(eventMap.size,1);assert.equal(writes[0].summary,'試験');assert.equal(writes[1].id,writes[0].id);
account='other';vm.runInContext("selectedCalendar='';",ctx);await assert.rejects(ctx.writeRecord(...args),/見つかりません/);
ctx.navigator.onLine=false;await assert.rejects(ctx.writeRecord(...args),/オフライン/);
console.log('PASS scripts, public data check, calendar lookup, retry, missing target, offline');
})().catch(e=>{console.error(e);process.exitCode=1});
