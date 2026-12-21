"""Check fresh room controller against exact historical item reservations.

This does not convert a newer compiled runtime into a historical registry
input or authorize any item, combat mechanics, drop, server or client.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'wildlife'),str(WORLD/'equipment')]
from drop_item_registry import Registry, RUNTIME_PIN, CLIENT_PINS, _checked_archive, audit_pack
from signature_equipment_registry import _pieces, _audit_pack, CATALOG

ROOM='datapacks/ORIGINS-Canonical-Room-Authority-OFF.zip'
PROOF='Trial-Verification.json'
DOCS={'READ-ROOM-AUTHORITY.md','READ-DROP-TABLES.md'}
ALLOWED={ROOM,PROOF,*DOCS}


def require(ok,message):
    if not ok:raise ValueError(message)


def hash_bytes(v):return sha256(v).hexdigest()


def report_and_members(z):
    members=set(z.namelist());report=json.loads(z.read(PROOF))
    packs=report['packs'];hashes=report['pack_sha256']
    require(report['schema']=='origins/private-runtime-trial/1' and report['verified_native_parser'] is True
            and report['live_server'] is False and report['live_client'] is False
            and report['all_default_gates_unarmed'] is True,'not a closed parser-verified stock runtime')
    require(len(packs)==18 and len(set(packs))==18 and set(packs)==set(hashes) and
            {f'datapacks/{p}' for p in packs}=={n for n in members if n.startswith('datapacks/')},'wrong exact runtime provider inventory')
    require(CLIENT_PINS.keys()<={n for n in members if n.startswith('client-assets/')},'missing exact client assets')
    for p in packs:require(hash_bytes(z.read('datapacks/'+p))==hashes[p],'compiled provider digest drift '+p)
    for n,h in CLIENT_PINS.items():require(hash_bytes(z.read(n))==h,'immutable client model pack drift '+n)
    return report,members


def compare(old,fresh):
    with _checked_archive(old) as a,_checked_archive(fresh) as b:
        ar,an=report_and_members(a);br,bn=report_and_members(b)
        require(an==bn,'outer archive inventory changed')
        changed={n for n in an if a.read(n)!=b.read(n)}
        require({ROOM,PROOF}<=changed<=ALLOWED,'unexpected current runtime changes: '+str(sorted(changed)))
        require(ar['packs']==br['packs'],'provider order changed')
        require(set(ar)==set(br),'stock proof schema changed')
        require(all(ar[k]==br[k] for k in ar if k!='pack_sha256'),'stock proof scope changed')
        require({p for p in ar['packs'] if ar['pack_sha256'][p]!=br['pack_sha256'][p]}=={ROOM.split('/',1)[1]},'unexpected provider digest delta')
        return sorted(changed),br


def verify(catalog,old,fresh):
    require(hash_bytes(catalog)==CATALOG and hash_bytes(old)==RUNTIME_PIN,'exact historical catalog/runtime pins required')
    reference=Registry(catalog,old)
    changed,report=compare(old,fresh)
    _,_,equipment_slots=_pieces(json.loads(catalog))
    drop_slots={n for item in reference.items.values() for n in (item.model,item.model+1)}
    require(not drop_slots&equipment_slots,'reserved drop/gear model collision')
    audits={}
    with _checked_archive(fresh) as z:
        for p in sorted({f'datapacks/{n}' for n in report['packs']}|CLIENT_PINS.keys()):
            blob=z.read(p)
            audits[p]={'drop':audit_pack(blob,reference.items,drop_slots),'equipment':_audit_pack(blob,equipment_slots)}
    return {'schema':'origins/current-registry-compatibility/1','historicalRuntimeSha256':RUNTIME_PIN,
            'currentRuntimeSha256':hash_bytes(fresh),'catalogSha256':CATALOG,
            'changedOuterMembers':changed,'checkedActualMembers':audits,
            'dropCandidateCount':len(reference.items),'equipmentReservedModelCount':len(equipment_slots),
            'newRegistryAuthority':False,'liveServer':False,'liveClient':False,'itemIssuanceVerified':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('catalog','historical','fresh','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    result=verify(a.catalog.read_bytes(),a.historical.read_bytes(),a.fresh.read_bytes())
    with a.out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
