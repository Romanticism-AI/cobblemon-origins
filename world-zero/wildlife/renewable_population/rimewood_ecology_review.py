"""Static regional ecology review on exact native Rimewood pool; no runtime."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from math import floor,ceil
import json,sys
WORLD=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(WORLD/p) for p in ('','continental','qa','platform','moltres','wildlife','economy')]
from rimewood_coldwater_pool import BASE,REGION,PACKET,BASIN,SHORE,OBS,ALTERNATES,ROTATION_SOURCE,wet_packet,worldpos
from verify_rimewood_wet_codec import FULL
from rotation_geometry_candidates import CAT,MOD,body,verify_abi
from three_realm_mid_hunt_landforms import SITES,read_world,collision
from dove_gully_native_join import stance_graph,walk,reconstruct
from galespine_lee_spall import records
from offline_anvil import RIMEWOOD_POOL_SOURCES
HELD='9a80624560badcc794f7a912c0cf2d554f13103c5d931717a87025bfee65ccb0'
LOW_BANK=(-1670,96,-1524)
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def cells(center,dimensions):
    x,y,z=center;w=dimensions['conservativeWidth'];height=dimensions['conservativeHeight']
    columns={(X,Z) for X in range(floor(x+.5-w/2-.25),ceil(x+.5+w/2+.25)) for Z in range(floor(z+.5-w/2-.25),ceil(z+.5+w/2+.25))}
    return {(X,Y,Z) for X,Z in columns for Y in range(y,ceil(y+height+.125))}, {(X,y-1,Z) for X,Z in columns}
def audit(base,candidate,catalog,mod,held):
    for p,pin in ((base,BASE),(candidate,FULL),(catalog,CAT),(mod,MOD),(held,HELD)):need(h(p.read_bytes())==pin,'wrong exact source '+p.name)
    review=json.loads(held.read_text());by={r['family']:r for r in review['rows']}
    reg={r['id']:r for r in json.loads(catalog.read_text())['registry']};abi=verify_abi(mod)
    with ZipFile(base) as b,ZipFile(candidate) as c,ZipFile(mod) as j:
        original=read_world(b,{'bounds':SITES['articuno']['bounds']})
        oldpacket=records(b.read(REGION))[PACKET];newp,old,new,_=wet_packet(oldpacket)
        need(records(c.read(REGION))[PACKET]==newp,'candidate native pool differs')
        native=dict(original)
        for q in old:native.pop(worldpos(q),None)
        native.update({worldpos(p):m.removeprefix('minecraft:') for p,m in new.items()})
        solid=collision(native);g=stance_graph(solid);prev,d=walk(solid,g,SHORE)
        need(LOW_BANK in d,'actual shoreline outlet missing')
        route=reconstruct(prev,LOW_BANK)
        need(len(route)==13 and all(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1 for a,b in zip(route,route[1:])),'native graded bank route changed')
        need(any((LOW_BANK[0]+x,95,LOW_BANK[2]+z) in RIMEWOOD_POOL_SOURCES for x,z in ((1,0),(-1,0),(0,1),(0,-1))),'outlet not adjacent to surface water')
        rows=[]
        for family in ALTERNATES:
            prior=by[family];s=reg[family];name=s['species'];path=prior['speciesNativePath'];raw=j.read(path);need(h(raw)==prior['speciesNativeSha256'],'native species source differs')
            meta=json.loads(raw);dims=body(meta);need(dims==prior['declaredBody'],'actual standard body differs')
            moving=meta['behaviour']['moving'];need(moving==prior['nativeDeclaredMoving'] and moving['swim']['canBreatheUnderwater'] is True,'native swim declaration differs')
            placement=next(p for p in prior['canonicalPlacements'] if p['realm']=='Articuno')
            need(placement['district']=='Hangingwater Cirque' and 'Articuno' in s['realms'],'canonical ecology mismatch')
            water,bottom=cells(BASIN,dims);dry,support=cells(SHORE,dims)
            need(all(native.get(q)=='water' for q in water) and all(native.get(q) in ('stone','andesite','tuff','packed_ice','snow_block') for q in bottom),'conservative submerged model cannot fit native volume')
            need(all(q not in native for q in dry) and all(native.get(q)=='snow_block' for q in support),'conservative dry model cannot fit native bank')
            reason={'F017':'cold shallow mineral-rim pool; signed bank is snowy, not literal pebble beach',
                    'F025':'snow margin with actual graded two-block descent over 12 dry edges to source edge; no swim/roll exit proof',
                    'F026':'slow still source pool with independent dry snow bank; no live amphibious navigation proof'}[family]
            rows.append({'family':family,'species':name,'approval':s['approval'],'canonicalPlacement':placement,
                         'nativeDeclaredMoving':moving,'standardModelBody':dims,'bodyWaterCells':len(water),'bodySolidBottomCells':len(bottom),
                         'bodyDryAirCells':len(dry),'bodySnowSupportCells':len(support),'ecologicalReview':reason,
                         'nativeBehaviorApproved':False,'nativeSpawnApproved':False})
    return {'base':BASE,'archive':FULL,'sourceHeldRoster':HELD,'nativeModSha':MOD,'nativeScaleABI':abi,
            'groundedShore':SHORE,'submergedModelCenter':BASIN,'observer':OBS,'lowDryBankAdjacentSourceWater':LOW_BANK,
            'gradedDryBankPath':route,'primarySite':ROTATION_SOURCE,'mutualExclusionRequired':True,
            'alternateRows':rows,'buizelF009StillHeld':'canonical fast flowing riffle, not actual still source pool',
            'staticGroundWaterCandidateCount':3,'newSimultaneousSlots':0,'all90NativePlayable':False,
            'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','catalog','mod','held'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
