import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { sep, resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const input=resolve(process.argv[2]??'build/ORIGINS-Quebrada-Ciega-Encuentro.html');
const preview=resolve(process.argv[3]??'build');
const profile=await mkdtemp(tmpdir()+sep+'origins-zero-chromium-');
const proc=spawn(process.env.CHROMIUM??'chromium',['--headless','--no-sandbox','--disable-gpu',
  '--disable-background-networking','--remote-debugging-port=0','--allow-file-access-from-files',
  '--window-size=1150,760','--user-data-dir='+profile,'about:blank'],{stdio:'ignore'});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
let ws;
try{
 let port;
 for(let i=0;i<120;i++){
  try{port=(await readFile(join(profile,'DevToolsActivePort'),'utf8')).split('\n')[0];break;}
  catch{await wait(100);}
 }
 if(!port)throw new Error('Chromium debugging port missing');
 const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
 ws=new WebSocket(targets.find(x=>x.type==='page').webSocketDebuggerUrl);
 await new Promise((res,rej)=>{ws.addEventListener('open',res,{once:true});ws.addEventListener('error',rej,{once:true});});
 let next=0;const callbacks=new Map(),errors=[];
 ws.addEventListener('message',e=>{const m=JSON.parse(e.data);
  if(m.method==='Runtime.exceptionThrown')errors.push(m.params.exceptionDetails.text);
  if(m.id&&callbacks.has(m.id)){
    const c=callbacks.get(m.id);callbacks.delete(m.id);
    if(m.error)c.rej(Error(JSON.stringify(m.error)));else c.res(m.result);
  }
 });
 const cdp=(method,params={})=>new Promise((res,rej)=>{const id=++next;callbacks.set(id,{res,rej});ws.send(JSON.stringify({id,method,params}));});
 const run=async expression=>{
  const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
  if(r.exceptionDetails)throw Error(r.result.description||r.exceptionDetails.text);return r.result.value;
 };
 await cdp('Page.enable');await cdp('Runtime.enable');
 const loadPage=async()=>{
  await cdp('Page.navigate',{url:pathToFileURL(input).href});
  for(let i=0;i<60;i++){
   try{if(await run('document.readyState==="complete"&&typeof QC!=="undefined"'))return;}catch{}
   await wait(100);
  }
  throw Error('Encounter page did not initialize');
 };
 await loadPage();
 assert.equal(await run('document.scripts.length'),1,'HTML is a single offline script');
 assert.deepEqual(await run('[x,z,QC.state.phase]'),[39.5,112.5,0]);
 assert.ok(await run('QC.enabled()'), 'Chromium supports the session save');
 await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'w',code:'KeyW'});await wait(450);
 await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'w',code:'KeyW'});
 assert.ok((await run('z'))<112,'W keyboard uses actual movement');
 const walk=expr=>run('(()=>{for(const [X,Z] of ('+expr+')){'+
 'const u=X+.5,v=Z+.5,initial=Math.hypot(x-u,z-v);'+
 'for(let i=0;i<Math.ceil(initial/.18)+28;i++){const a=u-x,b=v-z,d=Math.hypot(a,b);if(d<.10)break;'+
 'move(a*Math.min(1,.18/d),b*Math.min(1,.18/d));QC.update(performance.now(),currentPos(),sayQC);}'+
 'if(Math.hypot(x-u,z-v)>.25)throw Error("blocked "+[x,z,h,X,Z]);}return [x,z,h]})()');
 const act=async expected=>{const result=await run('document.querySelector("#action").click();QC.state.phase');assert.equal(result,expected);};
 const snap=async name=>{await run('eye=h+2.62;paint()');const r=await cdp('Page.captureScreenshot',{format:'png'});await writeFile(join(preview,name+'.png'),Buffer.from(r.data,'base64'));};
 const phase=async s=>{
  for(let t=0;t<108;t++){
   if(await run('QC.state.phase')===s)return;
   await wait(100);
  }
  throw Error('Did not reach phase '+s+'; current '+await run('QC.state.phase'));
 };
 const towardGuide='W.routes.refuge.slice(0,W.routes.refuge.findIndex(v=>v[1]===94)+1)';
 const towardSurvey='W.routes.east.slice(0,W.routes.east.findIndex(v=>v[0]===83&&v[1]===41)+1)';
 const towardLever='W.routes.east.slice(W.routes.east.findIndex(v=>v[0]===83&&v[1]===41))';
 await walk(towardGuide);await act(1);
 async function toSurvey(){
  await walk('W.routes.refuge.slice(W.routes.refuge.findIndex(v=>v[1]===94)).concat(W.routes.river)');
  await walk('[[52,30],[76,30],[79,30]]');await walk(towardSurvey);
 }
 await toSurvey();await act(2);
 await walk(towardLever);await act(2); // Cannot pull it before teaching/applying.
 assert.equal(await run('QC.state.deck'),false);
 await walk('[[97,42],[97,43]]');await act(3);
 await phase(2); // Actual 8-second failure standing outside shelter; no global failure.
 assert.equal(await run('QC.state.deck'),false);
 await act(3);
 await walk('[[98,43],[99,43],[99,44],[99,45]]');
 assert.equal(await run('Math.floor(z)'),45);
 await run('yaw=Math.PI/2;pitch=.01');await snap('01-repisa');
 await phase(4); // Real frame-clock resolution, not patched timers.
 await walk('[[99,44],[99,43],[100,43],[101,43],[101,42]]');await act(5);
 assert.equal(await run('at(61,55,75)'),await run('index.spruce_planks'));
 assert.equal(await run('QC.state.crossed'),false);
 await loadPage(); // Browser-only session persistence recreates bridge but not traversal.
 assert.deepEqual(await run('[Math.floor(z),QC.state.phase,QC.state.deck,QC.state.crossed]'),[112,5,true,false]);
 await walk(towardGuide);await act(5); // Already-open bridge is not proof of traversing it.
 await toSurvey();await walk('W.routes.east_return');
 await walk('[[73,75],[61,75],[53,75],[51,75]]');
 assert.equal(await run('QC.state.crossed'),true);
 await walk('W.routes.west_return.concat(W.routes.refuge.slice().reverse().filter(v=>v[1]<=94))');
 await act(6);
 await snap('02-parte-cerrado');
 assert.deepEqual(errors,[]);
 console.log('Chromium offline: walked actual route; refused early lever; real failure/retry and shelter; bridge persisted; required east–center–west crossing; closed personal report.');
}finally{
 if(ws)ws.close();
 proc.kill();
 await new Promise(res=>{if(proc.exitCode!==null)res();else proc.once('exit',res);});
 await rm(profile,{recursive:true,force:true,maxRetries:3,retryDelay:100});
}

