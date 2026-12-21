"""Offline art only for six optional regional economy identities; do not assign CMD."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256,sha1
from pathlib import Path
from PIL import Image,ImageDraw
from zipfile import ZipFile
from io import BytesIO
import ast,json
HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[1]
ECON=WORLD/'economy'
STOCK='30c73b1c5da787909b2f73340419fdf13b9def88'
EXPECTED={
 'meltwater_lantern_salve':('Meltwater Lantern Salve','paper','Articuno','meltwater_lantern_salve.py','SALVE',(1,2),'origins_alchemy'),
 'blackglass_survey_chalk':('Blackglass Survey Chalk','paper','Moltres','blackglass_survey_chalk.py','CHALK',(2,),'origins_alchemy'),
 'rushwater_siltbud':('Rushwater Siltbud','fern','Zapdos','rushwater_siltbud_cook.py','plant',(1,2),'origins_rushwater'),
 'sootcap':('Sootcap','nether_sprouts','Moltres','ember_scrape_sootcap_cook.py','plant',(1,2,3),'origins_ember_scrape'),
 'rushwater_trail_ration':('Rushwater Trail Ration','bread','Zapdos','rushwater_siltbud_cook.py','food',(1,2),'origins_rushwater'),
 'cinder_cap_crumble':('Cinder Cap Crumble','cookie','Moltres','ember_scrape_sootcap_cook.py','food',(1,2,3),'origins_ember_scrape'),
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(im):return sha256(im.tobytes()).hexdigest()
def exact_canonical_source(key):
 name,carrier,realm,file,symbol,grades,marker=EXPECTED[key]
 path=ECON/file;text=path.read_text();tree=ast.parse(text)
 sections=[]
 for n in tree.body:
    if isinstance(n,ast.FunctionDef) and n.name==symbol:sections.append(ast.get_source_segment(text,n))
    if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in (symbol,'TRIM','ITEM') for x in n.targets):sections.append(ast.get_source_segment(text,n))
 section='\n'.join(sections)
 require(section and name+' Q' in section and 'minecraft:'+carrier+'[' in section and marker in section,'exact economy identity changed '+key)
 require('custom_model_data=' not in section,'existing carrier has a model assignment, refuse')
 if key=='meltwater_lantern_salve':
    q2=(ECON/'meltwater_lantern_salve_q2.py').read_text()
    require("m.SALVE.replace('quality:1','quality:2').replace(' Q1',' Q2')" in q2,'Q2 name/quality derivation changed')
 if symbol=='plant':
    require('!minecraft:custom_model_data' in ast.get_source_segment(text,next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='stock')),'raw stock model guard changed')
 if symbol in ('plant','food'):
    require('quality:{q}' in section,'graded identity missing')
    nutrition=next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='NUTRITION' for x in n.targets))
    require(tuple(sorted(ast.literal_eval(nutrition)))==grades,'quality roster changed')
 else:
    require('quality:'+str(grades[0]) in section,'fixed grade identity changed')
 return {'source':str(path.relative_to(WORLD)),'sourceSHA256':sha256(path.read_bytes()).hexdigest(),'symbol':symbol,
         'name':name,'carrier':carrier,'realm':realm,'qualityGrades':grades,'rawOrFoodIdentityOnly':True,'modelAssignmentAllowed':False}
def raster(r):
 n=r['size'];require(n==16 and len(r['rows'])==16 and all(len(s)==16 for s in r['rows']),'native16')
 im=Image.new('RGBA',(16,16));pts=set()
 for y,line in enumerate(r['rows']):
    for x,k in enumerate(line):
        if k!='.':im.putpixel((x,y),(*bytes.fromhex(r['palette'][k]),255));pts.add((x,y))
 remaining=set(pts);counts=[]
 while remaining:
    q=[remaining.pop()];c=set(q)
    while q:
        x,y=q.pop()
        for a,b in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if (a,b) in remaining:remaining.remove((a,b));q.append((a,b));c.add((a,b))
    counts.append(len(c))
 p=r['proof'];require(len(counts)==1 and sorted(counts)==p['components'] and len(pts)==p['opaque'] and list(im.getbbox())==p['bounds'] and digest(im)==p['rgbaSHA256'],'exact hand-grid source proof')
 require(min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'margin')
 return im
def export(source,out,stock=None):
 v=json.loads(source.read_text());require(v['schema']=='origins/regional-optional-profession-icons/1' and v['unbound'] is True,'unbound')
 data={};proof=[]
 for r in v['studies']:
    k=r['key'];require(k in EXPECTED and k not in data and r['name']==EXPECTED[k][0],'exact unique regional identity')
    p=exact_canonical_source(k);im=raster(r);data[k]=im
    proof.append({'key':k,**p,'native16RGBA':digest(im),'reason':r['reason'],'visualHold':True,'mountAuthorized':False})
 require(set(data)==set(EXPECTED),'six exact visual references')
 out.mkdir()
 for k,im in data.items():im.save(out/(k+'_16.png'))
 report={'reviewOnly':True,'runtimeChanged':False,'nativeClientObserved':False,'shaderOrModelDataAssigned':False,'items':proof}
 if stock:
    require(sha1(stock.read_bytes()).hexdigest()==STOCK,'exact stock client')
    sheet=Image.new('RGB',(840,420),'#29343c');d=ImageDraw.Draw(sheet)
    with ZipFile(stock) as z:
        for i,(key,im) in enumerate(data.items()):
            name,carrier,realm,*_=EXPECTED[key];x=i%3*280;y=i//3*210;d.text((x+5,y+4),realm+' · '+name,fill='white')
            try:reference=Image.open(BytesIO(z.read('assets/minecraft/textures/item/'+carrier+'.png'))).convert('RGBA')
            except KeyError:reference=Image.open(BytesIO(z.read('assets/minecraft/textures/block/'+carrier+'.png'))).convert('RGBA')
            for j,(bg,c) in enumerate((('#282828','white'),('#b9b2a8','black'))):
                yy=y+25+j*88;d.rectangle((x+3,yy,x+273,yy+84),fill=bg)
                for k,(pic,label) in enumerate(((im,'review icon'),(reference,'stock carrier'))):
                    px=x+8+k*134;d.text((px,yy+3),label,fill=c);n=pic.resize((16,16),Image.Resampling.NEAREST);sheet.paste(n,(px,yy+23),n);big=n.resize((64,64),Image.Resampling.NEAREST);sheet.paste(big,(px+22,yy+19),big)
    sheet.save(out/'Private-Comparison.png');report['privateStockComparisonSHA256']=sha256((out/'Private-Comparison.png').read_bytes()).hexdigest();report['stockJarSHA1']=STOCK
 (out/'Proof.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--stock',type=Path);a=p.parse_args();export(a.source,a.out,a.stock)
