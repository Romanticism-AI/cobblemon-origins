"""Separate exact Stage33 physical/packset comparison. No implicit approval."""
from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile
import json,re
from verify_guardian_multi_arena import records,payload,chunk_key,decode,sha,need,AIR
from build_level36_solo_fallback_scope import MAP as PRIOR
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
GEOMETRY='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
PACKSET='8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873'
LEVEL='9674934dcae992fa61be2216b9cfed05cf4e30ee276bca3f35a589ea2a45cfec'
PREFIX='ORIGINS-Staged-Physical-33-OFF/'
STAGED_PROOF='e765b6064e6fdb232ee37c92bf7846dc7bcb8aeeae62c07f6a8ba26bc4b0608c'
PINS={
 'guardian_multi_arenas-full-v3-physical-commercial.json':'b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b',
 'reedglass-optional-pair-31db.json':'a135fc16d306d50a358bfb48384215357d5d4148de05c6d592d3d7817fa2fb78',
 'reedglass-canonical-solo-31db.json':'7f328a93d56c186a7149e34cbd1acaa2f75dd57520d50f464c2bd23d2bd098f4',
 'level36-stock-solo-fallback-31db.json':'75438fd327617c13a03a3c5df3690cd84c4eb18b2bacee9be14c6e24bdc53199'}
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()+b'\n'
def inventory(v):return sha(''.join(f'{n}:{h}\n' for n,h in sorted(v.items())).encode())
def compare(prior,stage):
    need(sha(prior.read_bytes())==PRIOR and sha(stage.read_bytes())==STAGE,'wrong independent staged archives')
    root=Path(__file__).parent;layouts={}
    for name,pin in PINS.items():
        raw=(root/name).read_bytes();need(sha(raw)==pin,'wrong retained prior witness manifest');layouts[name]=json.loads(raw)
    with ZipFile(prior) as a,ZipFile(stage) as b:
        need(len(a.namelist())==len(set(a.namelist())) and len(b.namelist())==len(set(b.namelist())),'duplicate source members')
        old={n:sha(a.read(n)) for n in a.namelist() if re.fullmatch(r'region/r\.-?\d+\.-?\d+\.mca',n)}
        new={n.removeprefix(PREFIX):sha(b.read(n)) for n in b.namelist() if re.fullmatch(PREFIX+r'region/r\.-?\d+\.-?\d+\.mca',n)}
        need(set(old)==set(new) and len(old)==55,'different full world region inventory')
        packs={n.removeprefix(PREFIX+'datapacks/'):sha(b.read(n)) for n in b.namelist() if re.fullmatch(PREFIX+r'datapacks/[A-Za-z0-9_.-]+\.zip',n)}
        need(len(packs)==33 and sha(canonical(packs)[:-1])==PACKSET,'wrong exact Stage33 packset')
        need(sha(b.read(PREFIX+'level.dat'))==LEVEL,'wrong exact stage level.dat')
        proof_raw=b.read('STAGED-Review-Proof.json');need(sha(proof_raw)==STAGED_PROOF,'changed exact staged proof')
        staged=json.loads(proof_raw)
        need(staged['geometry']==GEOMETRY and staged['regions']==new and staged['packs']==packs and staged['enabled']==['vanilla'] and
             staged['eulaAccepted'] is staged['mountAuthorized'] is staged['serverStarted'] is staged['nativeHostMounted'] is False,'stage not exact disabled composition')
        @lru_cache(None)
        def chunk(z,n,cx,cz):
            prefix='' if z==a else PREFIX
            return decode(payload(p),cx,cz) if (p:=region(z,n).get(chunk_key(cx,cz))) else None
        @lru_cache(None)
        def region(z,n):return records(z.read(('' if z==a else PREFIX)+n))
        def read(z,n,x,y,zz):
            c=chunk(z,n,x//16,zz//16);return c.get((x%16,y,zz%16),AIR) if c is not None else None
        rows=[]
        for name,p in layouts.items():
            for row in p.get('rows',p.get('sites',[p])):
                pins={};changes=[];seen=set()
                for x,y,z,expected in row['witnesses']:
                    q=(x,y,z);need(q not in seen,'duplicate prior witness');seen.add(q)
                    n=f'region/r.{x//512}.{z//512}.mca';need(read(a,n,*q)==expected,'prior witness mismatch')
                    pins[n]={'prior':old[n],'stage33':new[n]}
                    actual=read(b,n,*q)
                    if actual!=expected:changes.append(dict(at=q,prior=expected,stage33=actual))
                expected_pins=row['regionSha256']
                if isinstance(expected_pins,str):need(len(pins)==1 and next(iter(pins.values()))['prior']==expected_pins,'prior raw region pin differs')
                else:need({n.removeprefix('region/'):v['prior'] for n,v in pins.items()}==expected_pins,'prior raw multi-region pin differs')
                rows.append(dict(manifest=name,site=row.get('site','reedglass'),total=len(seen),preserved=len(seen)-len(changes),
                    changed=changes,regions=pins,independentNewScopeRequired=True))
        need(sum(r['total'] for r in rows)==3454,'wrong complete witness inventory')
        return dict(schema='origins/stage33-guardian-witness-comparison/1',priorGeometrySha256=PRIOR,mapGeometrySha256=GEOMETRY,
            stageArchiveSha256=STAGE,stagePacksetSha256=PACKSET,stageLevelDatSha256=LEVEL,stageProofSha256=STAGED_PROOF,priorManifests=PINS,
            priorRegionInventorySha256=inventory(old),stageRegionInventorySha256=inventory(new),changedRegions=[n for n in sorted(old) if old[n]!=new[n]],
            stagePacks=packs,stageRegions=new,rows=rows,approval=False,activation=False,operatorAuthority=False,nativeInstalled=False)
def separate(prior,stage):
    c=compare(prior,stage);need(all(not r['changed'] for r in c['rows']),'changed physical witness requires new design')
    root=Path(__file__).parent;out={}
    for file,pin in PINS.items():
        prior=json.loads((root/file).read_bytes());rows=[r for r in c['rows'] if r['manifest']==file]
        result=dict(schema='origins/stage33-separate-guardian-geometry-review/1',priorManifestSha256=pin,priorMapGeometrySha256=PRIOR,
            mapGeometrySha256=GEOMETRY,stageArchiveSha256=STAGE,stagePacksetSha256=PACKSET,stageRegionInventorySha256=c['stageRegionInventorySha256'],
            comparisonSha256=sha(canonical(c)),scope=file,physicalRows=[],approval=False,activation=False,nativeInstalled=False,operatorAuthority=False)
        original=prior.get('rows',prior.get('sites',[prior]))
        for r,proof in zip(original,rows):
            copied={k:v for k,v in r.items() if k not in ('regionSha256','priorRegionSha256','mapSha256','mapGeometrySha256','activation','approval',
                                                           'nativeInstalled','explicitSeparatePacksetApprovalRequired','changedWitnesses')}
            copied['stage33RegionSha256']={n:pin['stage33'] for n,pin in proof['regions'].items()}
            copied['priorRegionSha256']={n:pin['prior'] for n,pin in proof['regions'].items()}
            result['physicalRows'].append(copied)
        out[file.replace('.json','-stage33.json')]=result
    return c,out
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--prior',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    c,files=separate(a.prior,a.stage);a.out.mkdir(parents=True,exist_ok=True)
    files['stage33-guardian-witness-comparison.json']=c
    for file,data in files.items():
        raw=canonical(data);(a.out/file).write_bytes(raw);print(file,sha(raw))
