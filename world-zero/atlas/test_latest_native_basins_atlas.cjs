const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(b,size){
 const page=await b.newPage({viewport:size});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
 await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.match(await page.locator('#coverage').textContent(),/13\.422\.734/);assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 const review=await page.evaluate(()=>DATA.nativeBasinReview);
 assert.deepEqual(review.newColumns,{zapdos:150537,moltres:100843,articuno:11713});assert.equal(review.nativeActivation,false);
 for(const q of ['Stormcatch Basin','Kilnfall Ash Basin','Frostpine Kettle Cirque']){
  await page.locator('#search').evaluate((el,value)=>{el.value=value;el.dispatchEvent(new Event('input',{bubbles:true}));},q);
  await page.waitForFunction(q=>query===q.toLowerCase()&&visiblePoints().length===1,q);
  await page.locator('.node').first().click();assert.match(await page.locator('#focus').textContent(),new RegExp(q));
 }
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 await page.getByRole('button',{name:'All-level review',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/51 reviewed seats · 0 active/);
 for(const realm of ['Articuno','Zapdos','Moltres']){
  await page.getByRole('button',{name:realm,exact:true}).click();assert.match(await page.locator('#visible').textContent(),/17 reviewed seats · 0 active/);
 }
 assert.equal(errors.length,0,errors.join('\n'));console.log(size.width+' × '+size.height+' PASS three actual basin landmarks, 13,422,734 native columns, retained 72 original and 51 independent review seats, no active spawns');await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820});await run(b,{width:390,height:844});}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1)});
