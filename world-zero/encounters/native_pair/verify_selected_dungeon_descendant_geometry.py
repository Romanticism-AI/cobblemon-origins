"""Independently re-read exact historical dungeon raw states on any explicit
candidate native descendant. No region-byte assumption, no auto repin/permit."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from fractions import Fraction as F
from itertools import product
import json,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/p) for p in ('qa','continental','platform','encounters')]
from verify_signed_population_current_map import geom
from stage33_return_routes import ROUTES
from stage33_egg_contacts import CONTACTS
from verify_stage33_egg_geometry import ray
BASE='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
HERE=Path(__file__).resolve().parent
PINS={
'guardian_multi_arenas-full-v3-physical-commercial-stage33.json':'cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d',
'level36-stock-solo-fallback-31db-stage33.json':'db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3',
'reedglass-canonical-solo-31db-stage33.json':'de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016',
'reedglass-optional-pair-31db-stage33.json':'bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b'}
def sha(x):return sha256(x).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def verify(base,candidate,pin):
    need(sha(base.read_bytes())==BASE and sha(candidate.read_bytes())==pin and pin!=BASE,'wrong exact explicit descendant')
    groups={}
    for file,p in PINS.items():
        raw=(HERE/file).read_bytes();need(sha(raw)==p,'changed selected signed source '+file)
        for row in json.loads(raw)['physicalRows']:
            site=row.get('site','reedglass')
            groups[file+'/'+site]=[(tuple(x[:3]),x[3]) for x in row['witnesses']]
    # Released stock Alpha size of Camerupt slightly exceeds the former 3-wide
    # native seat. Exact original floor and 3 blocks of air across full 5x5.
    groups['ashencrown/alpha-body-expanded']=[((x,y,z),'minecraft:smooth_basalt' if y==160 else 'minecraft:air') for x in range(196,201) for z in range(2138,2143) for y in range(160,164)]
    survey=json.loads((HERE/'stage33-survey-anchor-review.json').read_bytes())
    for row in survey['rows']:
        groups['survey/'+row['site']]=[((x,y+dy,z),a['support'] if dy==-1 else 'minecraft:air') for a in row['stations'] for x,y,z in [a['exactAnchor']] for dy in (-1,0,1)]
    for site,(_,pads) in ROUTES.items():
        groups['return/'+site]=[((x,y+dy,z),'minecraft:'+m if dy==-1 else 'minecraft:air') for x,y,z,m in pads for dy in (-1,0,1)]
    for site,(target,adj,pads) in CONTACTS.items():
        groups['egg/'+site]=[(tuple(x[:3]),'minecraft:'+x[3]) for x in (target,*adj)]+[((x,y+dy,z),'minecraft:'+m if dy==-1 else 'minecraft:air') for x,y,z,m in pads for dy in (-1,0,1)]
    counts={};region_names=set();union=set();ray_count=0
    with ZipFile(base) as a,ZipFile(candidate) as b:
        need(len(a.namelist())==len(set(a.namelist())) and len(b.namelist())==len(set(b.namelist())),'duplicate region member')
        old,_,_=geom(a);new,_,_=geom(b)
        for group,cells in groups.items():
            proof=[]
            for p,wanted in cells:
                if not wanted.startswith('minecraft:'):wanted='minecraft:'+wanted
                x,y=old(p),new(p);need(x==y and x['Name']==wanted,'changed dungeon raw state '+group+' '+str(p)+' '+str(x)+' -> '+str(y))
                proof.append([list(p),x]);union.add(p);region_names.add(f'region/r.{p[0]//512}.{p[2]//512}.mca')
            counts[group]=dict(cells=len(cells),rawProofSha256=sha(json.dumps(proof,sort_keys=True,separators=(',',':')).encode()))
        for site,(target,adj,pads) in CONTACTS.items():
            seen=set()
            for x,y,z,_ in pads:
                for dx,dz,dy in product((F(-3,10),F(0),F(3,10)),(F(-3,10),F(0),F(3,10)),(F(-3,40),F(0),F(3,40))):
                    start=(x+F(1,2)+dx,y+F(162,100)+dy,z+F(1,2)+dz);end=tuple(v+F(1,2) for v in target[:3])
                    h,c=ray(start,end,lambda p:old(p)['Name'].removeprefix('minecraft:'))
                    h2,c2=ray(start,end,lambda p:new(p)['Name'].removeprefix('minecraft:'))
                    need(h==h2==target[:3] and c==c2 and all(old(p)==new(p) for p in c),'changed exact native ritual ray '+site);seen.update(c);ray_count+=1
            union.update(seen)
            counts['egg-ray/'+site]=dict(cells=len(seen),nativePositiveRays=54,rawProofSha256=sha(json.dumps([[p,old(p)] for p in sorted(seen)],sort_keys=True,separators=(',',':')).encode()))
        regions=[dict(region=n,baselineSha256=sha(a.read(n)),candidateSha256=sha(b.read(n))) for n in sorted(region_names)]
    need(ray_count==162,'incomplete exact egg ray cohort')
    return dict(schema='origins/stage33-selected-dungeon-descendant-raw-retention/1',baselineSha256=BASE,candidateSha256=pin,groups=counts,uniqueRawCells=len(union),nativePositiveEggRays=ray_count,regions=regions,activation=False,approval=False,actualNativeBattle=False)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--base',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);p.add_argument('--candidate-sha',required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();result=verify(a.base,a.candidate,a.candidate_sha);raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();a.out.open('xb').write(raw);print(sha(raw),result['uniqueRawCells'],result['nativePositiveEggRays'])
