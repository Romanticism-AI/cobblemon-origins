"""Separate OFF three-realm nursery design using actual released Cobblemon plant states.

Produces exact additive palette plans only with independently re-read cb094 terrain;
never writes Anvil, registers a block, authorizes credits, or substitutes vanilla
foliage for a Cobblemon crop. Native BlockState codec and actual support-tag proof
must independently pass before any physical archive may use this plan.
"""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json,math
from capture_ball_economy_review import (APR, RAW, GEOMETRY, COBBLEMON, REALMS,
  SURVEY, SURVEY_SHA, Review, Actual, PASSABLE, h, need, canon)
LEAF='cobblemon:apricorn_leaves'
LOG='cobblemon:apricorn_log'
ORE='minecraft:copper_ore'
DIRECTIONS={(0,0,-1):'north',(0,0,1):'south',(-1,0,0):'west',(1,0,0):'east'}
PINS={
 'data/cobblemon/tags/block/apricorn_leaves.json':'7213919f2679f335804762f3a71cca597c97cf5cc1333d8b0abd0ccd95e59c51',
 'assets/cobblemon/blockstates/red_apricorn.json':'218eb973f9902179bb1848938c38348370d81e52ccb6a73efcdcc8a5e6a72b7c',
 'assets/cobblemon/models/block/apricorn_stage_3.json':'0817042e53e55c961618a6b35d55516b3e42656a78a41051c0949df6174403a2',
 'assets/cobblemon/models/block/apricorn_leaves.json':'e97044255915701e55228288d7d29559a0009b42667219c4e55f78e79f7dae7c',
 'com/cobblemon/mod/common/block/ApricornBlock.class':'f71f5c0f798b7af71852a5035367b42b41bbd01e852275f8c836ba0c07b1b975',
 'data/cobblemon/loot_table/blocks/red_apricorn.json':'9ef53eca61d0a7302c57658e7ea205d6f870a035bd98c360720e8a4b6ca23f76',
}
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def state(name,**props):return {'Name':name,**({'Properties':props} if props else {})}
def leaf(distance):return state(LEAF,distance=str(distance),persistent='true',waterlogged='false')
def release(jar):
 need(h(jar)==COBBLEMON,'exact released Cobblemon block assets required')
 with ZipFile(BytesIO(jar)) as z:
  need(all(h(z.read(k))==v for k,v in PINS.items()),'released crop assets changed')
  tag=json.loads(z.read('data/cobblemon/tags/block/apricorn_leaves.json'))
  bc=json.loads(z.read('assets/cobblemon/blockstates/red_apricorn.json'))['variants']
  leaves=json.loads(z.read('assets/cobblemon/blockstates/apricorn_leaves.json'))
  log=json.loads(z.read('assets/cobblemon/blockstates/apricorn_log.json'))
  need(tag=={'values':[LEAF]} and set(bc)=={f'age={age},facing={face}' for age in range(4) for face in DIRECTIONS.values()},'unexpected native crop state/tag')
  need(all(bc[f'age=3,facing={face}']['model']=='cobblemon:block/red_apricorn' for face in DIRECTIONS.values()),'mature fruit model')
  need(leaves['variants']['']['model']=='cobblemon:block/apricorn_leaves' and set(log['variants'])=={'axis=x','axis=y','axis=z'},'native leaf/trunk assets')
  return {'releasedJar':COBBLEMON,'assetPins':PINS,'supportTag':'cobblemon:apricorn_leaves','stateAge':[0,1,2,3],'faces':list(DIRECTIONS.values()),'nativeRegistryLoaded':False}
def footprint(n,realm,occupied,read):
 """Deterministic shrub. Fruit is at eye-accessible surveyed host+1 (or +2 on a one-block upslope); a native
 leaf is exactly one block in crop's facing direction, itself over a trunk.
 Prefer the back side, then left/right only (no blocking the surveyed stance)."""
 host=tuple(n['host']);stance=tuple(n['stance'])
 if n['resource']==RAW:
  need(host not in occupied and read(host)=='minecraft:air','copper source occupied')
  return {host:state(ORE)},host,None
 need(n['resource']==APR,'unsupported nursery stock')
 back=tuple(x-y for x,y in zip(host,stance))
 choices=[back,(-back[2],0,back[0]),(back[2],0,-back[0])]
 passable=set(PASSABLE)|{'minecraft:air','minecraft:water','minecraft:brown_mushroom'}
 for lift in (1,2):
  fruit=add(host,(0,lift,0))
  for face in choices:
   support=add(fruit,face);root=add(support,(0,-1,0));earth=add(root,(0,-1,0));crown=add(support,(0,1,0))
   base={fruit:state(APR,age='3',facing=DIRECTIONS[face]),support:leaf(1),root:state(LOG,axis='y'),crown:leaf(2)}
   if any(p in occupied or read(p)!='minecraft:air' for p in base):continue
   material=read(earth)
   if material is None or material in passable:continue
   # A compact asymmetric shrub crown, not a leaf cube masquerading as fruit.
   # Articuno's crowns are low wind-pruned; Zapdos spreads sideways; Moltres
   # leans inward to the sheltered trunk. Every optional cell independently checked.
   side=(-face[2],0,face[0]) if realm!='Moltres' else (face[2],0,-face[0])
   branch=add(crown,side)
   if branch not in occupied and branch not in base and read(branch)=='minecraft:air':base[branch]=leaf(3)
   if realm=='Zapdos':
    branch=add(support,tuple(-v for v in side))
    if branch not in occupied and branch not in base and read(branch)=='minecraft:air':base[branch]=leaf(2)
   return base,fruit,support
 raise ValueError('no fully additive grounded shrub footprint at '+n['id'])

def visible_cells(stance,target,fruit_face=None):
 # Exact mature model's fruit body center: local y=6/16, attached side
 # offset 5/16 from center. This is geometry-only, not native hitbox/client.
 sx,sy,sz=stance;tx,ty,tz=target
 eye=(sx+.5,sy+1.62,sz+.5);aim=(tx+.5,ty+.5,tz+.5)
 if fruit_face is not None:
  dx,_,dz=next(d for d,f in DIRECTIONS.items() if f==fruit_face)
  aim=(tx+.5+dx*5/16,ty+6/16,tz+.5+dz*5/16)
 cells={tuple(math.floor(a+(b-a)*i/128) for a,b in zip(eye,aim)) for i in range(129)}
 cells.discard(target)
 return eye,aim,sorted(cells)

def plan(jar,geometry,survey):
 evidence=release(jar);review=Review(jar,geometry,survey)
 s=json.loads(survey);g=Actual(geometry)
 # Protect all surveyed foot/head/jump envelope in all routes, not just five stances.
 occupied=set()
 for realm in REALMS:
  for x,y,z in s['realms'][realm]['route']:
   occupied.update((x,y+i,z) for i in (-1,0,1,2))
  for n in s['realms'][realm]['nodes']:
   x,y,z=n['host'];occupied.add((x,y-1,z))
 nodes=[];cells={}
 def read(p):
  try:return g.get(*p)
  except KeyError:return None
 try:
  for realm in REALMS:
   for n in s['realms'][realm]['nodes']:
    old_count=len(cells)
    layout,target,support=footprint(n,realm,occupied|set(cells),read)
    need(not layout.keys()&cells.keys() and all(read(p)=='minecraft:air' for p in layout),'non-additive or overlapping nursery layout')
    cells.update(layout)
    need(len(cells)-old_count==len(layout),'native layout overlap')
    face=layout[target].get('Properties',{}).get('facing')
    eye,aim,ray=visible_cells(tuple(n['stance']),target,face)
    need(all(read(p)=='minecraft:air' and p not in cells for p in ray),'actual fruit/ore eye ray blocked '+n['id'])
    rootGround=None if support is None else add(support,(0,-2,0))
    nodes.append({'id':n['id'],'realm':realm,'materialOutput':n['resource'],'surveyHost':n['host'],'stance':n['stance'],
      'eye':list(eye),'modelAim':list(aim),'rayAirCells':[list(p) for p in ray],
      'rootGround':None if rootGround is None else {'at':list(rootGround),'material':read(rootGround)},
      'target':list(target),'support':None if support is None else list(support),'states':[{'at':list(p),'state':v} for p,v in sorted(layout.items())]})
 finally:g.z.close()
 need(len(nodes)==15 and sum(n['materialOutput']==APR for n in nodes)==12,'wrong 3-realm nursery census')
 result={'schema':'origins/capture-nursery-native-design/1','geometry':GEOMETRY,'survey':SURVEY_SHA,'release':evidence,
         'nodes':nodes,'addedPaletteCells':len(cells),'oldOccupiedChanges':0,'signedSurveyRoundTripEdges':review.cert,
         'oldSurveySupportHeadroomGuards':90,'rayGeometryChecked':15,'routeEnvelopeCells':len(occupied),'physicalAnvilWritten':False,'nativePaletteCodecVerified':False,'nativeWorldSupportTagVerified':False,
         'ordinaryVanillaHarvestSuppressed':False,'nativeHostMounted':False,'stockCreditAuthorized':False}
 return result
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('jar',type=Path);p.add_argument('geometry',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 result=canon(plan(a.jar.read_bytes(),a.geometry.read_bytes(),SURVEY.read_bytes()))+b'\n'
 with a.output.open('xb') as f:f.write(result)
