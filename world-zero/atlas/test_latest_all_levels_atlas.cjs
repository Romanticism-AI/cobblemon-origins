const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(b,size){
 const page=await b.newPage({viewport:size});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
 await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 await page.getByRole('button',{name:'All-level review',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/51 reviewed seats · 0 active/);
 assert.equal(await page.evaluate(()=>visiblePoints().filter(p=>p.reviewKind==='levels').length),51);
 for(const realm of ['Articuno','Zapdos','Moltres']){
  await page.getByRole('button',{name:realm,exact:true}).click();
  assert.match(await page.locator('#visible').textContent(),/17 reviewed seats · 0 active/);
  const levels=await page.evaluate(()=>[...new Set(visiblePoints().filter(p=>p.reviewKind==='levels').map(p=>p.level))].sort((a,b)=>a-b));
  assert.deepEqual(levels,[1,2,3,4,5,6,7,8,9,10]);
 }
 await page.getByRole('button',{name:'Zapdos',exact:true}).click();
 await page.locator('#search').evaluate(el=>{el.value='Dreepy';el.dispatchEvent(new Event('input',{bubbles:true}));});
 assert.equal(await page.evaluate(()=>visiblePoints().filter(p=>p.reviewKind==='levels').length),1);
 await page.locator('.node').first().click();
 assert.match(await page.locator('#selectedDetail').textContent(),/actual stock movement fixture passed/i);
 assert.match(await page.locator('#selectedDetail').textContent(),/Not active/);
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 assert.equal(errors.length,0,errors.join('\n'));
 console.log(size.width+' × '+size.height+' PASS original 72, actual e549 raster, equal 17 seats with Lv1–10, search, focus and reset; active=0');await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820});await run(b,{width:390,height:844});}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
