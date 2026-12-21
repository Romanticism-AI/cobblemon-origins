"""Exact 153-identity source-only visual index; six proposal-native32 additions, no selectors."""
from pathlib import Path
from hashlib import sha256
from PIL import Image
import json,sys
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ART=HERE.parent;ROOT=ART.parent
sys.path[:0]=[str(ART/'signed_drop_native16_candidates'),str(ART/'early_drop_proposal_art'),str(ART),str(ROOT/'wildlife')]
from audit_coverage import audit as signed_audit,glyph,DROP_STUDIES
from audit_all_visuals import all_visuals
from archived_water_drop_redraw import draw,ENGLISH
from propose_early_drop_tables import proposal
from drop_item_registry import _descriptor
JUDGMENT={"Basalt Knuckle":"new dark angular ridge cluster, old native16 retains warm highlight contrast; both HOLD","Magikarp Scale":"new fan edge and growth arcs, may resemble a shell at native16; HOLD","Colored Feather":"new tapered quill with clear parted color vane, both retained","Psyduck Bill":"previous compact angular native16 still clearer at 16; retain prior as small-scale preference, new native32 alternative remains HOLD","Rat Tail":"new continuous tapered segmented curve; old native16 retained","Chime Tongue":"new weighted bronze clapper with genuine suspension aperture; old retained"}
SIX={('F001','Basalt Knuckle','rare_signature'),('F003','Magikarp Scale','common_specific'),('F004','Colored Feather','rare_signature'),('F005','Psyduck Bill','rare_signature'),('F006','Rat Tail','common_specific'),('F010','Chime Tongue','common_specific')}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def prior_images():
 r={}
 for slug,name,rows,pal,_ in DROP_STUDIES:
  if name in {'Basalt Knuckle','Rat Tail','Chime Tongue','Colored Feather'}:r[name]=glyph(rows,pal)
 for k in (41,251):r[ENGLISH[k]]=draw(k,16)
 need(set(r)=={s[1] for s in SIX},'exact six archived images')
 return r
def export(catalog,registry,out):
 source=HERE/'manual.json';doc=json.loads(source.read_text());need(doc['schema']=='origins/proposal-drop-identity-hand32/1' and doc['reviewOnly'] is True and digest(registry)==doc['registrySHA256'],'exact candidate artifact')
 reg=json.loads(registry.read_text());desc=reg['descriptors'];need(len(desc)==153 and reg['itemOriginCounts']=={'canonical':136,'proposal_only':17},'exact count')
 signed=signed_audit(catalog);need(len(signed['items'])==136 and signed['missing']==[],'exact canonical art coverage')
 early=all_visuals(catalog);need(early['familyDropRows']==26 and early['retainedArchiveVisuals']==6 and early['newDraftVisuals']==11,'exact early roster')
 rows=proposal(catalog.read_bytes())['rows'];earlyd={}
 for r in rows:
  for d in r['drops']:
   it=_descriptor(r['family'],d['name'],d['category'],True)
   if it.origin=='proposal_only':earlyd[it.identity]=(r['family'],d['name'],d['category'],it.model)
 need(len(earlyd)==17 and {x['identity'] for x in desc if x['origin']=='proposal_only'}==set(earlyd),'all exact 17 early identities recomputed')
 by={(a['family'],a['name'],a['category']):a for a in early['items']}
 missing={k for k,v in by.items() if v['visualStatus']=='archived exact-name visual'}
 need(missing==SIX and {(s['family'],s['label'],s['category']) for s in doc['studies']}==SIX,'six missing proposal-specific source rows')
 prior=prior_images();out.mkdir();new={}
 for s in doc['studies']:
  k=(s['family'],s['label'],s['category']);ident=s['identity']
  need(earlyd[ident]==(*k,s['candidateModelIdWitness']),'exact proposal descriptor witness')
  a=s['art'];im=Image.new('RGBA',(32,32));need(len(a['rows'])==32,'native raster height')
  for y,row in enumerate(a['rows']):
   need(len(row)==32,'native raster width')
   for x,i in enumerate(row):
    if i!='.':
     need(0<x<31 and 0<y<31,'transparent native margin')
     im.putpixel((x,y),tuple(bytes.fromhex(a['palette'][i][1:]))+(255,))
  sha=sha256(im.tobytes()).hexdigest();need(sha==a['rgbaSHA256'],'exact authored raw RGBA')
  orig=prior[k[1]];oldsha=sha256(orig.tobytes()).hexdigest();need(oldsha==by[k]['rgbaSha256'],'actual archived raster')
  slug=k[1].lower().replace(' ','_');im.save(out/(slug+'_new32.png'));orig.save(out/(slug+'_prior16.png'))
  new[ident]={'source':'art/proposal_drop_identity_hand32/manual.json','grid':[32,32],'rgbaSha256':sha,'priorSource':by[k]['source'],'priorGrid':[16,16],'priorRgbaSha256':oldsha,'family':k[0],'label':k[1],'category':k[2],'candidateModelIdWitness':s['candidateModelIdWitness'],'comparisonJudgment':JUDGMENT[k[1]],'reviewOnly':True,'activeSelectorAssigned':False}
 canonical={(r['name'],r['category']):r for r in signed['items']};index=[]
 for x in desc:
  ident=x['identity'];label=x['label'];cat=x['category']
  if x['origin']=='canonical':
   r=canonical[(label,cat)];proof={'source':r['source'],'study':r['study'],'grid':[16,16],'rgbaSha256':r['rgbaSha256']}
  elif ident in new:proof=new[ident]
  else:
   f,n,c,m=earlyd[ident];r=by[(f,n,c)];need(r['visualStatus']=='new draft candidate','existing exact proposal-specific art')
   proof={'source':r['source'],'grid':[16,16],'rgbaSha256':r['rgbaSha256'],'family':f,'label':n,'category':c,'candidateModelIdWitness':m}
  index.append({'identity':ident,'label':label,'category':cat,'origin':x['origin'],**proof,'reviewOnly':True,'activeSelectorAssigned':False})
 need(len(index)==len({r['identity'] for r in index})==153,'complete distinct identity index')
 proof={'reviewOnly':True,'runtimeChanged':False,'activeSelectorAssigned':False,'mountAuthorized':False,'nativeClientObserved':False,'registrySHA256':digest(registry),'manualSHA256':digest(source),'signedCatalogNames':136,'existingProposalSpecificNames':11,'newProposalSpecificNames':6,'totalUniqueIdentityCoverage':153,'familiesCanonical':77,'familiesEarly':13,'items':index}
 write(out/'Proof.json',proof);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('registry',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.registry,a.out)
