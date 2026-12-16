import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { sep, resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const input=resolve(process.argv[2]??'preview/ORIGINS-Atlas.html');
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

 await cdp('Runtime.enable');await cdp('Page.enable');await cdp('Network.enable');
 const requested=[];
 ws.addEventListener('message', e=>{const d=JSON.parse(e.data);if(d.method==='Network.requestWillBeSent')requested.push(d.params.request.url)});
 await cdp('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
 await cdp('Page.navigate',{url:pathToFileURL(input).href});
 for(let i=0;i<60;i++){if(await run('document.readyState==="complete"&&typeof A!=="undefined"'))break;await wait(100);}
 assert.deepEqual(await run('[A.width,A.depth]'),[144,128]);
 assert.deepEqual(await run('A.markers.filter(m=>m.layer==="dungeons").map(m=>[m.id,m.x,m.z,m.y])'),[['boca_galeria_servicio',89,42,58]],'use the accessible entrance, not the internal counterweight');
 assert.ok((await run('document.querySelectorAll(".poi-list button").length'))>=9);
 assert.equal(await run('A.markers.filter(m=>m.draft&&m.layer==="hunts").length'),2);
 assert.equal(await run('A.markers.filter(m=>m.draft&&m.layer==="resources").length'),3);
 // Wheel is anchored at cursor and keyboard updates camera using the same state.
 assert.equal(await run('document.querySelector("footer a").getAttribute("href")'),"./ORIGINS-Quebrada-Ciega-Encuentro.html");
 const [x,y,sx,sz,old]=await run('(()=>{const r=canvas.getBoundingClientRect(), x=r.left+180,z=r.top+180;return [x,z,(180-ox)/scale,(180-oz)/scale,scale]})()');
 await cdp('Input.dispatchMouseEvent',{type:'mouseWheel',x,y,deltaX:0,deltaY:-220});
 await wait(100);
 assert.ok((await run('scale'))>old);
 const centre=await run('[(180-ox)/scale,(180-oz)/scale]');
 assert.ok(Math.abs(centre[0]-sx)<0.1&&Math.abs(centre[1]-sz)<0.1);
 const px=await run('canvas.focus();ox');
 await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'ArrowRight',code:'ArrowRight'});
 await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'ArrowRight',code:'ArrowRight'});
 assert.ok((await run('ox'))<px);
 const before=await run('ox');
 await cdp('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
 await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:x+47,y:y+17,buttons:1});
 await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',x:x+47,y:y+17,button:'left',clickCount:1});
 assert.ok((await run('ox'))>before);
 await cdp('Input.dispatchMouseEvent',{type:'mouseMoved',x:x+101,y:y+80,button:'none'});
 await wait(130);assert.match(await run('el("coords").textContent'),/X [0-9]+ · Z [0-9]+ · Y terreno [0-9]+/);
 const [mx,mz]=await run('(()=>{const r=mini.getBoundingClientRect();return [r.left+20,r.top+20]})()');
 const xmin=await run('ox');
 await cdp('Input.dispatchMouseEvent',{type:'mousePressed',x:mx,y:mz,button:'left',clickCount:1});
 await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',x:mx,y:mz,button:'left',clickCount:1});
 assert.notEqual(await run('ox'),xmin);
 await run('el("layer-hunts").click();el("layer-drafts").click()');
 assert.equal(await run('normMarks().filter(m=>m.layer==="hunts").length'),2);
 await run('document.querySelector("[data-poi=reed_bench_watch]").click()');
 assert.match(await run('el("detail").textContent'),/no activa/);
 await run('el("layer-hunts").click()');
 assert.equal(await run('chosen'),null);
 await run('el("reset").click();el("layer-drafts").click();document.querySelector("[data-poi=boca_galeria_servicio]").click();el("reset").click()');
 await wait(180);
 const snap=async name=>{const r=await cdp('Page.captureScreenshot',{format:'png'});await writeFile(join(preview,name+'.png'),Buffer.from(r.data,'base64'));};
 await snap('atlas-escritorio');
 await run('el("roadTab").click()');
 assert.deepEqual(await run('[el("local").hidden,el("road").hidden,document.querySelectorAll(".tier").length]'),[true,false,9]);
 assert.match(await run('el("road").textContent'),/No construido/);
 await snap('atlas-plan');
 await run('el("localTab").click()');
 await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true,screenWidth:390,screenHeight:844});
 await cdp('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:2});
 await wait(300);assert.ok((await run('document.documentElement.scrollWidth'))<=392);
 const [tx,tz,s]=await run('(()=>{const r=canvas.getBoundingClientRect();return [r.left+100,r.top+180,scale]})()');
 await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:tx,y:tz,id:1},{x:tx+55,y:tz,id:2}]});
 await cdp('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:tx-12,y:tz,id:1},{x:tx+80,y:tz,id:2}]});
 await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 assert.ok((await run('scale'))>s);
 assert.ok(await run('(()=>[1,cw/2,cw-1].every(x=>{const [s,r]=pinLabel("Etiqueta móvil de prueba deliberadamente más larga que toda la pantalla del atlas, con más información aún",x,40);return r[0]>=4&&r[0]+r[2]<=cw-4&&s.endsWith("…");}))()'));
 await snap('atlas-movil');
 assert.deepEqual(errors,[]);
 assert.deepEqual(requested.filter(x=>/^https?:/.test(x)),[]);
 console.log('Chromium offline: wheel anchored to cursor, drag, keyboard, terrain coordinates, minimap, filters/status, nine planned dungeons, and mobile pinch passed.');
}finally{
 if(ws)ws.close();proc.kill();
 await new Promise(res=>{if(proc.exitCode!==null)res();else proc.once('exit',res);});
 await rm(profile,{recursive:true,force:true,maxRetries:3,retryDelay:100});
}
