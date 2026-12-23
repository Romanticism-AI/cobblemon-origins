"""Exact six selected flat signature source comparisons; native32 review only."""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import json,itertools
from pixels import ART,make
EXPECTED={
'flockfork_sight':('F027','fee84d5ef33e3b0754ab0512b82b7b7f130c6f36974ad34442276c5eeac9387b'),
'quarry_knuckles':('F046','bb170e11b5cb70762c9ec499ce63edd721f7e08a22666862419eb3ce5549222f'),
'pulsebound_wraps':('F051','be09890ba0557cbdc07d9372b3303148c5adef1c6f533a5bdd0a74fd56e88b1d'),
'mitosis_lens':('F058','ef14aa544e4d6a9fc15418146f1c9dc8325d807b6e503ebf430ac0d38bfd5506'),
'hewn_shelter':('F069','8469baadaea1603f4c46610a3d849952342cdb7781f680084a1036c9ff9675a8'),
'surveyors_jaw':('F085','2d65527b5fd65ade3feecc621c5ed8491888905befa0019b585493155fc75ec6')}
INDEX='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176'
HERE=Path(__file__).resolve().parent
DIRECTION={'flockfork_sight':'Parallel wooden sight rails with bronze crossbar and side feather; compare directly because old32 already reads as parallel fork.', 'quarry_knuckles':'Two rectangular beveled slate forearm slabs with visible wraps, not an unrecognizable coin.', 'pulsebound_wraps':'Closed wrapped gray fist, stepped knuckle ridge and distinct cyan pulse seam; no boxing glove silhouette.', 'mitosis_lens':'One green capsule between two visibly open iron rings, short wrapped handle; not goggles.', 'hewn_shelter':'Basalt masonry courses, exposed warm board edge, true rectangular center hand opening.', 'surveyors_jaw':'Two mechanical jaws holding a square survey stake; no pill/pet silhouette.'}
def h(x):return sha256(x).hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def image_bytes(im):
 f=BytesIO();im.save(f,'PNG',optimize=False);return f.getvalue()
def archive(files):
 f=BytesIO()
 with ZipFile(f,'w',compression=ZIP_DEFLATED,compresslevel=9)as z:
  for n,b in sorted(files.items()):
   info=ZipInfo(n,(1980,1,1,0,0,0));info.compress_type=ZIP_DEFLATED;z.writestr(info,b)
 return f.getvalue()
def opaque(im):return {(x,y)for y in range(im.height)for x in range(im.width)if im.getpixel((x,y))[-1]}
def components(points):
 p=set(points);counts=[]
 while p:
  q=[p.pop()];n=1
  while q:
   x,y=q.pop()
   for dx,dy in itertools.product((-1,0,1),repeat=2):
    z=x+dx,y+dy
    if z in p:p.remove(z);q.append(z);n+=1
  counts.append(n)
 return sorted(counts)
def text(d,xy,s,n=15,b=False,c='#eae1d5'):d.text(xy,s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill=c)
def review(out,comparison):
 im=Image.new('RGB',(1330,1000),'#222b34');d=ImageDraw.Draw(im);text(d,(19,10),'NATIVE32 SIGNATURE INVENTORY · SIX IDENTITY ALTERNATIVES',28,True);text(d,(19,49),'Actual selected source on left, original hand-keyed candidate on right. Native32 & 16px inventory previews; no selection changes.',16)
 for i,(row,a,b) in enumerate(comparison):
  x=15+(i%3)*439;y=89+(i//3)*451;text(d,(x+1,y),row['family']+' · '+row['label'],18,True)
  d.rounded_rectangle((x,y+28,x+425,y+421),radius=7,fill='#333d47')
  for j,(img,label)in enumerate(((a,'SELECTED PRIOR'),(b,'V4 CANDIDATE'))):
   xx=x+14+j*210;text(d,(xx,y+40),label,13,True);c=img.resize((160,160),Image.Resampling.NEAREST);d.rectangle((xx,y+65,xx+159,y+224),fill='#777771');im.paste(c,(xx,y+65),c)
   for k,co in enumerate(('#bcb8af','#292d38')):
    xx1=xx+k*49;d.rectangle((xx1,y+244,xx1+39,y+283),fill=co);c=img.resize((32,32),Image.Resampling.NEAREST);im.paste(c,(xx1+4,y+248),c)
    d.rectangle((xx1,y+301,xx1+39,y+340),fill=co);c=img.resize((16,16),Image.Resampling.NEAREST);im.paste(c,(xx1+12,y+313),c)
   mask=Image.new('RGBA',img.size,(224,222,212,255));mask.putalpha(img.getchannel('A'));mask=mask.resize((64,64),Image.Resampling.NEAREST);im.paste(mask,(xx+96,y+250),mask)
  text(d,(x+14,y+351),'32px · light/dark + silhouette',12,c='#b7c6ca');text(d,(x+14,y+372),'16px previews are downsamples, not new native16 art.',12,c='#b7c6ca')
 im.save(out/'Review.png')
def build(choices,sources,out):
 out.mkdir(parents=True,exist_ok=False);need(set(ART)==set(EXPECTED),'exact six art identities');index=HERE.parents[1]/'equipment/stage33_signature_native_carriers.json';need(h(index.read_bytes())==INDEX,'exact carrier index');registry={r['identity']:r for r in json.loads(index.read_text())['rows']};choices={r['identity']:r for r in json.loads(choices.read_text())['items']};files={};records=[];compare=[]
 for key,(family,prior_hash)in EXPECTED.items():
  uid='origins_signature:'+family.lower()+'/'+key;r=registry[uid];p=choices[uid];need(r['family']==family and p['mode']=='flat'and p['inventoryRGBA']==prior_hash and p['label']==r['label'],'exact source identity and current flat selection');prior=Image.open(sources/p['inventoryCandidate']/'icon.png').convert('RGBA');need(h(prior.tobytes())==prior_hash,'exact selected prior source bytes')
  new=make(key);need(new.size==(32,32)and set(new.getchannel('A').tobytes())=={0,255},'true native32 binary alpha');q=opaque(new);b=new.getbbox();need(min(b[:2])>0 and b[2]<32 and b[3]<32,'true safe pixel margins');need(h(new.tobytes())!=prior_hash,'changed original candidate');cc=components(q);need(len(cc)==1,'connected intentional silhouette')
  raw=image_bytes(new);path='review-only/inventory/'+key+'.png';files[path]=raw;(out/(key+'.png')).write_bytes(raw)
  row=dict(identity=uid,family=family,species=r['species'],label=r['label'],selectedPriorRGBA=prior_hash,priorDimensions=prior.size,candidateRGBA=h(new.tobytes()),candidatePNG=h(raw),candidateDimensions=new.size,bounds=b,opaquePixels=len(q),components=cc,direction=DIRECTION[key],visualApproved=False,selectedChanged=False)
  records.append(row);compare.append((row,prior,new))
 need(len(set(r['candidateRGBA']for r in records))==6,'six unique hand-keyed originals');summary=dict(schema='origins/selected-six-signature-inventory-review/1',records=records,activeSelectionChanged=False,modelSelectorAssigned=False,productionMounted=False,visualApproved=False);raw=(json.dumps(summary,indent=2,sort_keys=True)+'\n').encode();(out/'Proof.json').write_bytes(raw);files['Proof.json']=raw;data=archive(files);need(data==archive(files),'deterministic optional candidate archive');(out/'Six-Signature-Inventory-OFF.zip').write_bytes(data);review(out,compare);return summary
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('choices',type=Path);p.add_argument('sources',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(build(a.choices,a.sources,a.out),sort_keys=True))
