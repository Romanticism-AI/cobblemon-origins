"""Complete exact proposal-only visual inventory; signed F014–F090 unchanged."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
from render_proposal import audit,ROOT,require,HOLDS
ART=ROOT/'art'
sys.path.insert(0,str(ART/'signed_drop_native16_candidates'))
from audit_coverage import audit as signed_audit,connected,glyph,DROP_STUDIES
sys.path.insert(0,str(ART))
from archived_water_drop_redraw import draw,ENGLISH
from propose_early_drop_tables import proposal

def all_visuals(catalog):
    _,new=audit(Path(__file__).with_name('manual.json'),catalog)
    signed=signed_audit(catalog)
    signed_rows={x['name']:x for x in signed['items'] if x['category']=='common_shared'}
    earlier={}
    for s,n,rs,pal,_ in DROP_STUDIES:
        if n in ('Basalt Knuckle','Rat Tail','Chime Tongue','Colored Feather'):
            im=glyph(rs,pal)
            require(im.mode=='RGBA' and im.size==(16,16) and connected(im),'old art shape')
            earlier[n]={'rgbaSha256':sha256(im.tobytes()).hexdigest(),'source':'pixel_studio_drops.py','study':s}
    for slot in (41,251):
        name=ENGLISH[slot];im=draw(slot,16)
        require(im.mode=='RGBA' and im.size==(16,16) and connected(im),'archived fish drop art shape')
        earlier[name]={'rgbaSha256':sha256(im.tobytes()).hexdigest(),'source':'archived_water_drop_redraw.py','study':str(slot)}
    # Early archival label evidence supports art identity only, not approval.
    require(set(earlier)=={'Basalt Knuckle','Rat Tail','Chime Tongue','Colored Feather','Magikarp Scale','Psyduck Bill'},'exact archive labels')
    proposal_rows=proposal(catalog.read_bytes())['rows']
    new_rows={(r['family'],r['name'],r['category'],r['nameBasis']):r for r in new['items']}
    records=[]
    for row in proposal_rows:
        for d in row['drops']:
            key=(row['family'],d['name'],d['category'],d['name_basis'])
            name=key[1]
            if key in new_rows:
                proof={'rgbaSha256':new_rows[key]['rgbaSha256'],'source':'early_drop_proposal_art/manual.json','visualStatus':'new draft candidate','heldAmbiguity':HOLDS.get(name)}
            elif d['category']=='common_shared':
                p=signed_rows[name];proof={'rgbaSha256':p['rgbaSha256'],'source':p['source'],'study':p['study'],'visualStatus':'retained exact shared signed name'}
            else:
                proof={**earlier[name],'visualStatus':'archived exact-name visual'}
            records.append({'family':key[0],'name':name,'category':key[2],'nameBasis':key[3],**proof,'mountAuthorized':False})
    distinct={r['name'] for r in records}
    require(len(records)==26 and len(distinct)==24 and len({r['family'] for r in records})==13,'proposal scope')
    return {'schema':'origins/early-drop-proposal-visual-breadth/1','proposalOnly':True,'namedUniqueMaterials':len(distinct),
            'familyDropRows':len(records),'families':13,'newDraftVisuals':len(new_rows),'retainedArchiveVisuals':len(earlier),
            'retainedDistinctSignedSharedVisuals':len(distinct)-len(new_rows)-len(earlier),'signedCoverageChanges':0,
            'nativeClientObserved':False,'mountAuthorized':False,'items':records}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    a.out.write_text(json.dumps(all_visuals(a.catalog),indent=2)+'\n')
