"""Independent OFF Siltbud available/recovering geometry; no node or host changes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import ast,json,sys
HERE=Path(__file__).resolve().parent;WORLD=HERE.parents[1]
# Reuse the earlier reviewed generic geometry, OBB/SAT and exact Java/Blockbench export.
sys.path.insert(0,str(HERE.parent/'native_resource_form_review'))
from export import model,components,corners

SOURCE='economy/rushwater_siltbud_cook.py';SOURCE_SHA='cac3481f4cddf21fb3a40149c513399ba22814bb76dc3a92553062337aa2fdda'
WITNESS='economy/native/workshop/FinalPhysicalWitnessBook.java';WITNESS_SHA='10741f2a743025edbf4d7269c7a2466557c15fc4c295fc763252a54656ea8862'
HELPER='art/native_resource_form_review/export.py';HELPER_SHA='1f99771a383517215e82cf7030119eb2fd3a0c4b3da222e711819077c65a7513'
def need(x,m):
    if not x:raise ValueError(m)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def literal(p,key):
    return ast.literal_eval(next(n.value for n in ast.parse(p.read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==key for t in n.targets)))
def source():
    need(digest(WORLD/SOURCE)==SOURCE_SHA and digest(WORLD/WITNESS)==WITNESS_SHA and digest(WORLD/HELPER)==HELPER_SHA,'exact prior source required')
    d=WORLD/SOURCE
    need(literal(d,'HOST')==(945,69,596) and literal(d,'STAND')==(946,69,596) and literal(d,'COOLDOWN')==700 and literal(d,'LEASE')==80,'site contract changed')
    t=d.read_text()
    need("footprint={BED:'moss_block',HOST:'fern'}" in t and 'minecraft:fern[custom_data={{origins_rushwater:{{siltbud:1b,quality:{q}}}}}' in t,'source host or item changed')
    w=(WORLD/WITNESS).read_text()
    row=next(x for x in w.splitlines() if 'ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip' in x)
    for p in ('945,67,596,"minecraft:clay"','945,70,596,"minecraft:air"','946,68,596,"minecraft:clay"','946,69,596,"minecraft:air"','946,70,596,"minecraft:air"','945,68,596,"minecraft:moss_block"','945,69,596,"minecraft:fern"'):
        need('new Block('+p+')' in row,'exact native source witness changed')
    return {'sourceHost':[945,69,596],'sourceStand':[946,69,596],'host':'minecraft:fern','bed':'minecraft:moss_block',
      'sourceWitnessOnly':True,'nativeAnvilRecheckedHere':False,'cooldownTicks':700,'leaseTicks':80,'stockPerSuccess':1}
def convert(row):
    name,mat,c,s,axis,angle,faces=row
    lo=[round(x-a/2,5) for x,a in zip(c,s)];hi=[round(x+a/2,5) for x,a in zip(c,s)]
    return dict(name=name,material=mat,lo=lo,hi=hi,origin=c,axis=axis,angle=angle,faceMaterials=faces)
def describe(spec):
    need(spec['reviewOnly'] and spec['identity']['host']==[945,69,596] and spec['identity']['grades']==[1,2],'exact study scope')
    s=dict(spec);s['states']={k:[convert(p) for p in rows] for k,rows in spec['states'].items()}
    need(set(s['states'])=={'available','recovering'} and len(s['states']['available'])>len(s['states']['recovering']),'exact two states')
    for k,parts in s['states'].items():need(len(components(parts))==1,'disconnected geometry: '+k+': '+str([[parts[i]['name'] for i in c] for c in components(parts)]))
    need(sum('bud' in p['material'] for p in s['states']['recovering'])==0,'recovering node must not show ripe bulb')
    need(any(p['material']=='bud' for p in s['states']['available']),'available node must have bulb')
    return s
def export(out):
    contract=source();spec=json.loads((HERE/'manual.json').read_text());s=describe(spec)
    out.mkdir()
    rows=[model(s,k,out/k) for k in ('available','recovering')]
    proof={'schema':'origins/rushwater-siltbud-node-review-proof/1','reviewOnly':True,'sourceSHA256':SOURCE_SHA,
        'witnessSourceSHA256':WITNESS_SHA,'helperSHA256':HELPER_SHA,'manualSHA256':digest(HERE/'manual.json'),
        'identity':spec['identity'],'nativeSourceContract':contract,'states':rows,'geometryOrCollisionChanged':False,
        'nodeIssuedOrMounted':False,'actualHostOcclusionClaimed':False,'nativeClientVerified':False}
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    return proof
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(export(a.out),indent=2))
