"""Three exact OFF realm-biome packets only. Existing geometry and native authorities unchanged."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import NBT,field,compound,tag_list,string
from verify_thunderhead_dreepy_hover_envelope import BASE
CLIENT='499f6897d1837516680f3114072d8106e11c9adcd933fe5cf051b551089b0c99'
SITES={'Articuno':{'landmark':'Frostpine Erratic Teeth','chunk':(-78,-32),'biome':'snowy_taiga','definitionSha':'899eb59aa770491ef0935307d9d8579aefa244c63dbe8519fa18bfb31d81653f'},'Zapdos':{'landmark':'Reedlock Sedge Backswale','chunk':(80,29),'biome':'swamp','definitionSha':'f19a5ef4d49550bac51dc7b50acc13b9897889e6f9080574afb17a2f1d2f5d7d'},'Moltres':{'landmark':'Outwash Basalt Shoulder','chunk':(-52,47),'biome':'badlands','definitionSha':'373aa165aeada618c912ae54a2e22224a0a8efab9145b29f035f9c9fb18fe95c'}}
def tag(name):return field(10,'biomes',compound([field(9,'palette',tag_list(8,[string('minecraft:'+name)]))]))
def decode(raw):
    n=NBT(raw);r=n.root();need(not n.s.read(1),'unparsed NBT tail');return r
def without_biomes(raw):
    r=decode(raw)
    for s in r['sections']:s.pop('biomes')
    return r
def patch(raw,b):
    old=decode(raw);n=len(old['sections'])
    need(n and all(s['biomes']=={'palette':['minecraft:plains']} for s in old['sections']),'not exact historical singleton plains sections')
    need(raw.count(tag('plains'))==n,'ambiguous or noncanonical original biome NBT')
    new=raw.replace(tag('plains'),tag(b));r=decode(new)
    need(all(s['biomes']=={'palette':['minecraft:'+b]} for s in r['sections']) and without_biomes(raw)==without_biomes(new) and new.replace(tag(b),tag('plains'))==raw,'non-biome native NBT changed')
    return new,n
def colors(client):
    from PIL import Image
    names=('plains','snowy_taiga','swamp','badlands');out={}
    with ZipFile(client) as z:
        fol=z.read('assets/minecraft/textures/colormap/foliage.png');grass=z.read('assets/minecraft/textures/colormap/grass.png')
        need(h(fol)=='e5b7f81b3fbebe6a94bc665dd9df01a14a3ce30430d66a2e84e201d87a2e62d1' and h(grass)=='d55308b1c707bc239b4be80ea81dad927827b9010d62f23f34297a99bc1ea4d6','wrong exact biome stock color maps')
        fi=Image.open(BytesIO(fol)).convert('RGB');gi=Image.open(BytesIO(grass)).convert('RGB')
        for name in names:
            raw=z.read('data/minecraft/worldgen/biome/'+name+'.json');b=json.loads(raw);f=b['effects']
            t=max(0,min(1,b['temperature']));rain=max(0,min(1,b['downfall']))*t;x,y=int((1-t)*255),int((1-rain)*255)
            # Exact stock biome color map (vanilla special-case pine/birch
            # fixed foliage tint is independent of local biome).
            def rgb(n):return [(n>>16)&255,(n>>8)&255,n&255]
            out[name]={'definitionSha':h(raw),'temperature':b['temperature'],'downfall':b['downfall'],'precipitation':b['has_precipitation'],'grassModifier':f.get('grass_color_modifier','none'),
                       'foliageRGB':rgb(f['foliage_color']) if 'foliage_color'in f else list(fi.getpixel((x,y))),
                       'baseGrassRGB':rgb(f['grass_color']) if 'grass_color'in f else list(gi.getpixel((x,y))),
                       'waterRGB':rgb(f['water_color']),'waterFogRGB':rgb(f['water_fog_color']),'spruceFixedRGB':[97,153,97],'birchFixedRGB':[128,167,85],
                       'spawnGroups':{k:[v['type'] for v in vs]for k,vs in b['spawners'].items()},'weatherAndSpawnsMustRemainDisabledForReview':True}
    return out
def build(base,client,out):
    need((h(base.read_bytes()),h(client.read_bytes()))==(BASE,CLIENT),'wrong exact archive or official client')
    info=colors(client);by=defaultdict(dict)
    for realm,v in SITES.items():
        cx,cz=v['chunk'];b=v['biome'];need(info[b]['definitionSha']==v['definitionSha'],'stock exact biome definition differs');by[region(cx,cz)][cx%32+32*(cz%32)]=(realm,v)
    count=Counter();review={}
    with ZipFile(base) as old,ZipFile(out,'x')as dst:
        meta=json.loads(old.read('geometry-receipt.json'));rows=meta['regions'];need(set(by)<=set(rows),'prototype outside actual region inventory')
        for name in sorted(rows):
            orig=old.read(name);need(h(orig)==rows[name]['sha256'],'old exact region digest differs')
            if name not in by:zip_item(dst,name,orig);continue
            packets=records(orig);p=dict(packets)
            for idx,(realm,v) in sorted(by[name].items()):
                before=payload(p[idx]);after,n=patch(before,v['biome']);p[idx]=encode(after);a,b=raw_states(packets[idx]),raw_states(p[idx])
                need(a==b and len(a)>0,'native raw geometry states changed')
                water=sum(s['Name']=='minecraft:water' for s in a.values())
                need(realm!='Articuno' or water==0,'cold prototype contains existing liquid resource')
                review[realm]={**v,'region':name,'packetIndex':idx,'existingSections':n,'quartBiomeCellsChanged':64*n,'rawBlocksExact':len(a),'waterCellsExact':water,'oldChunkRawSha':h(before),'newChunkRawSha':h(after),'oldBiome':'minecraft:plains','newBiome':'minecraft:'+v['biome'],'allNonBiomeNbtExact':True,'onlyExistingSections':True,'runtimeWeatherAndSpawnsEnabled':False}
                count.update(sections=n,rawBlocks=len(a),water=water)
            native=rebuild(orig,p);need(records(native)==p and native[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in packets.items() if i not in by[name]),'unrelated packet or region timestamp changed')
            rows[name]['sha256']=h(native);zip_item(dst,name,native)
        record={'schema':'origins/realm-biome-palette-prototype/1','base':BASE,'realmScopes':review,'nativeChunksChanged':3,'nativeSectionsChanged':count['sections'],'exactRawBlocksInChangedPackets':count['rawBlocks'],'exactSourceWaterInChangedPackets':count['water'],'actualStockBiomeDefinitions':info,
                'nativeChunkAndWorldBlockCensusUnchanged':True,'nativeHeightmapsAndEntitiesExact':True,'nativeRouteGeometryUnchanged':True,'allOtherPacketsByteExact':True,'nativeSpawnApproved':False,'weatherApproved':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False,'note':'Three exact existing section palettes only. Missing/empty sections remain default; no extrapolation to chunk neighbors, per-quart transitions or full map. Snow/freeze, swamp spawning/grass modifier, and badlands rain suppression require actual runtime controls and wider native QA.'}
        meta['composition']['realmBiomePalettePrototype']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF biome-only three realm representative packet prototype. No runtime/weather/spawn activation.\n')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('base','client','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
