"""Two original exact signature pilot outer-armour pixel masks; review only."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'regional-wearable-trim-review'))
import build_review as b
NS='origins_signature_wear';INDEX='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176';CHOICE='67173f6b916e718f167a89cae710507053d60e41124f5275122df3cfe62d1023'

def mask(piece,key,stock):
 im=Image.new('RGBA',(64,32));used=set()
 for x,y,rows in piece['regions']:
  for j,row in enumerate(rows):
   for i,c in enumerate(row):
    if c=='.':continue
    p=(x+i,y+j);b.need(c in '01234567' and p not in used and 0<=p[0]<64 and 0<=p[1]<32 and stock.getpixel(p)[3]>0,'outside native stock leather silhouette');used.add(p);im.putpixel(p,key[int(c)])
 b.need(len(used)>60,'meaningful original trim');return im

def panel(im,slot,back=False):
 out=Image.new('RGBA',(24,32))
 if slot=='feet':
  a=im.crop((12 if back else 4,26,16 if back else 8,32));out.paste(a,(8,22),a);a=a.transpose(Image.Transpose.FLIP_LEFT_RIGHT);out.paste(a,(12,22),a)
 else:
  a=im.crop((32 if back else 20,20,40 if back else 28,32));out.paste(a,(8,8),a)
  a=im.crop((52 if back else 44,20,56 if back else 48,32));out.paste(a,(4,8),a);a=a.transpose(Image.Transpose.FLIP_LEFT_RIGHT);out.paste(a,(16,8),a)
 return out

def board(rows,path):
 im=Image.new('RGB',(1020,560),'#28363e');d=ImageDraw.Draw(im);f=lambda n:ImageFont.truetype('DejaVuSans.ttf',n)
 d.text((15,12),'ORIGINS / native pilot signature wear studies',font=f(26),fill='#f4e9d7');d.text((15,48),'Original pixel masks over actual outer leather faces; flat UV diagnostics, not in-game or geometry replacements',font=f(13),fill='#d4deda')
 for i,(s,raw,composite) in enumerate(rows):
  x=20+i*500;d.text((x,90),s['label']+' / '+s['slot'].upper(),font=f(18),fill='#e4e9dc')
  for j,back in enumerate((False,True)):
   a=panel(composite,s['slot'],back).resize((192,256),Image.Resampling.NEAREST);xx=x+j*235;d.rectangle((xx,125,xx+214,390),fill='#465762');im.paste(a,(xx+11,130),a);d.text((xx+5,397),'back' if back else 'front',font=f(12),fill='#dbe3d8')
  a=raw.resize((256,128),Image.Resampling.NEAREST);d.rectangle((x+4,425,x+260,553),fill='#596971');im.paste(a,(x+4,425),a);d.text((x+275,445),'raw trim UV',font=f(12),fill='#d4e0d8')
 im.save(path)

def export(client,index,out,boardfile):
 raw=index.read_bytes();b.need(b.digest(raw)==INDEX,'exact signature carrier index');j=json.loads(raw);b.need(not j['nativeIssuance'],'inactive native index');rows={r['identity']:r for r in j['rows']}
 choices=(HERE.parent/'stage33_signature_pack_review/choices.json').read_bytes();b.need(b.digest(choices)==CHOICE,'exact original flat art choices');choices={r['identity']:r for r in json.loads(choices)['items']}
 z,key,base,overlay,source,hashes=b.stock(client);manual=(HERE/'manual.json').read_bytes();doc=json.loads(manual);b.need(doc['reviewOnly'] and len(doc['pieces'])==2,'review scope')
 files={};patterns={};components={};ref={};cards=[];materials=set()
 for s in doc['pieces']:
  id_=s['id'];r=rows[id_];choice=choices[id_];b.need(r['label']==s['label']==choice['label'] and choice['mode']=='flat' and r['slot']==s['slot'] and r['carrier']==s['carrier'],'exact pilot identity / slot / carrier');b.need(r['detachedEligible']==(s['slot']=='feet'),'reserved Guardian status unchanged')
  pat=NS+':'+s['pattern'];mat=s['material'];materials.add(mat);material=json.loads(z.read('data/minecraft/trim_material/'+mat+'.json'));b.need(material['asset_name']==mat and 'minecraft:leather' not in material.get('override_armor_materials',{}),'native material path')
  t=mask(s,key,Image.alpha_composite(base[1],overlay[1]));m=b.texture(z,'trims/color_palettes/'+mat);matcolors=[m.getpixel((i,0)) for i in range(8)]
  asset=NS+':trims/models/armor/'+s['pattern'];name='OPTIONAL_RESOURCE_REVIEW/assets/'+asset.replace(':','/textures/',1)+'.png';files[name]=b.png(t);ref[asset]={'sha256':b.digest(files[name]),'pixels':sum(t.getchannel('A').histogram()[1:]),'selectedAtlasSprite':asset+'_'+mat}
  files['OPTIONAL_DATA_REVIEW/data/'+NS+'/trim_pattern/'+s['pattern']+'.json']=b.pretty({'asset_id':pat,'decal':False,'description':{'translate':'trim_pattern.'+NS+'.'+s['pattern']},'template_item':b.PLACEHOLDER})
  patterns[pat]={'material':'minecraft:'+mat,'dyeHex':s['dye'],'description':s['label'],'outerSlotOnly':s['slot']}
  components[id_]={'nativeCarrierProposal':r['carrier'],'existingModel':r['model'],'sourceFlatRGBA':choice['inventoryRGBA'],'slot':r['slot'],'historicalDetachedEligible':r['detachedEligible'],'dyed_color':{'rgb':int(s['dye'],16),'show_in_tooltip':False},'trim':{'pattern':pat,'material':'minecraft:'+mat,'show_in_tooltip':False},'approvedForIssue':False}
  cards.append((s,t,b.compose(base[1],overlay[1],t,key,matcolors,s['dye'])))
 atlas={'sources':[{'type':'paletted_permutations','textures':sorted(ref),'palette_key':'minecraft:trims/color_palettes/trim_palette','permutations':{m:'minecraft:trims/color_palettes/'+m for m in sorted(materials)}}]}
 files['OPTIONAL_RESOURCE_REVIEW/assets/minecraft/atlases/armor_trims.json']=b.pretty(atlas)
 files['OPTIONAL_RESOURCE_REVIEW/assets/'+NS+'/lang/en_us.json']=b.pretty({'trim_pattern.'+NS+'.'+k.split(':')[1]:v['description'] for k,v in patterns.items()})
 for kind,version in [('RESOURCE',34),('DATA',48)]: files['OPTIONAL_'+kind+'_REVIEW/pack.mcmeta']=b.pretty({'pack':{'pack_format':version,'description':'OFF signature outer slot wear candidate; no mount'}})
 proof={'schema':'origins/native-signature-pilot-wear-review/1','nativeCarrierIndexSHA256':INDEX,'flatChoiceSHA256':CHOICE,'manualSHA256':b.digest(manual),'clientSHA1':b.CLIENT,'patterns':patterns,'armorComponentProposals':components,'trimSources':ref,'nativeClientObserved':False,'mounted':False,'nativeIssuance':False,'leggingsNotProvided':True,'stockReferenceSHA256':hashes,'files':{k:b.digest(v) for k,v in files.items()}}
 with ZipFile(out,'x') as zip:
  for n,v in sorted({**files,'Review-Only.json':b.pretty(proof)}.items()):
   zi=ZipInfo(n,date_time=(2020,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED;zip.writestr(zi,v)
 board(cards,boardfile);z.close();return proof
if __name__=='__main__':
 p=ArgumentParser();
 for k in ('client','index','zip','board'):p.add_argument(k,type=Path)
 a=p.parse_args();print(json.dumps(export(a.client,a.index,a.zip,a.board),indent=2))
