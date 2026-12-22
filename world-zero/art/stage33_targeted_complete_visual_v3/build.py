"""Ten candidate sprite replacements on exact combined resource pack.
No selector, UV, existing title/fingerprint or visual authority migration.
"""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
from PIL import Image
from hashlib import sha256
import json
BASE='6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30'
A='dde8f873cdbf175ba7feabd3a3bf966d039058ffad7b7f7f0cf8ab638d2b1a0f'
B='2e30523f465a14ec4b261b9819040ed7c465d6d7feeef2cc18ccc353529a23d4'
# 3D Smokeglass Globe/Lode Slider concepts cannot be applied as flat texture
# replacements; keep original 3D atlas/model. False native preview is refused.
SELECT_A={'origins_signature:f041/sentry_eye_torque','origins_signature:f042/crosswind_anklets','origins_signature:f058/mitosis_lens','origins:drop_f008_permafrost_core','origins:drop_f010_resonant_orb','origins:drop_f033_magnetite_scale'}
SELECT_B={'origins_signature:f046/quarry_knuckles','origins:drop_f013_nocturne_lens','origins:drop_f023_frost_silk','origins:drop_f028_scentstone_nodule'}
SIGN='origins-stage33-signature-native-review.json';DROP='origins-stage33-drop-review.json';FULL='origins-complete-visual-review.json'
def h(b):return sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def js(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()+b'\n'
def rgba(b):
    im=Image.open(BytesIO(b)).convert('RGBA');w,h0=im.size;need(w==h0 and w in (16,32),'native square icon required')
    need(all(a in (0,255) for _,_,_,a in im.getdata()),'alpha must be binary')
    need(all(im.getpixel((x,y))[3]==0 for x in range(w) for y in range(h0) if x in (0,w-1) or y in (0,h0-1)),'native transparent border')
    return h(im.tobytes()),w
def read(p,pin):
    raw=p.read_bytes();need(h(raw)==pin,'wrong exact source '+p.name)
    with ZipFile(p) as z:
        need(len(z.namelist())==len(set(z.namelist())),'duplicate archive names')
        return {n:z.read(n) for n in z.namelist()}
def key(i):
    return i.split(':',1)[1].replace('/','_')
def build(base,review_a,review_b,out):
    original=read(base,BASE);f=dict(original);a=read(review_a,A);b=read(review_b,B)
    sig=json.loads(f[SIGN]);drop=json.loads(f[DROP]);full=json.loads(f[FULL]);sm={r['identity']:r for r in sig['items']};dm={r['identity']:r for r in drop['items']};fm={r['identity']:r for r in full['items']}
    changes=[]
    for source,ids,suffix,decision,oldhash,newhash in ((a,SELECT_A,'alternative.png','heldDecision','historicalRGBA','candidateRGBA'),(b,SELECT_B,'new32.png','judgment','oldRGBA','new32RGBA')):
        for r in json.loads(source['Review-Only.json'])['items']:
            i=r['identity']
            if i not in ids:continue
            need(r[decision] in {'PREFER ALT / REVIEW','PREFER NEW / REVIEW'},'unpreferred alternative')
            png=source[key(i)+'/'+suffix];new,size=rgba(png);need(new==r[newhash],'new icon changed')
            if i in sm:
                m=sm[i];need(m['selected'] and m['mode']=='flat' and m['textureFile']==m['iconFile'],'cannot substitute 3D atlas')
                path=m['iconFile'];need(rgba(f[path])[0]==r[oldhash]==m['iconRGBA'],'old signature icon not exact')
                need(not m['untintedLeatherIcon'] or m['iconSize']==size,'tint-safe blank layer dimensions changed')
                m.update(iconSHA256=h(png),textureSHA256=h(png),iconRGBA=new,iconSize=size,approvedForIssue=False)
                fm[i].update(iconSHA256=h(png),iconRGBA=new,sourceArtReview=True)
            else:
                m=dm[i];path='assets/'+m['modelPath'].replace(':','/textures/')+'.png'
                need(rgba(f[path])[0]==r[oldhash]==m['rgbaSha256'],'old drop icon not exact')
                m.update(pngSha256=h(png),rgbaSha256=new,size=size,visualApproval=False,sourceStatus='new targeted candidate; not promoted')
                fm[i].update(iconSHA256=h(png),iconRGBA=new,sourceArtReview=True)
            old=h(f[path]);f[path]=png;changes.append({'identity':i,'texture':path,'oldSHA256':old,'newSHA256':h(png),'newRGBA':new,'size':size,'judgment':r[decision],'visualApproval':False})
    need({r['identity'] for r in changes}==SELECT_A|SELECT_B and len(changes)==10,'exact ten targeted visual replacements')
    sig['artApproved']=False;sig['targetedAlternativeSource']=BASE
    drop['all136SignedTextureAndModelBytesPreserved']=False;drop['targetedAlternativeSource']=BASE
    drop['native16Count']=sum(r['size']==16 for r in drop['items']);drop['native32Count']=sum(r['size']==32 for r in drop['items'])
    full['sourceIconBytesPreserved']=False;full['targetedAlternativeSource']=BASE;full['targetedAlternatives']=changes;full['visualApproval']=False;full['nativeIssuance']=False
    f.update({SIGN:js(sig),DROP:js(drop),FULL:js(full)})
    exact={r['texture'] for r in changes}|{SIGN,DROP,FULL}
    need(set(f)==set(original) and {k for k in original if original[k]!=f[k]}==exact,'unexpected model/UV/registry or fallback changes')
    with ZipFile(out,'x') as z:
        for name,data in sorted(f.items()):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
    return {'schema':'origins/complete-targeted-art-v3-off/1','archive':h(out.read_bytes()),'base':BASE,'targetedReviewA':A,'targetedReviewB':B,'exactTextureChanges':changes,'native16Drops':drop['native16Count'],'native32Drops':drop['native32Count'],'unchangedAllModelsAndSelectors':True,'visualApproval':False,'nativeIssuance':False,'nativeHostMounted':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','review_a','review_b','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
