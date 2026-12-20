"""Rebuild the exact editable held studies, ensure inventory art remains unchanged.

No game, pack binding, client or approval; this verifies independent source exports.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]


def require(ok,message):
    if not ok:raise ValueError(message)


def digest(data):return sha256(data).hexdigest()
def jsonhash(path):return digest(json.dumps(json.loads(path.read_text()),sort_keys=True).encode())
def proof_entries(value):return [value] if 'spriteRGBA' in value else list(value.values())


def export(source,out):
    subprocess.run([sys.executable,str(source.parent/'export_review.py'),str(source),str(out)],check=True)
    models=list(out.glob('assets/*/models/item/*.json'))
    require(models and not any(out.rglob('pack.mcmeta')),'review must not be installable')
    proof=proof_entries(json.loads((out/'Proof.json').read_text()))
    for row in proof:
        require(row.get('mounted') is False and row.get('gameIssued') is False and row.get('nativeClientVerified') is False,'review cannot promote runtime approval')
    icons=list(out.glob('assets/*/textures/item/*inventory.png'))
    require(icons,'missing native 16px inventory icon')
    raw=set()
    for p in icons:
        with Image.open(p) as im:
            require(im.size==(16,16) and im.mode=='RGBA','exact native icon raster required')
            raw.add(digest(im.tobytes()))
    require(raw=={row['spriteRGBA'] for row in proof},'export proof does not match raster')
    for model in models:
        j=json.loads(model.read_text());require(j.get('elements') and 'overrides' not in j,'independent source geometry, no selector')
        for name in j['textures'].values():
            ns,tail=name.split(':',1);require((out/'assets'/ns/'textures'/(tail+'.png')).is_file(),'missing exact model texture')
    return models,raw


def review(root,out):
    evidence=root/'world-zero/qa/evidence'; rows=[]
    files=sorted(evidence.glob('Held-Study-*.json'));require(len(files)>=12,'held-study evidence missing')
    out.mkdir()
    for p in files:
        v=json.loads(p.read_text());base=root/v['baseSourcePath'];require(base.is_file() and digest(base.read_bytes())==v['baseSourceSHA256'],'base source changed: '+p.name)
        edit=base.parent.with_name(base.parent.name+'_held_v2')/'manual_source.json'
        old,old_icons=export(base,out/(p.stem+'-old'));new,new_icons=export(edit,out/(p.stem+'-new'))
        accepted=proof_entries(v['proof']);require(old_icons==new_icons=={r['spriteRGBA'] for r in accepted},'inventory changed '+p.name)
        require({jsonhash(m) for m in new}=={r['modelJsonSha256'] for r in accepted},'exact new model changed '+p.name)
        require(len(old)==len(new),'geometry variant count changed '+p.name)
        uv=sum(6*len(json.loads(m.read_text())['elements']) for m in new)
        require(uv==sum(r['uvFacesVerified'] for r in accepted),'face count mismatch '+p.name)
        rows.append({'study':p.stem,'nativeIconRgba':sorted(new_icons),'modelCanonicalSha256':sorted(jsonhash(m) for m in new),'modelVariants':len(new),'faceCount':uv,'visualApproval':False})
    result={'schema':'origins/held-studies-rebuild/1','studies':rows,'modelVariants':sum(r['modelVariants'] for r in rows),'nativeClient':False,'selectedForGame':False}
    (out/'Held-Studies-Rebuild.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');return result


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);args=a.parse_args();print(json.dumps(review(ROOT,args.out),indent=2))
