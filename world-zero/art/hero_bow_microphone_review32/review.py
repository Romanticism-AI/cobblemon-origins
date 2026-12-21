"""Three focused hand32 forms, exact earlier icon sources, stock-free comparison only."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256,sha1
from io import BytesIO
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'iconic_inventory_readability'))
from review_icons import compare
from review_icons import require,digest,STOCK
spec=importlib.util.spec_from_file_location('zapdos_prior',ART/'zapdos_signature_icon_review/compare.py');z=importlib.util.module_from_spec(spec);spec.loader.exec_module(z)
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
EXPECTED={'F004':'Windfeather Bow','F040':'Drift Reed Bow','F002':'Lullaby Microphone'}
SMALL_PINS={'F004':'48463953e4fb19d79632e1f89a9f804ff25021a52af81cb84a48db7dda34bc28', 'F040':'39960a50ed011874d0c248070cb891c9d7db3875272925673f775a1030e43814', 'F002':'af3f6adc441f22b0bb4a171fc38f2c87661e96f079fc372bcfc7d2e730d2e271'}
def raster(r):
 n=r['size'];require(n==32 and len(r['rows'])==n and all(len(s)==n for s in r['rows']),'native hand32')
 im=Image.new('RGBA',(n,n));pts=set()
 for y,row in enumerate(r['rows']):
    for x,k in enumerate(row):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 remain=set(pts);components=[]
 while remain:
    q=[remain.pop()];part=set(q)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remain:remain.remove((a,b));q.append((a,b));part.add((a,b))
    components.append(len(part))
 p=r['proof'];require(components==p['components']==[len(pts)] and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and digest(im)==p['rgbaSHA256'],'raw RGBA or connected exact shape mismatch')
 require(min(im.getbbox()[:2])>=2 and max(im.getbbox()[2:])<=30,'native margin')
 return im
def review(source,catalog):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact StageII')
 old,new,_=compare(ART/'iconic_inventory_readability/manual.json',catalog)
 zd,znew,_=z.review(ART/'zapdos_signature_icon_review/manual.json',catalog)
 prior16={f:new[f] for f in ('F004','F002')};prior16['F040']=znew['F040',16]
 require({f:digest(im) for f,im in prior16.items()}==SMALL_PINS,'prior native16 comparison changed')
 original={f:old[f] for f in ('F004','F002')};original['F040']=zd['F040'][16]
 v=json.loads(source.read_text());require(v['schema']=='origins/hero-bow-microphone-review32/1' and v['unbound'] is True,'exact unbound review')
 ideas={};records=[]
 for r in v['studies']:
    f=r['family'];require(f in EXPECTED and f not in ideas and EXPECTED[f]==r['name'],'exact labels')
    im=raster(r);ideas[f]=im;projection=im.resize((16,16),Image.Resampling.NEAREST)
    records.append({'family':f,'name':EXPECTED[f],'priorNativeSize':list(original[f].size),'priorOriginalRGBA':digest(original[f]),'previousNative16RGBA':digest(prior16[f]),
                    'newHand32RGBA':digest(im),'newNearest16RGBA':digest(projection),'old16Bounds':list(prior16[f].getbbox()),'newNearest16Bounds':list(projection.getbbox()),'native32Opaque':r['proof']['opaque'],
                    'reason':r['reason'],'visualHold':True})
 require(set(ideas)==set(EXPECTED),'all three exact reviewed items')
 from inspect_inventory_silhouette_overlap import near_overlap
 def alpha16(im):
    im=im.resize((16,16),Image.Resampling.NEAREST);return {(x,y) for y in range(16) for x in range(16) if im.getpixel((x,y))[3]>0}
 before,_=near_overlap(alpha16(prior16['F004']),alpha16(prior16['F040']))
 after,_=near_overlap(alpha16(ideas['F004']),alpha16(ideas['F040']))
 require(before>.95 and after<.5,'meaningful two-bow silhouette distinction at common 16px')
 return original,prior16,ideas,{'bowSilhouetteAlphaJaccard':{'prior16':round(before,4),'newNearest16':round(after,4),'metricNotApproval':True},'reviewOnly':True,'runtimeChanged':False,'nativeClientObserved':False,'mountAuthorized':False,'priorPreviewReplaced':False,'items':records}
def export(source,catalog,out,stock=None):
 original,previous,ideas,p=review(source,catalog);out.mkdir()
 for f,im in ideas.items():im.save(out/(f+'_hand32.png'))
 def plate(stock_images=None):
    cols=5 if stock_images else 4;w=cols*194;s=Image.new('RGB',(w,785),'#28343d');d=ImageDraw.Draw(s);font=ImageFont.load_default(size=13)
    d.text((8,8),'ORIGINS | Three focused inventory form alternatives | actual 1x and nearest-neighbour zoom',font=font,fill='#e6d6b0')
    for i,(f,name) in enumerate(EXPECTED.items()):
        y=35+i*246;d.text((8,y),f+'  '+name,font=font,fill='#e6d6b0')
        choices=[('Original native',original[f]),('Previous hand16',previous[f]),('New hand32',ideas[f]),('New 32 to 16',ideas[f].resize((16,16),Image.Resampling.NEAREST))]
        if stock_images:choices.append(('Stock form',stock_images[f]))
        for j,(label,im) in enumerate(choices):
            x=5+j*194;d.text((x+6,y+23),label,font=font,fill='white')
            for k,bg in enumerate(('#b8bcb4','#282e31')):
                yy=y+44+k*95;d.rectangle((x+2,yy,x+188,yy+90),fill=bg)
                big=im.resize((im.width*3,im.height*3),Image.Resampling.NEAREST)
                # 32 native 3× requires 96 high, use 2× in dark/light short rows; keep separate new actual 16 projection.
                if big.width==96:big=im.resize((64,64),Image.Resampling.NEAREST)
                s.paste(im,(x+12+(42-im.width)//2,yy+13),im);s.paste(big,(x+62+(100-big.width)//2,yy+(90-big.height)//2),big)
                d.text((x+9,yy+57),'1x / '+('2x' if im.width==32 else '3x'),font=font,fill='#272b2c' if k==0 else '#e8e8e8')
    return s
 plate().save(out/'Review.png');p['stockFreeReviewSHA256']=sha256((out/'Review.png').read_bytes()).hexdigest()
 if stock:
    require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact signed stock client')
    with ZipFile(stock) as j:
        refs={f:Image.open(BytesIO(j.read('assets/minecraft/textures/item/'+('bow' if f!='F002' else 'stick')+'.png'))).convert('RGBA') for f in EXPECTED}
    plate(refs).save(out/'Private-Stock-Comparison.png');p['privateStockComparisonSHA256']=sha256((out/'Private-Stock-Comparison.png').read_bytes()).hexdigest()
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n')
 return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.catalog,a.out,a.stock)
