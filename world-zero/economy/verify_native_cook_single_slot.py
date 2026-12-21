"""Exact synthetic recipe NBT pairs, official ItemStack and NbtPath codecs."""
from argparse import ArgumentParser
from base64 import b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import gzip,json,os,struct,subprocess
import atomic_regional_cook_exchange as m
from offline_anvil import field,compound,root,string,i32,tag_list
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
from stormfern_usable_repair_reserve import read,need

REVIEW='f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197'
SLOT=22

def tag_byte(k,v):return field(1,k,struct.pack('>b',v))
def tag_int(k,v):return field(3,k,i32(v))
def tag_str(k,v):return field(8,k,string(v))
def tag_comp(k,fields):return field(10,k,compound(fields))
def tag_float(k,v):return field(5,k,struct.pack('>f',v))

def item(slot,carrier,count,components=()):
    return compound([tag_byte('Slot',slot),tag_str('id',carrier),tag_int('count',count),*([tag_comp('components',components)] if components else [])])
def profile(selected):
    slots=[selected if i==SLOT else item(i,'minecraft:stone',64) for i in range(36)]
    return gzip.compress(root([tag_int('DataVersion',3955),tag_str('purpose','offline_cook_single_slot_synthetic_only'),field(9,'Inventory',tag_list(10,slots))]),mtime=0)

def descriptor(realm,q):
    # Exact component types from the actual native recipe/harvest commands.
    if realm==1:
        raw=[tag_comp('minecraft:custom_data',[tag_comp('origins_seed',[tag_str('key','river_pith'),tag_int('quality',1)])])]
        food=[tag_int('minecraft:custom_model_data',423245),tag_comp('minecraft:custom_data',[tag_comp('origins_craft',[tag_str('key','meltwater_cake'),tag_int('quality',1)])]),tag_str('minecraft:custom_name','{"text": "Meltwater Trail Cake Q1"}')]
        return 'minecraft:wheat','minecraft:bread',2,raw,food
    b=m.e.BASES[realm];cost=2 if realm==2 else 3;origin='origins_rushwater' if realm==2 else 'origins_ember_scrape';key='siltbud' if realm==2 else 'sootcap';outkey='ration' if realm==2 else 'crumble'
    rawname=f'Rushwater Siltbud Q{q}' if realm==2 else f'Sootcap Q{q}';foodname=f'Rushwater Trail Ration Q{q}' if realm==2 else f'Cinder Cap Crumble Q{q}'
    def data(k):return tag_comp('minecraft:custom_data',[tag_comp(origin,[tag_byte(k,1),tag_int('quality',q)])])
    nutrition,saturation=b.NUTRITION[q];raw=[data(key),tag_str('minecraft:custom_name',json.dumps({'text':rawname}))]
    food=[data(outkey),tag_str('minecraft:custom_name',json.dumps({'text':foodname})),tag_comp('minecraft:food',[tag_int('nutrition',nutrition),tag_float('saturation',float(saturation[:-1])),tag_byte('can_always_eat',0),tag_float('eat_seconds',1.6 if realm==2 else 2.4)])]
    return ('minecraft:fern' if realm==2 else 'minecraft:nether_sprouts'),('minecraft:bread' if realm==2 else 'minecraft:cookie'),cost,raw,food

def audit(review,java,server):
    need(m.e.h(review.read_bytes())==REVIEW and m.e.h(server.read_bytes())==SERVER_SHA256,'exact exchange review and native server bundle required')
    pairs=[]
    for realm,qs in ((1,(1,)),(2,(1,2)),(3,(1,2,3))):
        for q in qs:
            a,b,n,raw,food=descriptor(realm,q);pairs.append({'realm':realm,'quality':q,'slot':SLOT,'cost':n,'inputId':a,'outputId':b,
               'before':b64encode(profile(item(SLOT,a,n,raw))).decode(),'after':b64encode(profile(item(SLOT,b,1,food))).decode()})
    with TemporaryDirectory(prefix='origins-cook-single-slot-native-') as temp:
        t=Path(temp)
        with ZipFile(server) as z:cp=os.pathsep.join(z.extract(k,t) for k in z.namelist() if JAR_PATH.fullmatch(k) and '..' not in Path(k).parts)
        run=subprocess.run([java,'-Xmx900m','-cp',cp,str(Path(__file__).resolve().parents[1]/'qa/VanillaCookSingleSlotAudit.java')],input=json.dumps({'pairs':pairs}),text=True,capture_output=True,cwd=t,check=True,timeout=90)
    marker='Official 1.21.1 native NBT paths + ItemStack codec: six synthetic full 36-slot recipe exchanges, exact cost/count/slot, typed custom_data, 35 untouched slots per pair; no player or payout.'
    need(marker in run.stdout,'native audit did not attest source semantics')
    return {'schema':'origins/regional-cook-atomic-native-synthetic/1','review':REVIEW,'server':SERVER_SHA256,'nativeMessage':marker,'syntheticRecipePairs':6,'fullInventorySlotsPerPair':36,'nativeCountPredicateExact':True,'nativeItemStackCodecRoundtrip':True,'nativeTypedCustomDataExact':True,'untouchedSlotsPerPair':35,'nativePlayerTransactionObserved':False,'crossSaveXpCrashAtomic':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('review',type=Path);p.add_argument('server',type=Path);p.add_argument('out',type=Path);p.add_argument('--java',required=True);a=p.parse_args();proof=audit(a.review,a.java,a.server)
    with a.out.open('x') as fp:json.dump(proof,fp,sort_keys=True,indent=2);fp.write('\n')
    print(json.dumps(proof,sort_keys=True))
