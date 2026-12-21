"""Audit existing native16 historical art border-contact risk; select stronger existing review art only."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont
import sys,json
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART))
from audit_native_pixel_coverage import (STUDIES,MATERIAL_STUDIES,EQUIPMENT_STUDIES,COMPONENT_STUDIES,DROP_STUDIES,TOOL_STUDIES,DAILY_STUDIES,ACTION_STUDIES,CONSUMABLE_STUDIES,PREP_STUDIES,ARCHIVAL_GEAR,ISSUED)
from pixel_studio_seed import glyph,connected
sys.path.insert(0,str(ART/'harvest_readability_choice'))
from review_existing import compare as harvest_compare
sys.path.insert(0,str(ART/'profession_readability_v2'))
from review_profession import review as profession_compare
EXPECTED={'frostpine_timber','stillwing_repair_kit','reedlock_poultice'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def rgba(im):return sha256(im.tobytes()).hexdigest()
def touching(im):
 x0,y0,x1,y1=im.getbbox()
 return [side for condition,side in ((x0==0,'left'),(y0==0,'top'),(x1==im.width,'right'),(y1==im.height,'bottom')) if condition]
def review():
 source=(*STUDIES,*MATERIAL_STUDIES,*EQUIPMENT_STUDIES,*COMPONENT_STUDIES,*DROP_STUDIES,*TOOL_STUDIES,*DAILY_STUDIES,*ACTION_STUDIES,*CONSUMABLE_STUDIES,*PREP_STUDIES,*ARCHIVAL_GEAR)
 require(len(source)==90 and len({r[0] for r in source})==90,'exact historical native16 study count')
 all_old={k:glyph(rows,pal) for k,name,rows,pal,_ in source};risk={k:im for k,im in all_old.items() if touching(im)}
 require(set(risk)==EXPECTED and all(touching(i)==['right'] for i in risk.values()),'exact border-contact finding changed; re-audit')
 manifest=json.loads((ART/'NATIVE-PIXEL-ISSUER-COVERAGE.json').read_text());literal={r['item']:r for r in manifest['items']}
 require(set(EXPECTED)<=set(ISSUED.values()) and all(literal[k]['nativeStudyRGBA256']==rgba(risk[k]) for k in EXPECTED),'historical issuer evidence mismatch')
 harvest,hp=harvest_compare();profession,large,pp=profession_compare(ART/'profession_readability_v2/manual.json')
 chosen={'frostpine_timber':harvest['frostpine_timber']['prior16'],
         'stillwing_repair_kit':profession['stillwing_repair_kit'][1],
         'reedlock_poultice':profession['reedlock_poultice'][1]}
 records=[]
 for k in sorted(EXPECTED):
    old,new=risk[k],chosen[k];require(new.size==(16,16) and connected(new) and not touching(new),'selected review art border clearance')
    row=literal[k]
    records.append({'key':k,'carrier':row['carrier'],'cmd':row['cmd'],'historicalOptionalFlatRoute':row['optionalFlatSpriteRoute'],
        'oldNativeRGBA':rgba(old),'oldBounds':list(old.getbbox()),'oldBorderContact':touching(old),'selectedExistingReviewRGBA':rgba(new),'selectedBounds':list(new.getbbox()),
        'selectedSource':'harvest prior16' if k=='frostpine_timber' else 'profession readability prior retained' if k=='stillwing_repair_kit' else 'profession readability authored16 alternative',
        'selectedBorderContact':touching(new),'visualHold':True,'runtimeBindingChanged':False})
 return risk,chosen,{'reviewOnly':True,'runtimeChanged':False,'newRasterCount':0,'nativeClientObserved':False,'historicalStudyCount':90,'borderContactStudies':3,'historicalIssuerSubset':13,
    'borderContactDoesNotProvePixelTruncation':True,'items':records}
def export(out):
 old,new,p=review();out.mkdir()
 for k,im in new.items():im.save(out/(k+'_margin_safe_review.png'))
 s=Image.new('RGB',(720,440),'#29363f');d=ImageDraw.Draw(s);f=ImageFont.load_default(size=14)
 d.text((9,7),'ORIGINS | Historical native16 border contact vs selected existing art',font=f,fill='#ead9b0')
 for i,r in enumerate(p['items']):
    k=r['key'];y=34+i*129;d.text((9,y),k.replace('_',' ').title(),font=f,fill='white')
    for j,(label,im) in enumerate((('Historical native16: right edge',old[k]),('Previously reviewed art: clear margin',new[k]))):
        x=9+j*350;d.text((x,y+21),label,font=f,fill='#e7dbb9')
        for z,bg in enumerate(('#b9bdb3','#20262a')):
            xx=x+z*169;yy=y+43;d.rectangle((xx,yy,xx+160,yy+77),fill=bg)
            s.paste(im,(xx+5,yy+14),im);big=im.resize((64,64),Image.Resampling.NEAREST);s.paste(big,(xx+49,yy+6),big)
 d.text((9,423),'Edge contact is a visual risk, not proof of missing pixels. No resource pack selector changes.',fill='#e2d3af')
 s.save(out/'Review.png');p['stockFreeReviewSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();export(a.out)
