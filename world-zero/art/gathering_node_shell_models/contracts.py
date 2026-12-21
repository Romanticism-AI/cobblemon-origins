"""Exact node contract source pins: no native activation, collision or placement."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
from collections import defaultdict
from io import BytesIO
from PIL import Image
import ast,json,base64,sys,importlib.util,math
HERE=Path(__file__).resolve().parent;ART=HERE.parent;ROOT=ART.parent
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
sp=importlib.util.spec_from_file_location('node_geometry_math',ART/'twinfin_glaive/export_review.py');geo=importlib.util.module_from_spec(sp);sp.loader.exec_module(geo)
PINS={'forge_economy.py':'1ce23dca9fbf2c44815db99aaa1c7256036d720cc0ec8db4ca0b836027859145','canonical_frostpine.py':'7343b89b6030c7be2fee19fa15044290ede8d20c1c2c5a9a278c0f8d6c381bd2',
 'canonical_stormfern.py':'94333d29bb51e2599a0cb25f3c7305d186d932b5a5e4a22a0856a535268ad77b',
 'realm_harvest.py':'e0960bc80a76f7df462182703718e16fe319838897a20cb7fd768c04ae42391f',
 'moltres/blackglass_copper_hosts.py':'76519997a946bfcc66cc8244fe8c913f8101ce889c3c1f84c8945553c8e44e02',
 'moltres/canonical_blackglass.py':'c4dd839417a4aaa6bf0e066fb3de6b09acd77b132fb0098f5d2b433c7d0dfc7d',
 'continental/frostiron_training.py':'92f1fd9450acb2d0c87c45fe7b84ff64462b27d7c3af3484d7b0fc224a4174e6',
 'continental/iceglass_frostiron_workface.py':'14d564cbc9102e34f821074acdf97cde77d2a9a0faecc57eccd8cf46022d5f25'}
FACES=('north','east','south','west','up','down')
EXPECTED={'blackglass_copper':('Blackglass Copper','minecraft:copper_ore','minecraft:raw_copper',423233),
          'frostpine_timber':('Frostpine Timber','minecraft:stripped_spruce_log','minecraft:stick',423211)}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def literal(path,name):
 v=ast.parse((ROOT/path).read_text())
 x=[n.value for n in v.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
 require(len(x)==1,'exact source literal '+name);return ast.literal_eval(x[0])
def face(host,feet):
 delta=tuple(b-a for a,b in zip(host,feet));require(delta in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1)),'adjacent work face')
 return {(1,0,0):'east',(-1,0,0):'west',(0,0,1):'south',(0,0,-1):'north'}[delta]
def contracts():
 require({n:digest(ROOT/n) for n in PINS}==PINS,'exact source pins changed')
 p=literal('moltres/blackglass_copper_hosts.py','PROFILE');require((p['name'],p['host'],p['material'],p['cmd'])==('Blackglass Copper','copper_ore','raw_copper',423233),'exact Blackglass profile')
 nodes=literal('moltres/blackglass_copper_hosts.py','NODES')
 ore=[dict(label=n,host=h,feet=f,workFace=face(h,f),support=base) for n,h,f,base in nodes]
 t=literal('canonical_frostpine.py','BINDINGS');timber=[dict(label=n,host=h,feet=f,workFace=face(h,f),trunkHeight=height) for k,n,j,h,f,height in t]
 fc=(ROOT/'canonical_frostpine.py').read_text();bc=(ROOT/'moltres/canonical_blackglass.py').read_text();herb=(ROOT/'canonical_stormfern.py').read_text()
 require('give(\'stick\',423211' in fc and 'minecraft:stripped_spruce_log' in fc and literal('canonical_frostpine.py','COOLDOWN')==600,'Frostpine exact host/carrier')
 require('COOLDOWN, LEASE, WEAR, HITS = 700, 100, 3, 3' in bc and 'minecraft:copper_ore' in bc,'Blackglass exact host/cooldown')
 require("'fern',423230,'string',423231,500" in herb and 'The host stays rooted' in herb,'Stormfern exact host/carrier/cooldown')
 training=(ROOT/'continental/frostiron_training.py').read_text();require(literal('forge_economy.py','ORE')['Articuno']==('Frostiron Ore','Frostiron Ingot','minecraft:iron_ore') and 'ORE_MODEL,INGOT_MODEL=423213,423214' in training and "('raw_iron',ORE_MODEL)" in training and 'supervised:1b' in training,'exact scoped training ore contract')
 work=(ROOT/'continental/iceglass_frostiron_workface.py').read_text();require("'faceBlock':'minecraft:terracotta'" in work and "'prospectMaterial':'Frostiron Ore'" in work,'Frostiron workface remains inert')
 return {'blackglass_copper':{'anchors':ore,'recoveryTicks':700},'frostpine_timber':{'anchors':timber,'recoveryTicks':600},
         'stormfern_fiber':{'host':'minecraft:fern','harvestedCarrier':'minecraft:string','harvestedCMD':423231,'recoveryTicks':500,'excludedReason':'Native crossed plant remains rooted; overlay would need separately proven occlusion/placement, not claimed.'},
         'frostiron_ore':{'legacyOreHost':'minecraft:iron_ore','supervisedTrainingHarvestedCarrier':'minecraft:raw_iron','supervisedTrainingHarvestedCMD':423213,'commercialWorkface':'minecraft:terracotta','commercialIssuerClaimed':False,'excludedReason':'Existing Iceglass workface is inert prospect; do not imply an activated commercial iron node or receipt.'}}
