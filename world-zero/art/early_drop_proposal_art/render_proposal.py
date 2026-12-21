"""Render only eleven distinct proposal-only drop studies; no runtime identifiers or grants."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'art/canonical_inventory_alternatives'))
from export_review import render,require
sys.path.insert(0,str(ROOT/'wildlife'))
from propose_early_drop_tables import proposal

EXPECTED={
'F002':{'Soft Down','Harmonic Filament'},'F003':{'Currentbright Scale'},
'F006':{'Escape Fang'},'F007':{'Rift Splinter'},'F008':{'Permafrost Core'},
'F009':{'Float Sac'},'F010':{'Resonant Orb'},'F011':{'Fallen Star'},
'F012':{'Abyssal Spool'},'F013':{'Nocturne Lens'},
}
HOLDS={'Soft Down':'down vs pink feather','Currentbright Scale':'scale vs reflective chip',
       'Permafrost Core':'ice vs blue gemstone','Float Sac':'membrane vs amber flask',
       'Resonant Orb':'bell alloy vs generic bead','Nocturne Lens':'lens vs ring or bead',
       'Harmonic Filament':'filament vs curled cord'}
def audit(source,catalog):
    raw=catalog.read_bytes()
    draft=proposal(raw)
    exact={(r['family'],d['name'],d['category'],d['name_basis']) for r in draft['rows'] for d in r['drops']}
    v=json.loads(source.read_text())
    require(v['schema']=='origins/early-drop-proposal-art/1' and v['catalogSHA256']==draft['catalog_sha256']
            and v['unbound'] is True and v['proposalOnly'] is True,'exact unbound proposal schema')
    expected={(f,n) for f,ns in EXPECTED.items() for n in ns}
    seen=set();slugs=set();items=[]
    for row in v['studies']:
        m=row['manual'];slug=row['study'];key=m['family'],m['name']
        require(slug not in slugs and slug.isascii() and slug.replace('_','').isalnum(),'invalid or duplicate slug')
        require(key in expected and key not in seen,'unexpected or duplicate study')
        require((*key,m['category'],m['nameBasis']) in exact,'proposal identity changed')
        seen.add(key);slugs.add(slug)
        im=render(row)
        require(im.size==(16,16) and min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'native size/margin')
        items.append((slug,im,{'family':key[0],'name':key[1],'category':m['category'],'nameBasis':m['nameBasis'],
                     'rgbaSha256':sha256(im.tobytes()).hexdigest(),'heldAmbiguity':HOLDS.get(key[1])}))
    require(seen==expected,'missing proposal art studies')
    proof={'reviewOnly':True,'proposalOnly':True,'catalogSha256':draft['catalog_sha256'],
           'nativeClientObserved':False,'mountAuthorized':False,'signedDropCoverageChanges':0,
           'newProposalArtCount':len(items),'heldAmbiguityCount':len(HOLDS),'items':[x[2] for x in items]}
    return items,proof

def export(source,catalog,out):
    items,proof=audit(source,catalog)
    out.mkdir()
    for slug,im,_ in items:im.save(out/(slug+'.png'))
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('source','catalog','out'):p.add_argument(name,type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
