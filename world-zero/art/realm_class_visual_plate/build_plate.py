"""Stock-free visual plate of a six-role signature item cohort for each realm."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,importlib.util
ART=Path(__file__).resolve().parent.parent
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
GROUPS={
 'Articuno':('signed_early_realm_icon_review',{'F014':32,'F015':16,'F016':16,'F017':16,'F018':16,'F026':32}),
 'Zapdos':('zapdos_signature_icon_review',{'F033':16,'F038':16,'F039':16,'F040':16,'F043':16,'F044':16}),
 'Moltres':('moltres_signature_icon_review',{'F063':16,'F065':16,'F066':16,'F067':16,'F069':16,'F073':16}),
}
ROLES=('Guardian','Warrior','Rogue','Hunter','Mage','Priest')
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read_group(folder,selected,catalog):
    source=ART/folder
    spec=importlib.util.spec_from_file_location(folder,source/'compare.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    old,new,_=m.review(source/'manual.json',catalog)
    result={}
    for f,size in selected.items():
        if (f,size) in new:im=new[f,size];label='hand candidate'
        else:
            # Use exact native older raster, even if its declared hand grid is
            # larger than the selection's projected 16px sample.
            im=old[f].get(size,next(iter(old[f].values())));label='retained source'
        result[f]=(im,label)
    return result
def export(catalog,out):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II')
    doc=json.loads(raw);reg={r['id']:r for r in doc['registry']};gear={r['id']:r['equipment'][0] for r in doc['batch']}
    sheet=Image.new('RGB',(1290,600),'#202d35');d=ImageDraw.Draw(sheet)
    header=ImageFont.load_default(size=20);font=ImageFont.load_default(size=13);small=ImageFont.load_default(size=11)
    d.text((14,7),'ORIGINS · Realm signature inventory form review',font=header,fill='#f2debb')
    d.text((14,34),'18 candidates / six class roles per realm · native-size 16 projection and enlarged exact source · OFFLINE HOLD, no runtime changes',font=font,fill='#bfd0d0')
    records=[]
    accent={'Articuno':'#accad9','Zapdos':'#c9d39e','Moltres':'#e0af85'}
    for j,(realm,(folder,selected)) in enumerate(GROUPS.items()):
        art=read_group(folder,selected,catalog)
        by_role={reg[f]['class']:f for f in selected}
        require(set(by_role)==set(ROLES),'realm role imbalance')
        require(all(reg[f]['realms']==[realm] for f in selected),'realm association changed')
        yy=64+j*174
        d.text((16,yy+2),realm,font=header,fill=accent[realm])
        for i,role in enumerate(ROLES):
            f=by_role[role];r=reg[f];name=gear[f]['item'];im,label=art[f];x=16+i*210
            d.rounded_rectangle((x,yy+26,x+203,yy+168),radius=7,fill='#2c3d46',outline='#526871')
            d.text((x+7,yy+31),role+' · '+r['species'],font=small,fill=accent[realm])
            d.text((x+7,yy+47),name,font=font,fill='#efefeb')
            for k,(bg,c) in enumerate((('#303238','#eee'),('#b7b8ad','#252a2d'))):
                px=x+7+k*95;py=yy+67;d.rectangle((px,py,px+91,py+62),fill=bg)
                native=im.resize((16,16),Image.Resampling.NEAREST);sheet.paste(native,(px+3,py+5),native)
                zoom=im.resize((48,48),Image.Resampling.NEAREST);sheet.paste(zoom,(px+40,py+1),zoom)
                d.text((px+3,py+46),'1x',font=small,fill=c)
            d.text((x+7,yy+139),label+' · '+str(im.width)+'px',font=small,fill='#bed0cb')
            records.append({'family':f,'realm':realm,'role':role,'species':r['species'],'name':name,'source':label,'grid':list(im.size),'rgbaSHA256':sha256(im.tobytes()).hexdigest()})
    sheet.save(out)
    return {'scope':'Offline candidate-only stock-free 18-entry visual plate', 'artApproval':False,'runtimeChanged':False,
            'nativeClientObserved':False,'rows':records,'boardSHA256':sha256(out.read_bytes()).hexdigest()}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('png',type=Path);a=p.parse_args();print(json.dumps(export(a.catalog,a.png),indent=2))
