"""Exact detached pilot inventory candidates; no rebind to issuance."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
import json,itertools
from pixels import make
HERE=Path(__file__).resolve().parent
EXPECTED={'trackplate_greaves':('F028','9a9fca3b3ee67ae6cd6237f17fae8f8f77dd25d9c2c38d943e9e5b1c84859eba','Cleaner separated steel-blue boots; old is richer but noisy at native16. Candidate only for independent review.'),'pursuit_horn':('F075','1506a6363c70ffc211d30ae4e7c20108b5c33ab02e40f7338983b43135dee82b','Old silhouette is fuller and ceramic shading richer; keep original selected, alternative is a study only.')}
def h(x):return sha256(x).hexdigest()
def need(v,msg):
 if not v:raise ValueError(msg)
def archive(files):
 f=BytesIO()
 with ZipFile(f,'w',compression=ZIP_DEFLATED,compresslevel=9)as z:
  for key,val in sorted(files.items()):
   info=ZipInfo(key,(1980,1,1,0,0,0));info.compress_type=ZIP_DEFLATED;z.writestr(info,val)
 return f.getvalue()
def connected(im):
 remain={(x,y)for y in range(32)for x in range(32)if im.getpixel((x,y))[-1]};q=[remain.pop()]
 while q:
  x,y=q.pop()
  for dx,dy in itertools.product((-1,0,1),repeat=2):
   z=x+dx,y+dy
   if z in remain:remain.remove(z);q.append(z)
 return not remain
def build(choices,sources,out):
 out.mkdir(parents=True,exist_ok=False);rows={r['identity']:r for r in json.loads(choices.read_text())['items']};reg=HERE.parents[1]/'equipment/stage33_signature_native_carriers.json';need(h(reg.read_bytes())=='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176','exact carrier index');reg={r['identity']:r for r in json.loads(reg.read_text())['rows']};files={};proof=[]
 im=Image.new('RGB',(980,475),'#29323b');d=ImageDraw.Draw(im)
 def txt(p,s,n=15,b=False):d.text(p,s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n),fill='#eae1d5')
 txt((12,10),'PAID-PILOT SIGNATURE INVENTORY · REVIEW OFF',25,True);txt((12,44),'Exact original selected icons unchanged. Native32 candidates are independent review only.',15)
 for i,(key,(family,pin,decision))in enumerate(EXPECTED.items()):
  uid='origins_signature:'+family.lower()+'/'+key;r=rows[uid];catalog=reg[uid];need(r['inventoryRGBA']==pin and r['mode']=='flat'and catalog['family']==family and catalog['detachedEligible'],'exact selected detached pilot identity');prior=Image.open(sources/r['inventoryCandidate']/'icon.png').convert('RGBA');need(h(prior.tobytes())==pin,'exact old selected inventory RGBA');a=make(key);need(a.size==(32,32)and set(a.getchannel('A').tobytes())=={0,255}and connected(a),'manual connected native32 binary alpha');b=a.getbbox();need(min(b[:2])>0 and b[2]<32 and b[3]<32 and h(a.tobytes())!=pin,'clean original margins and distinct candidate');f=BytesIO();a.save(f,'PNG');raw=f.getvalue();(out/(key+'.png')).write_bytes(raw);files['review-only/'+key+'.png']=raw
  proof.append(dict(identity=uid,label=r['label'],family=family,species=catalog['species'],selectedPriorRGBA=pin,priorDimensions=prior.size,candidateRGBA=h(a.tobytes()),candidateDimensions=a.size,candidatePNG=h(raw),bounds=b,decision=decision,activeSelectionChanged=False,visualApproved=False))
  x=10+i*485;txt((x,81),family+' · '+r['label'],19,True)
  for j,(c,label)in enumerate(((prior,'EXACT SELECTED'),(a,'NEW CANDIDATE'))):
   xx=x+j*235;txt((xx+4,111),label,14,True);u=c.resize((192,192),Image.Resampling.NEAREST);d.rectangle((xx+8,138,xx+199,329),fill='#797970');im.paste(u,(xx+8,138),u)
   for k,co in enumerate(('#b9b7b0','#30313b')):
    xxx=xx+12+k*52;d.rectangle((xxx,347,xxx+39,386),fill=co);im.paste(c,(xxx+4,351),c);d.rectangle((xxx,403,xxx+39,442),fill=co);v=c.resize((16,16),Image.Resampling.NEAREST);im.paste(v,(xxx+12,415),v)
   mask=Image.new('RGBA',c.size,(220,217,205,255));mask.putalpha(c.getchannel('A'));mask=mask.resize((64,64),Image.Resampling.NEAREST);im.paste(mask,(xx+127,365),mask)
 summary=dict(schema='origins/paid-pilot-inventory-art-review/1',records=proof,currentSelectedSourceUnchanged=True,signatureReceiptPolicyUnchanged=True,productionMounted=False,selectorAssigned=False,visualApproved=False);raw=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode();files['Proof.json']=raw;(out/'Proof.json').write_bytes(raw);blob=archive(files);need(blob==archive(files),'deterministic review archive');(out/'Paid-Pilot-Inventory-OFF.zip').write_bytes(blob);im.save(out/'Review.png');return summary
if __name__=='__main__':
 a=ArgumentParser();a.add_argument('choices',type=Path);a.add_argument('sources',type=Path);a.add_argument('out',type=Path);p=a.parse_args();print(json.dumps(build(p.choices,p.sources,p.out),sort_keys=True))
