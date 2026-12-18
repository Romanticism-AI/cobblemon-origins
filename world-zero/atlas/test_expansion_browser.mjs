/* Open the extracted Atlas via file:// in disposable desktop/mobile Chromium. */
import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {mkdtemp,readFile,rm,writeFile} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {once} from 'node:events'
import {setTimeout as delay} from 'node:timers/promises'

const [folder,preview,scope]=process.argv.slice(2)
const winnow=scope==='--with-winnow'
const firedrain=scope==='--with-firedrain'||winnow
const rainwake=scope==='--with-rainwake'||firedrain
const slagveil=scope==='--with-slagveil'||rainwake
const kettlecut=scope==='--with-kettlecut'||slagveil
const leegrass=scope==='--with-leegrass'||kettlecut
const outwash=scope==='--with-outwash'||leegrass
const gust=scope==='--with-gustbreak'||outwash
const slate=scope==='--with-slatewake'||gust
assert.ok(scope===undefined||slate,'unknown tested scope')
assert.ok(folder,'usage: node test_expansion_browser.mjs EXTRACTED_ATLAS [SCREENSHOT]')
const temp=await mkdtemp(join(tmpdir(),'origins-atlas-browser.'))
const chrome=spawn(process.env.ORIGINS_CHROMIUM||'chromium',['--headless','--no-sandbox',
  '--disable-background-networking','--disable-component-update','--no-first-run',
  '--remote-debugging-port=0','--user-data-dir='+temp,'about:blank'],{stdio:'ignore'})
let socket
async function until(fn,desc) {
  const deadline=Date.now()+15000
  do { const valid=await fn().catch(()=>null); if(valid) return valid; await delay(80) } while(Date.now()<deadline)
  throw Error('Timeout: '+desc)
}
try {
  const port=(await until(()=>readFile(join(temp,'DevToolsActivePort'),'utf8'),'Chromium devtools')).trim().split('\n')[0]
  const [page]=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()
  socket=new WebSocket(page.webSocketDebuggerUrl)
  await once(socket,'open')
  let count=0
  const waiting=new Map(), errors=[]
  socket.addEventListener('message',e=>{
    const d=JSON.parse(e.data)
    if(d.method==='Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.text)
    if(d.id&&waiting.has(d.id)) {
      const [yes,no]=waiting.get(d.id); waiting.delete(d.id)
      if(d.error) no(Error(d.error.message)); else yes(d.result)
    }
  })
  const cdp=(method,params={})=>new Promise((yes,no)=>{
    const id=++count;waiting.set(id,[yes,no]);socket.send(JSON.stringify({method,params,id}))
  })
  const evaluate=async expression=>{
    const r=await cdp('Runtime.evaluate',{expression,returnByValue:true})
    if(r.exceptionDetails) throw Error(r.exceptionDetails.text)
    return r.result.value
  }
  await cdp('Runtime.enable')
  await cdp('Network.enable')
  await cdp('Network.setBlockedURLs',{urls:['http://*','https://*']})
  await cdp('Emulation.setDeviceMetricsOverride',{width:1440,height:930,deviceScaleFactor:1,mobile:false})
  await cdp('Page.navigate',{url:pathToFileURL(resolve(folder,'index.html')).href})
  await until(()=>evaluate('document.querySelector("#probe")?.textContent.includes("Move over")'),'offline Anvil probe decoded')
  const data=await evaluate('({columns:ORIGINS.dataColumns, names:ORIGINS.fields.map(p=>p.name), native:ORIGINS.authoredColumnsByRealm})')
  assert.deepEqual(data,{columns:winnow?835406:firedrain?831786:rainwake?828925:slagveil?817221:kettlecut?801982:leegrass?790087:outwash?783437:gust?768381:slate?732741:683332,names:['Rimefold Basin','Splitreed Backwater','Kilnward Fumarole Basin',...(slate?['Slatewake Basin']:[]),...(gust?['Gustbreak Moor']:[]),...(outwash?['Cistern Outwash']:[]),...(leegrass?['Leegrass Common']:[]),...(kettlecut?['Kettlecut Reach']:[]),...(slagveil?['Slagveil Ravine']:[]),...(rainwake?['Rainwake Scarp']:[]),...(firedrain?['Firedrain Saddle']:[]),...(winnow?['Winnow Hollow']:[])],
    native:{articuno:winnow?269668:kettlecut?266048:slate?254153:204744,zapdos:rainwake?274130:leegrass?262426:gust?255776:220136,moltres:firedrain?273662:slagveil?270801:outwash?255562:240506,neutral:17946}})
  const pexpr="document.querySelector('#list button')"
  const reps=[['rimefold','Rimefold Basin'],['splitreed','Splitreed Backwater'],['kilnward','Kilnward Fumarole Basin']]
  if(slate)reps.push(['slatewake','Slatewake Basin'])
  if(gust)reps.push(['gustbreak','Gustbreak Moor'])
  if(outwash)reps.push(['cistern outwash','Cistern Outwash'])
  if(leegrass)reps.push(['leegrass','Leegrass Common'])
  if(kettlecut)reps.push(['kettlecut','Kettlecut Reach'])
  if(slagveil)reps.push(['slagveil','Slagveil Ravine'])
  if(rainwake)reps.push(['rainwake','Rainwake Scarp'])
  if(firedrain)reps.push(['firedrain','Firedrain Saddle'])
  if(winnow)reps.push(['winnow','Winnow Hollow'])
  for(const [needle,name] of reps){
    const detail=await evaluate(`(()=>{const q=document.querySelector('#search');q.value=${JSON.stringify(needle)};q.dispatchEvent(new Event('input')); ${pexpr}.click();return document.querySelector('#detail').textContent})()`)
    assert.ok(detail.startsWith(name)&&detail.includes('grounded-trail geometry'))
    assert.equal(await evaluate("document.querySelector('#list').childElementCount"),1)
    assert.ok(await until(()=>evaluate(`(()=>{const c=document.querySelector('canvas'),q=ORIGINS.fields.find(f=>f.name===${JSON.stringify(name)}),[x,z]=ORIGINS.origin,s=Number(c.dataset.zoom);return q.paths.flat().every(([a,,b])=>{const u=Number(c.dataset.x)+(a-x+.5)*s,v=Number(c.dataset.y)+(b-z+.5)*s;return u>7&&v>7&&u<c.clientWidth-7&&v<c.clientHeight-7})})()`),'fit both signed routes: '+name))
  }
  if(winnow){
    const ready=await until(()=>evaluate("Number(document.querySelector('canvas').dataset.illustratedMarkers)>0"),'exact reviewed glyph rendered at selected route')
    assert.ok(ready)
    await evaluate("document.querySelector('#glyphs').click()")
    assert.ok(await until(()=>evaluate("document.querySelector('canvas').dataset.illustratedMarkers==='0'"),'illustrations can be hidden without removing markers'))
    await evaluate("document.querySelector('#glyphs').click()")
  }
  if(preview){
    await delay(150)
    const png=Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64')
    assert.equal(png.subarray(1,4).toString(),'PNG');assert.ok(png.length>12000)
    await writeFile(preview,png)
  }
  await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
  await delay(220)
  await evaluate("(()=>{document.querySelector('#clear').click();const old=document.querySelector('#realm');old.value='zapdos';old.dispatchEvent(new Event('change'));return true})()")
  if(slagveil){
    const [key,realm,name]=winnow?['winnow','articuno','Winnow Hollow']:firedrain?['firedrain','moltres','Firedrain Saddle']:rainwake?['rainwake','zapdos','Rainwake Scarp']:['slagveil','moltres','Slagveil Ravine']
    await evaluate(`(()=>{const r=document.querySelector('#realm');r.value=${JSON.stringify(realm)};r.dispatchEvent(new Event('change'));const f=document.querySelector('#search');f.value=${JSON.stringify(key)};f.dispatchEvent(new Event('input'));document.querySelector('#list button').click();return true})()`)
    assert.ok(await until(()=>evaluate(`(()=>{const c=document.querySelector('canvas'),[a,z]=ORIGINS.origin,p=ORIGINS.fields.find(f=>f.name===${JSON.stringify(name)}),s=Number(c.dataset.zoom);return p.paths.flat().every(([x,,y])=>{let u=Number(c.dataset.x)+(x-a+.5)*s,v=Number(c.dataset.y)+(y-z+.5)*s;return u>7&&v>7&&u<c.clientWidth-7&&v<c.clientHeight-7})})()`),'fit both trail lines on mobile'))
    await evaluate("(()=>{document.querySelector('#clear').click();const r=document.querySelector('#realm');r.value='zapdos';r.dispatchEvent(new Event('change'));return true})()")
  }
  const found=await evaluate("Array.from(document.querySelectorAll('#list button'),b=>b.textContent)")
  assert.ok(found.some(s=>s.includes('Splitreed'))&&found.every(s=>s.includes('Zapdos'))&&(!leegrass||found.some(s=>s.includes('Leegrass Common'))))
  assert.equal(await evaluate("document.documentElement.scrollWidth<=window.innerWidth"),true)
  assert.deepEqual(errors,[])
  console.log('Actual offline Chromium: '+reps.length+' selectable candidates, exact real-footprint counts, local probe raster, mobile realm filter, no JavaScript exceptions.')
} finally {
  socket?.close()
  if(chrome.exitCode===null){chrome.kill('SIGTERM');await once(chrome,'exit')}
  await rm(temp,{recursive:true,force:true,maxRetries:5,retryDelay:100})
}
