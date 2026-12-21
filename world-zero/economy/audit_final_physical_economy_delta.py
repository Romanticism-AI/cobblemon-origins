"""Byte-exact economics conservation across final corrected physical scope, OFF.
Only eight independently reviewed geometry/arm functions change; no recipe, stock, grade, wear, XP edits.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
import json
SOURCE='f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197'
FINAL='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
BG='ORIGINS-Canonical-Blackglass-Copper-OFF.zip';SF='ORIGINS-Canonical-Stormfern-OFF.zip';BGP='data/origins_canonical_blackglass/function/';SFP='data/origins_canonical_stormfern/function/'
SITES={'basalt_shoulder':(-1077,99,665),'calcite_rib':(-1031,94,713),'dry_fan':(-967,91,675)}
def h(b):return sha256(b).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def extract(raw):
 with ZipFile(BytesIO(raw)) as z:
  need(len(set(z.namelist()))==len(z.namelist()),'duplicate provider entries');return {n:z.read(n) for n in z.namelist() if n.startswith('data/')}
def run(old,final):
 need(h(old.read_bytes())==SOURCE and h(final.read_bytes())==FINAL,'exact source and final stage required')
 with ZipFile(old) as a,ZipFile(final) as b:
  prior={Path(n).name:a.read(n) for n in a.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')};current={Path(n).name:b.read(n) for n in b.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
  need(len(prior)==29 and len(current)==33 and set(prior)<=set(current),'wrong provider lineage')
  changed={k for k in prior if prior[k]!=current[k]};need(changed=={BG,SF},'unexpected old provider change')
  proof={}
  for name in sorted(changed):
   x=extract(prior[name]);y=extract(current[name]);need(set(x)==set(y),'provider executable roster changed');diff={n for n in x if x[n]!=y[n]}
   if name==BG:
    expected={BGP+kind+'/'+site+'.mcfunction' for site in SITES for kind in ('empty_or_existing','place')};need(diff==expected,'wrong Blackglass changed scope')
    for site,pt in SITES.items():
     pos=' '.join(map(str,pt));p=BGP+'empty_or_existing/'+site+'.mcfunction';before=x[p].decode().splitlines();after=y[p].decode().splitlines();need(before[:-4]==after[:-2] and before[-4:]==[f'execute if block {pos} minecraft:copper_ore run return 1',f'execute unless block {pos} minecraft:air run return 0',f'execute positioned {pos} if entity @e[dx=0,dy=1,dz=0] run return 0','return 1'] and after[-2:]==[f'execute unless block {pos} minecraft:copper_ore run return 0','return 1'],'Blackglass geometry guard differs')
     p=BGP+'place/'+site+'.mcfunction';need(y[p].decode().splitlines()==['execute if entity @a run return 0','execute unless score #armed owxb_gate matches 0 run return 0',f'return run function origins_canonical_blackglass:ore/{site}'],'Blackglass physical observation differs')
   else:
    expected={SFP+'operator/arm.mcfunction',SFP+'plant/overworld.mcfunction'};need(diff==expected,'wrong Stormfern changed scope')
    p=SFP+'operator/arm.mcfunction';before=x[p].decode().splitlines();after=y[p].decode().splitlines();checks=[f'execute unless function origins_canonical_stormfern:shape/{s} run return 0' for s in ('shelf','clay','bank')];need(after==before[:3]+checks+before[3:],'Stormfern arm only physical gate expected')
    p=SFP+'plant/overworld.mcfunction';before=x[p].decode().splitlines();after=y[p].decode().splitlines();need(after==before[:6]+checks+["return 1"] and before[-4:]==checks+["return 1"] and not any('setblock' in k for k in after),'Stormfern physical observer differs')
   proof[name]=dict(executableEntries=len(x),unchanged=len(x)-len(diff),exactChanged={n:{'before':h(x[n]),'after':h(y[n])} for n in sorted(diff)})
 return dict(schema='origins/final-physical-economy-delta-off/1',old=SOURCE,final=FINAL,retainedOtherProviders=27,reviewedGeometryFunctions=8,changedProviders=proof,economicsChanged=False,nativeWriterAuthorized=False,serverStarted=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('old',type=Path);p.add_argument('final',type=Path);a=p.parse_args();print(json.dumps(run(a.old,a.final),sort_keys=True))
