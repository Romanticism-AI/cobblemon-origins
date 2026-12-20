"""Exact source-candidate coverage, never an art approval or equipment grant."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path,PurePosixPath
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'world-zero/equipment'))
from signature_equipment_registry import CATALOG,_pieces


def require(ok,why):
    if not ok:raise ValueError(why)


def verify(catalog,manifest=None,root=ROOT):
    path=root/'world-zero/art/signature_source_candidates.json' if manifest is None else manifest
    content=catalog.read_bytes();require(sha256(content).hexdigest()==CATALOG,'exact approved catalog source')
    specs,_,_=_pieces(json.loads(content)); expected={(p.family,p.label):(p.role,p.name_and_slot_evidence,p.slot) for p in specs.values()}
    v=json.loads(path.read_text());require(v['schema']=='origins/signature-art-source-audit/3' and v['catalogSha256']==CATALOG,'source audit schema/catalog')
    require(v['candidateIsNotQualityApproval'] is True and v['nativeClientApprovedCountClaimed']==v['runtimeBindingCountClaimed']==0,'never claim runtime coverage')
    found=set();miss=[];families=set();sources=set()
    for f in v['families']:
        for r in f['pieces']:
            key=f['id'],r['label'];require(key not in found and key in expected,'unknown or duplicate candidate row')
            found.add(key);role,evidence,slot=expected[key];require(f['role']==role and r['sourceNameStatus']==evidence and (r['slot'].casefold() if r['slot'] else None)==slot,'changed identity/slot '+str(key))
            require(r['nativeClientApproved'] is False and r['runtimeBindingVerified'] is False,'candidate cannot be mounted')
            seen=set()
            for a in r['sourceCandidates']:
                p=PurePosixPath(a['path']);require((p.parts[:2]==('world-zero','art') or str(p)=='world-zero/regional/build_rift_ring_art.py') and '..' not in p.parts and not p.is_absolute() and str(p) not in seen,'invalid candidate source path');seen.add(str(p));sources.add(str(p))
                file=root/str(p);require(file.is_file() and file.resolve().is_relative_to(root.resolve()) and sha256(file.read_bytes()).hexdigest()==a['sourceSha256'],'exact source missing/changed '+str(p))
                require(a['tracked'] is True and a['evidence'] in {'exact_family_and_label','exact_named_path','named_pixel_reference'},'unknown source provenance')
            if not seen:miss.append(key)
            else:families.add(key[0])
    require(found==set(expected),'omitted design row');require(len(found)==106 and len(families)==90 and len(miss)==3,'review coverage changed; separate versioned evidence required')
    require(set(miss)=={('F002','Decoy Balloon'),('F003','Crownfin Sword'),('F010','Resonant Bell')},'unratified art rows silently promoted')
    require((v['familyCount'],v['namedPieces'],v['familiesWithSourceCandidates'],v['piecesWithSourceCandidates'],v['unmatchedPieces'])==(90,106,90,103,3),'false summary count')
    return {'candidateRows':103,'namedPieces':106,'families':90,'uniqueSources':len(sources),'unmatched':miss,'nativeClientApproval':False,'equipmentActivation':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);a=p.parse_args();print(json.dumps(verify(a.catalog),indent=2))
