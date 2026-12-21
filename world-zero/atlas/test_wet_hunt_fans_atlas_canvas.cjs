const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),{createCanvas,Image}=require('@napi-rs/canvas');
const script=fs.readFileSync(process.argv[2],'utf8').match(/<script>([\s\S]+)<\/script>/)[1];
const hash=buf=>crypto.createHash('sha256').update(buf).digest('hex');
async function exercise(name,width,height){
 const cv=createCanvas(width,height),nodes=new Map(),events={};
 const element=()=>({children:[],style:{},dataset:{},attrs:{},textContent:'',append(el){this.children.push(el);},setAttribute(k,v){this.attrs[k]=String(v);}});
 const doc={createElement:element,querySelector(k){if(k==='#map')return cv;if(!nodes.has(k))nodes.set(k,element());return nodes.get(k);},
              querySelectorAll(){return nodes.get('#pois').children.filter(n=>n.dataset.realmMetric);}};
 cv.getBoundingClientRect=()=>({width,height,left:0,top:0});cv.addEventListener=(k,f)=>events[k]=f;cv.setPointerCapture=()=>{};
 let idx=0;const requestAnimationFrame=fn=>{setImmediate(fn);return ++idx;};
 const context=vm.createContext({document:doc,window:{devicePixelRatio:1,addEventListener(){}},requestAnimationFrame,Image,console});
 vm.runInContext(script,context);const run=s=>vm.runInContext(s,context);
 async function settle(){for(let i=0;i<800;i++){await new Promise(r=>setTimeout(r,10));if(run('images.size>0&&[...images.values()].every(i=>i.complete&&i.naturalWidth)')){run('draw()');return;}}throw Error('Tile decode timeout');}
 await settle();
 assert.equal(run('DATA.tiles.length'),55);assert.equal(run('DATA.waypoints.length'),21);
 const authored=run('DATA.authored');assert.equal(run('DATA.access.length'),authored?101:3);assert.equal(nodes.get('#pois').children.filter(n=>n.onclick).length,authored?122:24);
 assert.match(nodes.get('#coverage').textContent,authored?/3\.735\.771/:/3\.608\.254/);
 const initial=hash(cv.toBuffer('image/png'));
 nodes.get('#plan').onclick();run('draw()');assert.notEqual(hash(cv.toBuffer('image/png')),initial);
 nodes.get('#plan').onclick();run('draw()');assert.equal(hash(cv.toBuffer('image/png')),initial);
 nodes.get('#old').onclick();await settle();
 assert.match(nodes.get('#coverage').textContent,/1\.069\.315/);assert.notEqual(hash(cv.toBuffer('image/png')),initial);
 nodes.get('#pois').children.find(n=>n.textContent==='Rhyolite Saddle').onclick();await settle();
 assert.equal(run('mode'),'new');assert.equal(nodes.get('#focus').textContent,'Rhyolite Saddle');
 const z=run('zoom');nodes.get('#plus').onclick();assert(run('zoom')>z);
 const ox=run('ox');
 events.pointerdown({pointerId:1,clientX:120,clientY:130});events.pointermove({pointerId:1,clientX:160,clientY:140});events.pointerup();
 assert.equal(run('ox'),ox+40);assert.match(nodes.get('#pos').textContent,/X -?\d+ · Z -?\d+/);
 nodes.get('#reset').onclick();await settle();assert.equal(run('filter'),null);
 if(process.argv[3])fs.writeFileSync(require('node:path').join(process.argv[3],name+'.png'),cv.toBuffer('image/png'));
 console.log(name+': real PNG and canvas decode, both geometry modes, reserve, focus, zoom, pointer and reset PASS (simulated DOM)');
}
(async()=>{await exercise('desktop-viewport',900,650);await exercise('mobile-viewport',390,520)})().catch(e=>{console.error(e);process.exit(1)});
