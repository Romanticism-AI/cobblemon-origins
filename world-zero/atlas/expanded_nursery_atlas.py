"""Native combined expansion and nursery geometry. Exact shared packet proof required."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import expanded_seventy_two_atlas as world
from compose_early_nursery_world_review import CHANGED
PIN='26c2773e3a4fa7be5825e8bdd3032dbea3249d426052eaef13268988c0d14d1a'
EARLY=world.PIN
SURVEY='257120c982a366fd5a751040c48275921af54be6af2b271afc8e82544ad50129'
def build(old,reference,new,client,routes,mask,out):
    global_proof=json.loads((world.WORLD/'qa/evidence/Dec22-Early-Nursery-Combined-Global-OFF.json').read_bytes())
    if global_proof['archive']!=PIN or global_proof['nativePacketOverlap']!=0 or global_proof['broadDestinationDistancesUnchanged']!=18 or global_proof['emptyNativeCropSockets']!=61:raise ValueError('wrong exact combined proof')
    raw=(world.WORLD/'economy/capture_ball_regional_survey.json').read_bytes()
    if sha256(raw).hexdigest()!=SURVEY:raise ValueError('wrong exact nursery survey')
    survey=json.loads(raw)
    prior_opts=world.opts;prior_pin=world.PIN;prior_dest=world.destinations
    def opts(cx,cz):
        result=prior_opts(cx,cz);n=f'region/r.{cx//32}.{cz//32}.mca';i=cx%32+32*(cz%32)
        if n in CHANGED and i in CHANGED[n]:result['commercial_shelf']=True;result['stormfern_hosts']=True
        return result
    def destinations():
        # World proof retains original early archive pin, and separately verified
        # combined proof requires all 18 route distances exact.
        saved=world.PIN;world.PIN=EARLY
        try:base=prior_dest()
        finally:world.PIN=saved
        for realm,r in survey['realms'].items():
            node=r['nodes'][-1];feet=node['stance']
            base.append({'realm':realm.lower(),'name':r['place'],'feet':feet,'category':'resource_candidate','detail':'Actual nursery groundworks and Copper Ore · four reserved Apricorn hosts, no fruit or resource credit yet.'})
        base.extend((
          {'realm':'articuno','name':'Rimewood Coldwater Pool','feet':[-1663,99,-1528],'category':'landmark','detail':'108 actual source-water cells · dry shore path verified, no active swim or fishing.'},
          {'realm':'zapdos','name':'Rushwater Marsh Backswale','feet':[913,69,557],'category':'landmark','detail':'115 actual source-water cells · marsh ecology candidates OFF.'}))
        return base
    try:
        world.PIN=PIN;world.opts=opts;world.destinations=destinations
        result=world.build(old,reference,new,client,routes,mask,out)
    finally:world.PIN=prior_pin;world.opts=prior_opts;world.destinations=prior_dest
    return {**result,'nurseryGroundworks':3,'nativeApricornBlocksPlaced':0,'nurseryCropSocketsReserved':61,'nativeCopperNodes':3}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','reference','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
