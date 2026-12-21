const assert=require('node:assert/strict'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.ORIGINS_CHROMIUM||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
   for(const [name,viewport,isMobile] of [['desktop',{width:1180,height:770},false],['mobile',{width:390,height:844},true]]){
     const page=await browser.newPage({viewport,isMobile,hasTouch:isMobile});const errors=[],remote=[];
     page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))remote.push(r.url());});
     await page.goto(pathToFileURL(process.argv[2]).href);
     await page.waitForFunction(()=>images.size>40&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
     assert.equal(await page.evaluate(()=>DATA.tiles.length),55);
     assert.equal(await page.evaluate(()=>DATA.waypoints.length),21);
     const authored=await page.evaluate(()=>DATA.authored); assert.equal(authored,true); assert.equal(await page.evaluate(()=>DATA.sources.new),'bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c');
     assert.equal(await page.evaluate(()=>DATA.access.length),31);
     assert.equal(await page.locator('#pois button').count(),52);
     assert.match(await page.locator('#coverage').textContent(),/3\.695\.970/);
     const map=page.locator('#map'),initial=sha(await map.screenshot());
     await page.locator('#plan').click();
     assert.notEqual(sha(await map.screenshot()),initial);
     await page.locator('#plan').click();
     await page.locator('#old').click();
     assert.match(await page.locator('#coverage').textContent(),/1\.069\.315/);
     await page.waitForFunction(()=>[...images.values()].every(i=>i.complete&&i.naturalWidth));
     assert.notEqual(sha(await map.screenshot()),initial);
     await page.getByRole('button',{name:/^Rhyolite Saddle/}).click();
     assert.equal(await page.locator('#new').getAttribute('aria-pressed'),'true');
     assert.equal(await page.locator('#focus').textContent(),'Rhyolite Saddle');
     for(const name of ['Iceglass Relay Exterior (review)','Emberwell Ashford Gate (review)']){await page.getByRole('button',{name:new RegExp('^'+name.replace(/[()]/g,'\\$&'))}).click();assert.equal(await page.locator('#focus').textContent(),name);}
     const z=await page.evaluate(()=>zoom);
     await page.getByRole('button',{name:'Acercar'}).click();
     assert(await page.evaluate(()=>zoom)>z);
     if(!isMobile){
       const rect=await map.boundingBox(),prior=await page.evaluate(()=>ox);
       await page.mouse.move(rect.x+130,rect.y+130);
       await page.mouse.down();await page.mouse.move(rect.x+180,rect.y+140);await page.mouse.up();
       assert.equal(await page.evaluate(()=>ox),prior+50);
     }
     await page.locator('#reset').click();
     assert.equal(await page.evaluate(()=>filter),null);
     await page.waitForFunction(()=>[...images.values()].every(i=>i.complete&&i.naturalWidth));
     if(process.argv[3])await page.screenshot({path:require('node:path').join(process.argv[3],name+'.png')});
     assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
     await page.close();
     console.log(name+': Chromium local file, all images decoded, comparison, reserve, zoom and destinations PASS');
   }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
