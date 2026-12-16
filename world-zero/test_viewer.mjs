import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { sep, resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const input=resolve(process.argv[2]??'build/ORIGINS-Quebrada-Ciega.html');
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
 await cdp('Runtime.enable');await cdp('Page.enable');await cdp('Page.navigate',{url:pathToFileURL(input).href});
 for(let i=0;i<60;i++){if(await run('document.readyState==="complete"&&typeof W!=="undefined"'))break;await wait(100);}
 assert.equal(await run('document.scripts.length'),1,'HTML is a single offline script');
 assert.deepEqual(await run('[x,z,stage]'),[39.5,112.5,0]);
 await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'w',code:'KeyW'});await wait(700);
 await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'w',code:'KeyW'});
 assert.ok((await run('z'))<111,'W keyboard drives actual movement');
 const walk=expr=>run(`(()=>{
  for(const [X,Z] of (${expr})){
   const u=X+.5,v=Z+.5,initial=Math.hypot(x-u,z-v);
   for(let i=0;i<Math.ceil(initial/.18)+28;i++){
    const a=u-x,b=v-z,d=Math.hypot(a,b);
    if(d<.11)break;
    move(a*Math.min(1,.18/d),b*Math.min(1,.18/d));
   }
   if(Math.hypot(x-u,z-v)>.26)throw Error("blocked "+[x,z,h,X,Z]);
  }
  return [x,z,h];
 })()`);
 const act=async expected=>{const result=await run('document.querySelector("#action").click();stage');assert.equal(result,expected);};
 const snap=async name=>{await run('eye=h+2.62;paint()');const r=await cdp('Page.captureScreenshot',{format:'png'});await writeFile(join(preview,name+'.png'),Buffer.from(r.data,'base64'));};
 await walk('[[39,112]]');await snap('01-refugio');
 await walk('W.routes.refuge.slice(0,W.routes.refuge.findIndex(v=>v[1]===94)+1)');await act(1);
 await walk('W.routes.refuge.slice(W.routes.refuge.findIndex(v=>v[1]===94)).concat(W.routes.river)');
 await walk('[[52,30],[76,30],[79,30]]');
 await walk('W.routes.east.slice(0,W.routes.east.findIndex(v=>v[0]===83&&v[1]===41)+1)');
 await act(2);
 await run('yaw=Math.PI/2;pitch=.01');await snap('02-galeria');
 await walk('W.routes.east.slice(W.routes.east.findIndex(v=>v[0]===83&&v[1]===41))');
 await act(3);
 assert.equal(await run('at(61,55,75)'),await run('index.spruce_planks'));
 await walk('W.routes.east.slice(W.routes.east.findIndex(v=>v[0]===83&&v[1]===41)).reverse()');
 await walk('W.routes.east_return');
 await walk('[[74,75],[53,75],[51,75]]');
 await walk('W.routes.west_return.concat(W.routes.refuge.slice().reverse().filter(v=>v[1]<=94))');
 await act(4);
 await run('document.querySelector("#atlas").click()');await snap('03-plano-opcional');
 assert.deepEqual(errors,[]);
 console.log('Chromium offline: real keyboard, physical route traversal, 4 interactions, restored bridge and return to refuge all passed.');
}finally{
 if(ws)ws.close();
 proc.kill();
 await new Promise(res=>{if(proc.exitCode!==null)res();else proc.once('exit',res);});
 await rm(profile,{recursive:true,force:true,maxRetries:3,retryDelay:100});
}
