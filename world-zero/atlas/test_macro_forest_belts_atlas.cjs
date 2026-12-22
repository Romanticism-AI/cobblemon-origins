const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(browser,size,shot){
 const page=await browser.newPage({viewport:size});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
 await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.equal(await page.evaluate(()=>DATA.access.filter(p=>p.slot).length),72);assert.equal(await page.evaluate(()=>DATA.woodlandPhysicalTrees),4180);assert.equal(await page.evaluate(()=>DATA.forestRouteProof),1162);
 assert.match(await page.locator('#coverage').textContent(),/13\.154\.941/);
 await page.getByRole('button',{name:'Zapdos',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/24 hunt beds/);
 await page.locator('#search').fill('Reedglass Underbough');assert.equal(await page.locator('.node').count(),1);
 await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/F037/);
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 await page.getByRole('button',{name:'Neutral',exact:true}).click();await page.locator('#search').fill('Broken Index');assert.equal(await page.locator('.node').count(),1);
 await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/Fractured Archive/);
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 await page.getByRole('button',{name:'Articuno',exact:true}).click();await page.getByRole('button',{name:'Lv 1–3',exact:true}).click();assert.match(await page.locator('#visible').textContent(),/10 hunt beds/);
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 await page.waitForFunction(()=>[...images.values()].every(i=>i.complete&&i.naturalWidth));assert.equal(errors.length,0,errors.join('\n'));if(shot)await page.screenshot({path:shot,fullPage:true});
 console.log(size.width+' × '+size.height+' PASS native-column atlas, 72 prior hunt beds, 4,180 trees, new garden and ruin discovery, realm/level filters');
 await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820},process.argv[3]);await run(b,{width:390,height:844},process.argv[4]);}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
