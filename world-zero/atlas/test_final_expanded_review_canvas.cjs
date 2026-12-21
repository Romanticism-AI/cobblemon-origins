const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto'),{createCanvas,Image}=require('@napi-rs/canvas');
const html=fs.readFileSync(process.argv[2],'utf8');
const late=process.argv.includes('--late-commercial');
const physical=late||process.argv.includes('--physical-starters');
const successor=physical||process.argv.includes('--three-realm-v3');
const script=html.match(/<script>([\s\S]+)<\/script>/)[1];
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
 assert.equal(run('DATA.authored'),true);assert.equal(run('DATA.sources.new'),late?'31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9':physical?'02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7':successor?'f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a':'bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c');assert.equal(run('DATA.access.length'),late?48:physical?43:successor?34:31);assert.equal(nodes.get('#pois').children.filter(n=>n.onclick).length,late?69:physical?64:successor?55:52);
 assert.match(nodes.get('#coverage').textContent,late?/3\.708\.223/:physical?/3\.705\.181/:successor?/3\.703\.128/:/3\.695\.970/);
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
 for(const name of ['Early Glacial Shoulder (review)','East Shoulder (review)','Haul Flank (review)','Brackenwake Hollow','Rimeveil Grotto','Needlewind Crag','Iceglass Relay Exterior (review)','Emberwell Ashford Gate (review)']){nodes.get('#pois').children.find(n=>n.textContent===name).onclick();await settle();assert.equal(nodes.get('#focus').textContent,name);}
 if(successor)for(const name of ['Reedlock Fen Floodgate Bank','Moraine Shelf Glacial Lee','Ashford Channel Ash Cave']){nodes.get('#pois').children.find(n=>n.textContent===name).onclick();await settle();assert.equal(nodes.get('#focus').textContent,name);}
 if(physical)for(const name of ['Leegrass Moss Seam','Split Weir Silt Verge','Rushwater Siltbud','Cinder Nook Sootcap']){nodes.get('#pois').children.find(n=>n.textContent===name).onclick();await settle();assert.equal(nodes.get('#focus').textContent,name);}
 if(late)for(const name of ['Quarry Drifts Warm Lee','Kilnward Bagon Rise','Whiteout Frozen Seep','Fulgar Training Terrace','Hangingwater Forge Desk']){nodes.get('#pois').children.find(n=>n.textContent===name).onclick();await settle();assert.equal(nodes.get('#focus').textContent,name);}
 const z=run('zoom');nodes.get('#plus').onclick();assert(run('zoom')>z);
 const ox=run('ox');
 events.pointerdown({pointerId:1,clientX:120,clientY:130});events.pointermove({pointerId:1,clientX:160,clientY:140});events.pointerup();
 assert.equal(run('ox'),ox+40);assert.match(nodes.get('#pos').textContent,/X -?\d+ · Z -?\d+/);
 nodes.get('#reset').onclick();await settle();assert.equal(run('filter'),null);
 if(process.argv[3]&&!process.argv[3].startsWith('--'))fs.writeFileSync(require('node:path').join(process.argv[3],name+'.png'),cv.toBuffer('image/png'));
 console.log(name+': real PNG and canvas decode, both geometry modes, reserve, focus, zoom, pointer and reset PASS (simulated DOM)');
}
(async()=>{await exercise('desktop-viewport',900,650);await exercise('mobile-viewport',390,520)})().catch(e=>{console.error(e);process.exit(1)});
