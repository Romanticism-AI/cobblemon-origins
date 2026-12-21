"""Assemble a NEW expanded-geometry rehearsal with exact dormant canonical packs.

This is intentionally a separate non-authorizing format. The original
Trial-Verification.json is stored as a canonical BASE source witness,
not rewritten to pretend the runtime was tested against expanded terrain.
No server, EULA, player, world installation, or activation.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
import json,os,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD))
from build_private_rehearsal_save import CFG,REGION,PACKS,ARCHIVE,load_packs
from build_exploration_save import native_metadata,zip_item
from platform_bootstrap_doctor import read_level
from audit_expanded_runtime_block_contracts import audit as block_audit,BASE,RUNTIME,CANDIDATES
from verify_iceglass_exterior_routes import run as route_audit

FINAL=CANDIDATES['iceglass-exterior']
OLD_REHEARSAL='cbe3e092444c7a75544a20d1519de581206b88ec5c4f48fae67b274b7398ef44'
SERVER='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
NAME='ORIGINS-Expanded-Rehearsal-OFF'
FROM='ORIGINS-Private-Rehearsal'
TOP={'Expanded-World-Review.json','Canonical-Source-Verification.json','World-Region-SHA256.json',
     'Fixed-Block-Audit.json','Signed-Dry-Route-Audit.json','server.properties.example','whitelist.json.example','LEEME.txt'}
def sha(raw):return sha256(raw).hexdigest()
def pin(path,expected):need(sha(path.read_bytes())==expected,'wrong exact input '+path.name)
def need(ok,why):
    if not ok:raise ValueError(why)
def save_json(z,name,d):zip_item(z,name,json.dumps(d,indent=2,sort_keys=True).encode()+b'\n')

def source_data(terrain,runtime,source):
    with ZipFile(terrain) as t:
        receipt=json.loads(t.read('geometry-receipt.json'))
        expected=receipt['regions']
        regions={n:t.read(n) for n in t.namelist() if REGION.fullmatch(n)}
        need(len(regions)==55 and set(regions)==set(expected),'unexpected region inventory')
        need(all(sha(raw)==expected[n]['sha256'] for n,raw in regions.items()),'geometry member digest mismatch')
        need(receipt['terrain_chunks']==16685 and receipt['dry_blocks']==48451521,'unexpected final geometry census')
    with ZipFile(runtime) as r:
        packs,trial=load_packs(r,BASE)
    with ZipFile(source) as s:
        level=s.read(FROM+'/level.dat')
        need(all(s.read(FROM+'/datapacks/'+n)==raw for n,raw in packs.items()),'canonical source pack drift')
        need(s.read('Trial-Verification.json')==trial,'canonical source trial receipt drift')
    read_level(level,ARCHIVE,PACKS)
    return regions,packs,trial,level

def validate(output,terrain,runtime,source):
    regions,packs,trial,level=source_data(terrain,runtime,source)
    with ZipFile(output) as z:
        names=z.namelist()
        expected=TOP|{NAME+'/level.dat'}|{NAME+'/'+n for n in regions}|{NAME+'/datapacks/'+n for n in packs}
        need(len(names)==len(set(names)) and set(names)==expected,'unexpected staged members')
        need(z.read(NAME+'/level.dat')==level and z.read('Canonical-Source-Verification.json')==trial,'source metadata differs')
        need(all(z.read(NAME+'/'+n)==raw for n,raw in regions.items()),'expanded region member differs')
        need(all(z.read(NAME+'/datapacks/'+n)==raw for n,raw in packs.items()),'expanded canonical runtime drift')
        index=json.loads(z.read('World-Region-SHA256.json'))
        need(index=={'source_geometry_sha256':FINAL,'regions':{n:sha(raw) for n,raw in regions.items()}},'invalid region index')
        note=json.loads(z.read('Expanded-World-Review.json'))
        fixed=json.loads(z.read('Fixed-Block-Audit.json'))
        routes=json.loads(z.read('Signed-Dry-Route-Audit.json'))
        need(note['geometry']==FINAL and note['runtimeSource']==RUNTIME and
            note['oldRuntimeSourceRegion']==BASE and note['nativeGameplayVerified'] is False
            and note['mountAuthorized'] is False and note['allDefaultGatesUnarmed'] is True
            and note['fixedAuditSha256']==sha(z.read('Fixed-Block-Audit.json'))
            and note['routeAuditSha256']==sha(z.read('Signed-Dry-Route-Audit.json'))
            and fixed['allFixedTruthPreserved'] is True and fixed['candidate']==FINAL
            and routes['candidate']==FINAL and routes['runtimeVerified'] is False,'incorrect expanded review scope')
        cfg={**CFG,'level-name':NAME}
        need(z.read('server.properties.example')==''.join(f'{k}={v}\n' for k,v in cfg.items()).encode()
            and z.read('whitelist.json.example')==b'[]\n','non-pristine configuration')
    return {'exactExpandedRegions':len(regions),'exactCanonicalPacks':len(packs),'originalLevelMetadata':True,
            'archiveSha256':sha(output.read_bytes()),'geometry':FINAL,'mountAuthorized':False,'nativeGameplayVerified':False}

def build(terrain,base,runtime,source,parent,signed,server,out,java='java'):
    for p,h in ((terrain,FINAL),(base,BASE),(runtime,RUNTIME),(source,OLD_REHEARSAL),(server,SERVER)):pin(p,h)
    need(out.suffix=='.zip' and not os.path.lexists(out),'choose a new candidate ZIP')
    fixed=block_audit(runtime,base,terrain,'iceglass-exterior')
    need(fixed['fixedOccurrences']==1735 and fixed['allFixedTruthPreserved'],'blocked canonical fixed block predicate')
    routes=route_audit(parent,terrain,signed)
    need(routes['globalRoutes']['preservedSignedDistances']==42,'signed travel contract changed')
    regions,packs,trial,level=source_data(terrain,runtime,source)
    fixedraw=json.dumps(fixed,indent=2,sort_keys=True).encode()+b'\n'
    routeraw=json.dumps(routes,indent=2,sort_keys=True).encode()+b'\n'
    note={'schema':'origins/expanded-rehearsal-review/1','geometry':FINAL,'runtimeSource':RUNTIME,
          'oldRuntimeSourceRegion':BASE,'oldRehearsalSource':OLD_REHEARSAL,
          'fixedAuditSha256':sha(fixedraw),'routeAuditSha256':sha(routeraw),
          'staticAbsolutePredicates':1735,'dynamicPredicatesUnverified':fixed['relativeOccurrences'],
          'allDefaultGatesUnarmed':True,'nativeGameplayVerified':False,'mountAuthorized':False,
          'runtimePacksInstalledOnServer':False,'nativeClientObserved':False}
    with TemporaryDirectory(dir=out.parent) as d:
        folder=Path(d);native_metadata(folder,level,ARCHIVE,java,server,mode=2)
        temp=folder/'candidate.zip'
        with ZipFile(temp,'x') as z:
            for n,raw in sorted(regions.items()):zip_item(z,NAME+'/'+n,raw)
            zip_item(z,NAME+'/level.dat',level)
            for n,raw in packs.items():zip_item(z,NAME+'/datapacks/'+n,raw)
            zip_item(z,'Canonical-Source-Verification.json',trial)
            save_json(z,'World-Region-SHA256.json',{'source_geometry_sha256':FINAL,'regions':{n:sha(raw) for n,raw in regions.items()}})
            save_json(z,'Expanded-World-Review.json',note)
            zip_item(z,'Fixed-Block-Audit.json',fixedraw);zip_item(z,'Signed-Dry-Route-Audit.json',routeraw)
            zip_item(z,'server.properties.example',''.join(f'{k}={v}\n' for k,v in {**CFG,'level-name':NAME}.items()).encode())
            zip_item(z,'whitelist.json.example',b'[]\n')
            zip_item(z,'LEEME.txt',('ORIGINS · ensayo de geometría ampliada y mecánicas canónicas desactivadas\n'
              'No es una alfa terminada ni un servidor preparado para producción. No iniciar ni sustituir una partida.\n'
              '55 regiones, 18 paquetes de origen y 42 distancias de campaña comprobadas.\n'
              'El comprobante canónico pertenece al mapa base; la nueva auditoría compara el mapa ampliado.\n'
              'Faltan condiciones dinámicas, pruebas autenticadas, captura, combate, recompensas y aprobación visual.\n').encode())
        result=validate(temp,terrain,runtime,source)
        os.link(temp,out)
    return dict(result,officialMetadataParser=True,serverStarted=False,eulaCreated=False,
                existingWorldWritten=False,staticFixedTruth=True,preservedSignedRoutes=42)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('terrain','base','runtime','source','parent','signed','server','out'):p.add_argument(key,type=Path)
    a=p.parse_args();print(json.dumps(build(**vars(a)),indent=2))
