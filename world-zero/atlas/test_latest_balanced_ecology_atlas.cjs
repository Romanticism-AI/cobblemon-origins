const assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url'),{chromium}=require('playwright');
async function run(b,size){
 const page=await b.newPage({viewport:size});const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.resolve(process.argv[2])).href);
 await page.waitForFunction(()=>typeof DATA!=='undefined'&&images.size&&[...images.values()].every(i=>i.complete&&i.naturalWidth));
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 assert.match(await page.locator('#coverage').textContent(),/13\.159\.641/);
 const btn=page.getByRole('button',{name:'Balanced ground',exact:true});
 await btn.click();
 assert.match(await page.locator('#visible').textContent(),/51 reviewed seats · 0 active/);
 assert.equal(await page.evaluate(()=>visiblePoints().filter(p=>p.reviewKind==='ground').length),51);
 await page.getByRole('button',{name:'Zapdos',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/17 reviewed seats · 0 active/);
 await page.getByRole('button',{name:'Conditional roles',exact:true}).click();
 assert.equal(await page.evaluate(()=>new Set(visiblePoints().filter(p=>p.reviewKind).map(p=>p.role)).size),6);
 assert.equal(await page.evaluate(()=>visiblePoints().filter(p=>p.reviewKind).length),17);
 const target=await page.evaluate(()=>visiblePoints().find(p=>p.candidateStatus==='review_conditional'));
 assert.ok(target);
 await page.locator('#search').evaluate((el,value)=>{el.value=value;el.dispatchEvent(new Event('input',{bubbles:true}));},target.species);
 assert.ok(await page.evaluate(()=>visiblePoints().some(p=>p.candidateStatus==='review_conditional')));
 await page.locator('.node').first().click();
 assert.match(await page.locator('#selectedDetail').textContent(),/Not active/);
 await page.getByRole('button',{name:'Restablecer',exact:true}).click();
 assert.match(await page.locator('#visible').textContent(),/72 hunt beds · 40 static \/ 32 held/);
 assert.equal(errors.length,0,errors.join('\n'));
 console.log(size.width+' × '+size.height+' PASS original 72 unchanged, two independent 51-seat review layers, six Zapdos roles, reset and active=0');await page.close();
}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{await run(b,{width:1280,height:820});await run(b,{width:390,height:844});}finally{await b.close();}})().catch(e=>{console.error(e);process.exit(1);});
