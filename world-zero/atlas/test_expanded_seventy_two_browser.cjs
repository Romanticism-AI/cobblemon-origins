const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(browser,size,shot){
 const page=await browser.newPage({viewport:size,deviceScaleFactor:1});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
 await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.equal(await page.evaluate(()=>DATA.tiles.length),process.env.EXPECT_MACRO==='1'?84:56);
 assert.equal(await page.evaluate(()=>DATA.waypoints.length),21);
 assert.equal(await page.evaluate(()=>DATA.access.filter(p=>p.slot).length),72);
 assert.equal(await page.evaluate(()=>DATA.access.filter(p=>p.slot&&p.realm==='articuno').length),24);
 assert.match(await page.locator('#coverage').textContent(),process.env.EXPECT_NEUTRAL==='1'?/13\.154\.941/:process.env.EXPECT_MACRO==='1'?/12\.720\.209/:/4\.216\.0[0-9]{2}/);
 assert.equal(await page.evaluate(()=>DATA.newWalkDestinations),18);
 assert.equal(await page.evaluate(()=>DATA.geometrySourceWater),process.env.EXPECT_WATER==='1'?1987:228);
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds/);
 await page.getByRole('button',{name:'Articuno',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/24 hunt beds/);
 await page.getByRole('button',{name:'Lv 1–3',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/10 hunt beds/);
 await page.locator('#search').fill('swinub');
 assert(await page.locator('.node').count()>=1);
 const node=page.locator('.node').first();await node.click();
 assert.match(await page.locator('#selectedDetail').textContent(),/Swinub/);
 const zoom=await page.evaluate(()=>zoom);await page.locator('#plus').click();assert((await page.evaluate(()=>zoom))>zoom);
 await page.getByRole('button',{name:'Anterior',exact:true}).click();
 assert.match(await page.locator('#coverage').textContent(),/1\.069\.315/);
 await page.getByRole('button',{name:'Mapa actual',exact:true}).click();
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds/);
 await page.locator('#search').fill('Firwind Meadow');
 assert.equal(await page.locator('.node').count(),1);
 await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/601 pasos secos/);
 await page.locator('#search').fill('');await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 if(process.env.EXPECT_NURSERY==='1'){
  await page.locator('#search').fill('Moraine Melt Nursery');assert.equal(await page.locator('.node').count(),1);
  await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/Copper Ore/);
  await page.locator('#search').fill('');await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 }
 if(process.env.EXPECT_NEUTRAL==='1'){
  await page.getByRole('button',{name:'Neutral',exact:true}).click();
  assert.equal(await page.locator('.node').count(),3);
  assert.match(await page.locator('#distribution').textContent(),/Archive/);
  await page.locator('#search').fill('Northern Terrace');assert.equal(await page.locator('.node').count(),1);
  await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/125 dry steps/);
  await page.locator('#search').fill('');await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 }
 if(process.env.EXPECT_WATER==='1'){
  await page.locator('#search').fill('Redwash Mineral Spring');assert.equal(await page.locator('.node').count(),1);
  await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/Psyduck Lv 4/);
  await page.locator('#search').fill('');await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 }
 if(process.env.EXPECT_WOODLAND==='1'){
  await page.locator('#search').fill('Rimeglass Firwood');assert.equal(await page.locator('.node').count(),1);
  await page.locator('.node').first().click();assert.match(await page.locator('#selectedDetail').textContent(),/native custom trees/);
  await page.locator('#search').fill('');await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 }
 await page.getByRole('button',{name:'Resources',exact:true}).click();
 assert.equal(await page.evaluate(()=>visiblePoints().filter(p=>p.category==='resource_candidate').length),0);
 await page.getByRole('button',{name:'Resources',exact:true}).click();
 await page.getByRole('button',{name:'Reserva planificada',exact:true}).click();assert.equal(await page.evaluate(()=>showPlan),true);
 await page.getByRole('button',{name:'Reserva planificada',exact:true}).click();
 await page.waitForFunction(()=>[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.equal(errors.length,0,errors.join('\n'));
 if(shot)await page.screenshot({path:shot,fullPage:true});
 console.log(size.width+' × '+size.height+' PASS real Chromium: 72 native hunt points, realm and level filters, species search, focus, zoom, old/new layers and reserve');
 await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820},process.argv[3]);await run(b,{width:390,height:844},process.argv[4]);}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
