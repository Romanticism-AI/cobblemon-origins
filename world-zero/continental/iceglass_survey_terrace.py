"""Rooted dry survey terrace on an existing Iceglass ravine bank; OFF only."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from iceglass_glacial_ravine import TARGET as BASE,X,Z
from main_route_rock_relief import local,solids,guard_data,route_proof,GUARDS,TOPO
from main_route_native_side_banks import geology,rooted
from iceglass_lamp_house import wide,DUNGEON,district,niche
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
from offline_anvil import parse_chunk,chunk_nbt
from verify_macro_late_landmarks import native_dry_graph,distances,ray

NAME='Iceglass Survey Terrace'
ENTRY=(X-2,124,Z-10)
LOOK=(X,127,Z-15)
ROWS={
    -17:{i:118+int(-1<=i<=1) for i in range(-2,3)},
    -16:{i:123 for i in range(-4,5)},
    -15:{-4:123,-3:123,-2:126,-1:126,0:126,1:126,2:126,3:123,4:123},
    -14:{-4:123,-3:126,-2:126,-1:126,0:126,1:126,2:126,3:126,4:123},
    -13:{-4:128,-3:126,-2:126,-1:126,0:126,1:126,2:126,3:126,4:123},
    -12:{-4:128,-3:126,-2:125,-1:125,0:125,1:126,2:126,3:126,4:123},
    # Three-wide stepped arrival instead of the first draft's one-block
    # dark slot; the east corner is a lone survey pillar, not a high wall.
    -11:{-3:124,-2:124,-1:124,0:128,1:123,2:123,3:123,4:123},
}

def material(i,j,y,top):
    depth=top-y
    # Below the exposed masonry the raised outcrop uses the exact local strata
    # of the ravine; a weathered retaining course is only near the surface.
    if depth>=6:
        return geology('articuno',X+i,y,Z+j,top,False)
    if top<=123:
        m='snow_block' if depth==0 and (i*3+j)%5 else 'andesite' if depth<=2 else 'tuff'
    elif top>=128:
        m='polished_tuff' if depth==0 else 'tuff_bricks' if depth<=2 else 'stone_bricks'
    elif top==127:
        m='calcite' if depth==0 else 'tuff_bricks' if depth<=2 else 'stone_bricks'
    elif depth==0:
        # Original survey datum: a small brass cross and cut-stone paving
        # amidst alternating weathered edge courses. Not a resource or loot.
        if (i,j) in ((0,-14),(-1,-14),(1,-14),(0,-15),(0,-13)):
            m='copper_block'
        elif (i,j) in ((-3,-14),(3,-14),(-3,-13),(3,-13),(-3,-12),(3,-12)):
            m='polished_tuff'
        else:m='stone_bricks' if (i+j)%5 else 'polished_andesite'
    elif depth in (1,4):m='polished_tuff'
    else:m='tuff_bricks' if (i+2*j+y)%9 else 'stone_bricks'
    return {'Name':'minecraft:'+m}

def district_proof(before,after):
    a,b=solids(before),solids(after);ga,gb=native_dry_graph(a),native_dry_graph(b)
    old,new=distances(ga,DUNGEON),distances(gb,DUNGEON)
    need(old.keys()<=new.keys() and all(new[p]==n for p,n in old.items()),'actual district old stance/distance changed')
    introduced=new.keys()-old.keys();need(len(introduced)==29 and LOOK in introduced,'actual intended terrace stances differ')
    joins={(p,q) for p in old for q in gb[p] if q in introduced}
    expected={((X-4,125,Z-11),(X-3,125,Z-11))}
    expected|={((X+i,124,Z-10),(X+i,125,Z-11)) for i in (-3,-2,-1)}
    need(joins==expected,'terrace must join prior district only through graded open doorway')
    inward=distances(gb,ENTRY)
    for p in introduced:
        need(distances(gb,p).get(ENTRY)==inward[p],'new terrace dry path is not reciprocal')
    # Sight across the glacial ravine from the furthest survey point, not
    # through the structure, old terrain, or an unsupported camera.
    eye=(Fraction(LOOK[0]*2+1,2),Fraction(LOOK[1]*100+162,100),Fraction(LOOK[2]*2+1,2))
    target=(Fraction((X-6)*2+1,2),Fraction(110),Fraction((Z-23)*2+1,2))
    need(not ray(b,eye,target),'actual glacial survey sight obstructed')
    horizon=tuple(Fraction(v) for v in (X-20,128,Z-25))
    need(not ray(b,eye,horizon),'actual glacial horizon sight obstructed')
    return {'actualSignedDungeonWaypoint':DUNGEON,'actualOldReachableDistrictStancesExact':len(old),
            'actualDungeonToEntryDrySteps':old[ENTRY],'actualDungeonToLookoutDrySteps':new[LOOK],
            'actualEntryFeet':ENTRY,'actualLookoutFeet':LOOK,'actualNewDryStances':sorted(introduced),
            'actualMaxEntryToTerraceSteps':max(inward[p] for p in introduced),
            'actualAllNewReciprocalDry':True,'actualGradedDistrictJoins':sorted(joins),
            'actualEyeToRavineClear':True,'actualEyeTarget':[float(t) for t in target],
            'actualEyeToRidgeHorizonClear':True,'actualRidgeHorizonTarget':[int(t) for t in horizon],
            'actualPreviousLampDungeonRoutes':district(before,after)}

def plan(base,g):
    with ZipFile(base) as arc:r=local(arc,X,Z);w=wide(arc)
    tops={}
    for x,y,z in r:tops[x,z]=max(y,tops.get((x,z),-999))
    ed={};roots=set()
    for j,row in ROWS.items():
        for i,hi in row.items():
            x,z=X+i,Z+j;p=x,z
            need(p not in g and p in tops and tops[p]<hi,'terrace foundation absent, high or protected')
            roots.add(p)
            for y in range(tops[p]+1,hi+1):ed[x,y,z]=material(i,j,y,hi)
    need(len(ed)==1246 and len(roots)==58 and not ed.keys()&r.keys(),'terrace volume or old raw state differs')
    local_proof=route_proof(r,r|ed,X,Z,roots,g)
    need(local_proof['newlyReachableStances']==29 and local_proof['newReachableD8SupportProbes']==232 and local_proof['orderedPriorPairsExact']==46225,'terrace safe local topology differs')
    dt=district_proof(w,w|ed);rt=rooted(r,ed)
    need(niche(r,r|ed)==niche(r,r),'previous F014 niche changed')
    return ed,{'name':NAME,'realm':'articuno','district':'Iceglass Relay','centerXZ':[X,Z],
               'lore':'Abandoned mountain survey terrace overlooking the fracture below the relay; a copper datum marks the historic route surveys.',
               'newNativeColumns':sorted(roots),'newNativeBlocks':len(ed),'materials':dict(Counter(s['Name'] for s in ed.values())),
               'actualRooting':rt,'localTopology':local_proof,'actualDistrict':dt,
               'actualPriorF014NicheExact':True,'newGameplaySites':0,
               'mechanicsClaim':'geometry only, no quest, interaction, loot or discovery authority'}

def build(base,guard,topo,out):
    need(h(base.read_bytes())==BASE,'wrong exact ravine parent')
    g=guard_data(guard,topo);edits,site=plan(base,g)
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s
    proof={}
    with ZipFile(base) as a,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            raw=a.read(n);need(h(raw)==rows[n]['sha256'],'prior region digest mismatch')
            if n not in by:zip_item(dst,n,raw);continue
            packets=records(raw);pack=dict(packets);rx,rz=map(int,n[9:-4].split('.'));count=0
            for i,j in by[n].items():
                need(i in packets,'terrace adds unapproved chunk')
                cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz)
                opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True)
                before=parse_chunk(payload(packets[i]),cx,cz,**opts)
                need(not before.keys()&j.keys(),'old native raw state overwritten')
                after=before|{k:s['Name'] for k,s in j.items()};writeopts={k:v for k,v in opts.items() if k!='extra_dry'}
                pack[i]=encode(chunk_nbt(cx,cz,after,**writeopts))
                need(parse_chunk(payload(pack[i]),cx,cz,**opts)==after,'native terrace codec differs')
                u,v=raw_states(packets[i]),raw_states(pack[i])
                need(v.keys()-u.keys()==j.keys() and all(v[k]==u[k] for k in u) and all(v[k]==s for k,s in j.items()),'terrace raw addition set differs')
                count+=len(j)
            rr=rebuild(raw,pack)
            need(records(rr)==pack and rr[4096:8192]==raw[4096:8192],'native terrace header changed')
            need(all(pack[i]==packets[i] for i in packets if i not in by[n]),'unrelated native packet changed')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;zip_item(dst,n,rr)
            proof[n]={'packets':sorted(by[n]),'sourceRegion':h(raw),'targetRegion':h(rr),'nativeAddedBlocks':count}
        meta['dry_blocks']+=len(edits)
        rec={'schema':'origins/iceglass-survey-terrace/1','base':BASE,'protectedColumns':GUARDS,'priorTopology':TOPO,
             'site':site,'regions':proof,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['iceglassSurveyTerrace']=rec
        zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'OFF native dry survey terrace geometry; no quest, spawn, resource or runtime authority.\n')
    with ZipFile(base) as a,ZipFile(out) as b:
        old,new=local(a,X,Z),local(b,X,Z);ow,nw=wide(a),wide(b)
        roots={tuple(p) for p in site['newNativeColumns']}
        need(new==old|edits and nw==ow|edits and rooted(old,edits)==site['actualRooting'],'native terrace local readback differs')
        need(route_proof(old,new,X,Z,roots,g)==site['localTopology'] and district_proof(ow,nw)==site['actualDistrict'] and niche(old,new)==niche(old,old),'actual terrace district readback differs')
    return {'archive':h(out.read_bytes()),**rec,'actualPostWriteLocalAndDistrictNativeProof':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
