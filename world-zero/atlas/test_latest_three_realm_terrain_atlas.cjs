const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(b,size){
 const page=await b.newPage({viewport:size});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.equal(await page.evaluate(()=>DATA.lastNativeRouteDelta.newNativeColumns),3077);assert.equal(await page.evaluate(()=>DATA.lastNativeRouteDelta.changedTopColumns),3077);
 assert.equal(await page.evaluate(()=>DATA.threeRealmTerrainReview.newMoltresColumns),1750);assert.equal(await page.evaluate(()=>DATA.threeRealmTerrainReview.newZapdosColumns),1327);assert.equal(await page.evaluate(()=>DATA.threeRealmTerrainReview.newNativeChunks),2);assert.equal(await page.evaluate(()=>DATA.splitMoraineReview.addedTerrainColumns),1035);assert.equal(await page.evaluate(()=>DATA.terraceDepthReview.newTerraceStances),29);assert.equal(await page.evaluate(()=>DATA.terraceDepthReview.industrialAddedBlocks),237);assert.equal(await page.evaluate(()=>DATA.lateColdShoreReview.sourceCells),140);assert.equal(await page.evaluate(()=>DATA.lateColdShoreReview.speciesStaticCandidates),4);assert.match(await page.locator('#coverage').textContent(),/13\.159\.641/);assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 for(const q of ['Fulgar Storm Wheel','Blackglass Furnace Stack','Iceglass Survey Terrace']){
  await page.locator('#search').evaluate((el,value)=>{el.value=value;el.dispatchEvent(new Event('input',{bubbles:true}));},q);await page.waitForFunction(q=>query===q.toLowerCase()&&visiblePoints().length===1,q);assert.equal(await page.locator('.node').count(),1,q);await page.locator('.node').first().click();assert.match(await page.locator('#focus').textContent(),new RegExp(q));
 }
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 await page.getByRole('button',{name:'Static candidates',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/40 hunt beds · 40 static \/ 0 held/);
 assert.equal(errors.length,0,errors.join('\n'));console.log(size.width+' × '+size.height+' PASS 13,159,641 actual columns, Iceglass Survey Terrace, two industrial landmarks and retained water habitats, corrected hunt status, exact interaction');await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820});await run(b,{width:390,height:844});}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
