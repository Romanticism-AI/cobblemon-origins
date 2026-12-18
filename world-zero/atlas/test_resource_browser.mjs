/* Open the extracted Atlas via file:// in disposable desktop/mobile Chromium. */
import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {mkdtemp,readFile,rm,writeFile} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {once} from 'node:events'
import {setTimeout as delay} from 'node:timers/promises'

const [folder,preview,huntCount]=process.argv.slice(2)
assert.ok(folder,'usage: node test_resource_browser.mjs EXTRACTED_ATLAS [SCREENSHOT]')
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
  const data=await evaluate('({columns:ORIGINS.dataColumns, resources:ORIGINS.resources})')
  assert.ok([653995,683332,732741,768381,783437,790087,801982,817221,828925,831786,835406].includes(data.columns))
  assert.equal(data.resources.length,9)
  assert.ok(data.resources.every(p=>p.startsOff))
  assert.deepEqual([...new Set(data.resources.map(p=>p.name))],['Frostpine Timber','Stormfern Fiber','Blackglass Copper'])
  await until(()=>evaluate("document.querySelector('canvas').dataset.resourceMarkers==='0'"),'resources hidden initially')
  const filter=(id,value)=>evaluate(`(()=>{const a=document.querySelector('#${id}');a.value=${JSON.stringify(value)};a.dispatchEvent(new Event(a.tagName==='INPUT'?'input':'change'));return true})()`)
  const rowCount=()=>evaluate("document.querySelectorAll('#list button').length")
  await filter('category','dungeon')
  assert.equal(await rowCount(),9)
  assert.equal(await evaluate("Array.from(document.querySelectorAll('#list button')).every(x=>x.dataset.category==='dungeon')"),true)
  await filter('category','resource')
  assert.equal(await rowCount(),9)
  await until(()=>evaluate("document.querySelector('canvas').dataset.resourceClusters==='3'&&document.querySelector('canvas').dataset.resourceMarkers==='3'"),'nine nodes grouped into three at fit')
  // Exercise the actual desktop canvas hit target of the Articuno cluster,
  // rather than only invoking the side-list click in script.
  const click=await evaluate(`(()=>{const c=document.querySelector('canvas'), bounds=c.getBoundingClientRect(), n=ORIGINS.resources.filter(q=>q.realm==='articuno'),s=Number(c.dataset.zoom),mean=i=>n.reduce((v,q)=>v+q.feet[i],0)/n.length;
  return [bounds.left+Number(c.dataset.x)+(mean(0)-ORIGINS.origin[0]+.5)*s,bounds.top+Number(c.dataset.y)+(mean(2)-ORIGINS.origin[1]+.5)*s]})()`)
  await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,x:click[0],y:click[1]})
  await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,x:click[0],y:click[1]})
  await until(()=>evaluate("document.querySelector('#detail').textContent.includes('3 surveyed stances')"),'canvas cluster opens exact group')
  await filter('realm','articuno')
  assert.equal(await rowCount(),3)
  await filter('search','Kettle Rim')
  assert.equal(await rowCount(),1)
  const detail=await evaluate("(()=>{document.querySelector('#list button').click();return document.querySelector('#detail').textContent})()")
  assert.ok(detail.includes('Frostpine Timber · -1294 / 102 / -421')&&detail.includes('not live availability'))
  await until(()=>evaluate("document.querySelector('canvas').dataset.resourceMarkers==='1'"),'accurate selected resource marker')
  if(preview){
    await delay(150)
    const png=Buffer.from((await cdp('Page.captureScreenshot',{format:'png'})).data,'base64')
    assert.equal(png.subarray(1,4).toString(),'PNG');assert.ok(png.length>12000)
    await writeFile(preview,png)
  }
  await cdp('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
  await cdp('Emulation.setTouchEmulationEnabled',{enabled:true})
  await delay(220)
  await evaluate("document.querySelector('#clear').click()")
  assert.equal(await evaluate("document.querySelector('#resources').checked"),false)
  await filter('realm','zapdos')
  await filter('category','resource')
  assert.equal(await rowCount(),3)
  const touch=await evaluate(`(()=>{const b=document.querySelector('#list button');b.scrollIntoView({block:'nearest'});
  const r=b.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`)
  await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[touch]})
  await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
  await until(()=>evaluate("document.querySelector('#detail').textContent.includes('Stormfern Fiber')&&document.querySelector('#detail').textContent.includes('OFF')"),'mobile touch selects resource details')
  assert.equal(await evaluate("document.documentElement.scrollWidth<=window.innerWidth"),true)
  await filter('search','not-a-saved-site')
  assert.equal(await rowCount(),0)
  assert.ok(await evaluate("document.querySelector('#list').textContent.includes('No matching')"))
  if(huntCount){
    const n=Number(huntCount), hunts=await evaluate('ORIGINS.huntSurvey')
    assert.equal(hunts.length,n)
    assert.ok(hunts.every(h=>h.startsOff&&!h.playerTested&&!h.battleTested&&h.paths[0].length===h.retreatDryEdges+1))
    await evaluate("document.querySelector('#clear').click()")
    assert.equal(await evaluate("document.querySelector('#hunts').checked"),false)
    await until(()=>evaluate("document.querySelector('canvas').dataset.huntSurveys==='0'"),'separate hunt layer hidden initially')
    assert.equal(await evaluate(`document.querySelector('#category option[value="hunt survey"]').textContent`),'Signed hunt survey')
    await filter('category','hunt survey')
    assert.equal(await rowCount(),n)
    await filter('realm','moltres')
    assert.equal(await rowCount(),n===13?4:n===10?3:2)
    await filter('search','Rhyhorn')
    assert.equal(await rowCount(),1)
    const touchHunt=await evaluate(`(()=>{const b=document.querySelector('#list button');b.scrollIntoView({block:'nearest'});
    const r=b.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()`)
    await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[touchHunt]})
    await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
    await until(()=>evaluate("document.querySelector('#detail').textContent.includes('Rhyhorn L3')&&document.querySelector('#detail').textContent.includes('4 steps to Upper Split Weir Trail')&&document.querySelector('#detail').textContent.includes('no live hunt or battle verified')"),'touch selects scoped true retreat')
    if(n>=6){
      await filter('realm','articuno')
      await filter('search','Chingling')
      assert.equal(await rowCount(),1)
      await evaluate("document.querySelector('#list button').click()")
      assert.ok((await evaluate("document.querySelector('#detail').textContent")).includes('2 steps to Ridge Traverse'))
    }
    await filter('realm','zapdos')
    await filter('search','Pidgey')
    assert.equal(await rowCount(),1)
    await evaluate("document.querySelector('#list button').click()")
    assert.ok((await evaluate("document.querySelector('#detail').textContent")).includes('204 dry approach steps'))
    if(n>=10){
      await evaluate("document.querySelector('#clear').click();document.querySelector('#hunts').click()")
      await filter('huntTier','Middle')
      assert.equal(await rowCount(),4)
      await filter('realm','zapdos')
      assert.equal(await rowCount(),2)
      await filter('search','Aron')
      assert.equal(await rowCount(),1)
      assert.ok((await evaluate("(()=>{document.querySelector('#list button').click();return document.querySelector('#detail').textContent})()")).includes('After Reedglass Sluice'))
    }
    if(n===13){
      await evaluate("document.querySelector('#clear').click();document.querySelector('#hunts').click()")
      await filter('huntTier','Late')
      assert.equal(await rowCount(),3)
      await filter('realm','articuno')
      assert.equal(await rowCount(),1)
      assert.ok((await evaluate("(()=>{document.querySelector('#list button').click();return document.querySelector('#detail').textContent})()")).includes('Snorunt L8'))
    }
    await evaluate("document.querySelector('#clear').click();document.querySelector('#hunts').click()")
    await until(()=>evaluate(`document.querySelector('canvas').dataset.huntSurveys==='${n}'`),'toggle displays just signed markers')
    console.log(`Signed hunt survey: ${n} private sites, explicit OFF, filter by realm/species, touch, dry retreat lengths and independent toggle.`)
  }
  assert.deepEqual(errors,[])
  console.log('Actual network-blocked file:// Chromium desktop and mobile: category/realm/search facets, nine exact sites, three initial groups, real canvas cluster click, mobile touch, reset, no overflow or JS exceptions.')
} finally {
  socket?.close()
  if(chrome.exitCode===null){chrome.kill('SIGTERM');await once(chrome,'exit')}
  await rm(temp,{recursive:true,force:true,maxRetries:5,retryDelay:100})
}
