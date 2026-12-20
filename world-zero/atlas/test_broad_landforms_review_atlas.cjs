const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),{createCanvas,Image}=require('@napi-rs/canvas');
const html=fs.readFileSync(process.argv[2],'utf8');
const script=html.match(/<script>([\s\S]+)<\/script>/)[1];
const guide=Buffer.from(html.match(/src="data:image\/png;base64,([^"]+)"/)[1],'base64');
const hash=buf=>crypto.createHash('sha256').update(buf).digest('hex');
assert.equal(hash(guide),'7ac2b701a5111693428fd435de11b9694e0cac394034aee57453386da5c8b79a');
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
 assert.equal(run('DATA.authored'),true);assert.equal(run('DATA.access.length'),29);assert.equal(nodes.get('#pois').children.filter(n=>n.onclick).length,50);
 assert.match(nodes.get('#coverage').textContent,/3\.692\.597/);
 const initial=hash(cv.toBuffer('image/png'));
 nodes.get('#plan').onclick();run('draw()');assert.notEqual(hash(cv.toBuffer('image/png')),initial);
 nodes.get('#plan').onclick();run('draw()');assert.equal(hash(cv.toBuffer('image/png')),initial);
 nodes.get('#old').onclick();await settle();
 assert.match(nodes.get('#coverage').textContent,/1\.069\.315/);assert.notEqual(hash(cv.toBuffer('image/png')),initial);
 nodes.get('#pois').children.find(n=>n.textContent==='Rhyolite Saddle').onclick();await settle();
 assert.equal(run('mode'),'new');assert.equal(nodes.get('#focus').textContent,'Rhyolite Saddle');
 nodes.get('#pois').children.find(n=>n.textContent==='Tinefall Lee').onclick();await settle();
 assert.equal(nodes.get('#focus').textContent,'Tinefall Lee');
 nodes.get('#pois').children.find(n=>n.textContent==='Cinderthread Wash').onclick();await settle();
 assert.equal(nodes.get('#focus').textContent,'Cinderthread Wash');
 for(const name of ['Early Glacial Shoulder (review)','East Shoulder (review)','Haul Flank (review)','Brackenwake Hollow','Rimeveil Grotto','Needlewind Crag']){nodes.get('#pois').children.find(n=>n.textContent===name).onclick();await settle();assert.equal(nodes.get('#focus').textContent,name);}
 const z=run('zoom');nodes.get('#plus').onclick();assert(run('zoom')>z);
 const ox=run('ox');
 events.pointerdown({pointerId:1,clientX:120,clientY:130});events.pointermove({pointerId:1,clientX:160,clientY:140});events.pointerup();
 assert.equal(run('ox'),ox+40);assert.match(nodes.get('#pos').textContent,/X -?\d+ · Z -?\d+/);
 nodes.get('#reset').onclick();await settle();assert.equal(run('filter'),null);
 if(process.argv[3])fs.writeFileSync(require('node:path').join(process.argv[3],name+'.png'),cv.toBuffer('image/png'));
 console.log(name+': real PNG and canvas decode, both geometry modes, reserve, focus, zoom, pointer and reset PASS (simulated DOM)');
}
(async()=>{await exercise('desktop-viewport',900,650);await exercise('mobile-viewport',390,520)})().catch(e=>{console.error(e);process.exit(1)});
