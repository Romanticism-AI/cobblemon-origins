const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(b,size){
 const page=await b.newPage({viewport:size});const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
 await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.equal(await page.evaluate(()=>DATA.populationReview.nativeActive),0);
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 await page.getByRole('button',{name:'Static candidates',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/40 hunt beds · 40 static \/ 0 held/);
 await page.getByRole('button',{name:'Held sites',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/32 hunt beds · 0 static \/ 32 held/);
 await page.getByRole('button',{name:'Articuno',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/12 hunt beds · 0 static \/ 12 held/);
 await page.getByRole('button',{name:'All physical sites',exact:true}).click();
 await page.getByRole('button',{name:'Lv 7–10',exact:true}).click();
 assert.match(await page.locator('#distribution').textContent(),/7–10/);assert(await page.evaluate(()=>visiblePoints().filter(p=>p.slot&&p.level===10).length===2));
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 await page.locator('#search').fill('Swinub');await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/No active spawn/);
 assert.equal(errors.length,0,errors.join('\n'));console.log(size.width+' × '+size.height+' PASS corrected physical locations, actual canonical levels, 40 static and 32 held filters, level10 and native-off labels');await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820});await run(b,{width:390,height:844});}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
