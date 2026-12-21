"""Choose existing coherent harvest studies without changing carriers or mounting art."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from pathlib import Path
import json,sys
from io import BytesIO
from zipfile import ZipFile
from PIL import Image,ImageDraw
HERE=Path(__file__).parent;ART=HERE.parent
sys.path.insert(0,str(ART/'canonical_inventory_alternatives'))
from export_review import render,require
sys.path.insert(0,str(ART))
from inventory_material_sprites import MATERIALS,sprite
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_seed import glyph,connected
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={'frostpine_timber':('Frostpine Timber','stick',423211,'prior16','Current original reads as bark log with visible end-grain and frost rim. The narrow redraw looks like feather; prefer original rather than regression.'),
          'stormfern_fiber':('Stormfern Fiber','string',423231,'pixel studio','The tied stalk bundle preserves gathering-fiber form more strongly than the old plant sprout or extremely thin diagonal alternative; exact leaf specificity still held.'),
          'blackglass_copper':('Blackglass Copper','raw_copper',423233,'pixel studio','The dark mineral host and diagonal copper vein are explicit; orange-green alternative resembles vanilla raw copper and loses basalt identity. Exact blackglass form still held.')}
def digest(i):return sha256(i.tobytes()).hexdigest()
def compare():
    manual=ART/'material_native_alternatives/manual.json'
    alt={r['study']:render(r) for r in json.loads(manual.read_text())['studies']}
    pix={k:glyph(rs,pal) for k,n,rs,pal,_ in MATERIAL_STUDIES}
    result=[];images={}
    for k,(name,carrier,cmd,winner,reason) in EXPECTED.items():
        spec=MATERIALS[k];require((spec.name,spec.carrier,spec.cmd)==(name,carrier,cmd),'exact harvest identity')
        candidates={'prior16':sprite(k,16),'prior32':sprite(k,32),'native16 review':alt[k]}
        if k in pix:candidates['pixel studio']=pix[k]
        require(winner in candidates,'missing chosen source')
        for i in candidates.values():require(i.mode=='RGBA' and i.size in ((16,16),(32,32)) and connected(i),'existing source raster integrity')
        result.append({'name':name,'key':k,'sourceChosen':winner,'reason':reason,
                       'candidateHashes':{key:digest(i) for key,i in candidates.items()},'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False})
        images[k]=candidates
    return images,{'schema':'origins/harvest-readable-existing-choice/1','reviewOnly':True,'priorPackReplaced':False,'newRasterCount':0,'items':result}
def export(out,stock=None):
    images,proof=compare();out.mkdir()
    for row in proof['items']:
        key=row['key'];images[key][row['sourceChosen']].save(out/(key+'_preferred_review.png'))
    if stock:
        require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact stock jar')
        sheet=Image.new('RGB',(900,500),'#29333a');d=ImageDraw.Draw(sheet)
        with ZipFile(stock) as z:
            for n,row in enumerate(proof['items']):
                key=row['key'];carrier=EXPECTED[key][1];y=n*160
                reference=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+carrier+'.png'))).convert('RGBA')
                choices={**images[key],'stock carrier':reference};d.text((6,y+5),row['name'],fill='white')
                for j,(label,im) in enumerate(choices.items()):
                    x=6+j*175
                    d.text((x,y+25),label+(' [prefer]' if label==row['sourceChosen'] else ''),fill='white')
                    for k,bg in enumerate(('#282828','#b9b2a8')):
                        yy=y+49+k*50;d.rectangle((x,yy,x+162,yy+46),fill=bg)
                        p=im.resize((16,16),Image.Resampling.NEAREST);sheet.paste(p,(x+4,yy+12),p);big=p.resize((32,32),Image.Resampling.NEAREST);sheet.paste(big,(x+29,yy+7),big)
        sheet.save(out/'Private-Comparison.png')
        proof['stockJarSHA1']=STOCK;proof['privateComparisonSHA256']=sha256((out/'Private-Comparison.png').read_bytes()).hexdigest()
    (out/'Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--stock',type=Path);a=p.parse_args();export(a.out,a.stock)
