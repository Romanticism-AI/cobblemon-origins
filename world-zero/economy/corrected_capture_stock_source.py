"""Independent Woodland capture stock source. Actual nursery crop sockets remain OFF."""
from pathlib import Path
from types import MappingProxyType
from capture_ball_economy_review import (COBBLEMON,RECIPE,TAG,APR,RAW,BALL,REALMS,Actual,h,need,canon,SURVEY,SURVEY_SHA)
from corrected_profession_sources import CorrectedSources,WOODLAND
from capture_nursery_native_design import release
from zipfile import ZipFile
from io import BytesIO
import json
EVIDENCE=Path(__file__).resolve().parents[1]/'qa/evidence'
PALETTE='1631f0a748fbc5850a34d10c00852b57184d55f5f925593d4336e0ec0f9bb16c'
GROUNDWORK='ce3a76341728f36e51ba210b7c971fae1d8ccda7bd0b631513673617cd6a7e83'
class Book:
 def __init__(self,terrain,providers,jar):
  self.sources=CorrectedSources(WOODLAND,terrain,providers)
  need(h(jar)==COBBLEMON,'exact Cobblemon jar')
  release(jar)
  with ZipFile(BytesIO(jar)) as z:
   r=z.read('data/cobblemon/recipe/poke_ball.json');t=z.read('data/cobblemon/tags/item/tier_1_poke_ball_materials.json')
   need(h(r)==RECIPE and h(t)==TAG,'released stock recipe/tag')
   recipe=json.loads(r);need(recipe['pattern']==[' t ','lcr',' b '] and recipe['result']=={'count':4,'id':BALL} and all(recipe['key'][k]=={'item':APR} for k in 'blrt') and recipe['key']['c']=={'tag':'cobblemon:tier_1_poke_ball_materials'} and json.loads(t)['values']==['#c:ingots/copper'],'exact physical crafting stock')
  palette=(EVIDENCE/'Dec22-Capture-Nursery-Native-Palette-Plan-OFF.json').read_bytes()
  groundwork=(EVIDENCE/'Dec22-Capture-Nursery-Groundworks-OFF.json').read_bytes()
  need(h(palette)==PALETTE and h(groundwork)==GROUNDWORK and h(SURVEY.read_bytes())==SURVEY_SHA,'exact nursery design and survey')
  p=json.loads(palette);g=json.loads(groundwork);s=json.loads(SURVEY.read_bytes())
  self.stage=self.sources.stage;self.geometry=self.sources.geometry;self.packset=self.sources.packset
  self.identity=h(canon(dict(schema='origins/corrected-capture-stock-source/1',stage=self.stage,geometry=self.geometry,packset=self.packset,palette=h(palette),groundwork=h(groundwork),recipe=RECIPE,tag=TAG,jar=COBBLEMON,survey=SURVEY_SHA)))
  actual=Actual(terrain);nodes={};count=0
  try:
   changes={d['id']:{tuple(c['at']):c['after'] for c in d['changes']} for d in g['details']}
   survey={n['id']:n for r in REALMS for n in s['realms'][r]['nodes']}
   for n in p['nodes']:
    i=n['id'];src=survey[i];need(n['realm'] in REALMS and n['materialOutput']==src['resource'],'exact regional stock node')
    guards=dict(changes[i]);sx,sy,sz=n['stance'];guards[(sx,sy-1,sz)]=src['stanceSupport'];guards[(sx,sy,sz)]='minecraft:air';guards[(sx,sy+1,sz)]='minecraft:air'
    for q in n['states']:guards[tuple(q['at'])]='minecraft:copper_ore' if n['materialOutput']==RAW else 'minecraft:air'
    for q in n['rayAirCells']:guards[tuple(q)]='minecraft:air'
    for pos,material in guards.items():actual.guard(*pos,material);count+=1
    nodes[i]=MappingProxyType(dict(realm=n['realm'],resource=n['materialOutput'],target=tuple(n['target']),states=tuple((tuple(q['at']),canon(q['state'])) for q in n['states'])))
  finally:actual.z.close()
  need(len(nodes)==15 and sum(v['resource']==APR for v in nodes.values())==12,'exact stock census')
  self.nodes=MappingProxyType(nodes);self.guards=count
