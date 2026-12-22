"""Native 1.21.1 wearable trim review: original 64x32 overlays, data-driven pattern paths, no mount."""
from argparse import ArgumentParser
from hashlib import sha1,sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from collections import Counter
import json
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
INDEX='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
NS='origins_wear'
PLACEHOLDER='minecraft:structure_void'
REGIONS={1:[(8,8,'head'),(8,0,'top'),(0,8,'headSide'),(16,8,'headSide'),(24,8,'headBack'),(20,22,'chest'),(32,22,'chestBack'),(40,20,'arm'),(44,20,'arm'),(48,20,'arm'),(52,20,'arm'),(0,27,'boot'),(4,27,'boot'),(8,27,'boot'),(12,27,'boot')],2:[(0,21,'leg'),(4,21,'leg'),(8,21,'leg'),(12,21,'leg'),(20,29,'waist'),(32,29,'waist')]}
MOTIFS=['head','top','headSide','headBack','chest','chestBack','arm','boot','leg','waist']
def need(x,m):
 if not x:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def pretty(d):return (json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
def png(im):
 b=BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def texture(z,name):return Image.open(BytesIO(z.read('assets/minecraft/textures/'+name+'.png'))).convert('RGBA')
def stock(client):
 need(sha1(client.read_bytes()).hexdigest()==CLIENT,'exact client 1.21.1')
 z=ZipFile(client);ver=json.loads(z.read('version.json'));need(ver['id']=='1.21.1' and ver['pack_version']=={'resource':34,'data':48},'exact formats')
 palette=texture(z,'trims/color_palettes/trim_palette')
 need(palette.size==(8,1),'native trim palette')
 key=[palette.getpixel((i,0)) for i in range(8)];need(key==[(i,i,i,255) for i in (224,192,160,128,96,64,32,0)],'exact gray palette')
 base={};overlay={};hashes={}
 for k in (1,2):
  for suffix in ('','_overlay'):
   name='models/armor/leather_layer_'+str(k)+suffix;im=texture(z,name);need(im.size==(64,32),'stock armor size')
   (overlay if suffix else base)[k]=im;hashes[name]=digest(z.read('assets/minecraft/textures/'+name+'.png'))
 source=json.loads(z.read('assets/minecraft/atlases/armor_trims.json'))
 need(len(source['sources'])==1 and source['sources'][0]['type']=='paletted_permutations','native trim atlas schema')
 template=json.loads(z.read('data/minecraft/tags/item/trim_templates.json'));need(PLACEHOLDER not in template['values'],'non-smithing template placeholder')
 hashes['atlas']=digest(z.read('assets/minecraft/atlases/armor_trims.json'));hashes['trim_templates']=digest(z.read('data/minecraft/tags/item/trim_templates.json'))
 for name in ('gol.class','cwx.class','cxa.class','cwy.class','cxk.class','gqq.class','gqs.class'):
  hashes[name]=digest(z.read(name))
 return z,key,base,overlay,source,hashes
def layer(s,k,mask,key):
 m=s['motifs'];need(set(m)==set(MOTIFS),'complete face motifs')
 im=Image.new('RGBA',(64,32));seen=set()
 for x,y,name in REGIONS[k]:
  w=8 if name in ('head','top','headSide','headBack','chest','chestBack','waist') else 4
  for j,row in enumerate(m[name]):
   need(len(row)==w and set(row)<=set('.01234567'),'literal face motif width/palette')
   for i,c in enumerate(row):
    if c=='.':continue
    p=(x+i,y+j);need(p not in seen and 0<=p[0]<64 and 0<=p[1]<32 and mask.getpixel(p)[3]>0,'trim outside existing leather silhouette '+s['label']+' '+str(p))
    seen.add(p);im.putpixel(p,key[int(c)])
 need(len(seen)>=24,'empty trim')
 return im
def compose(base,overlay,trim,key,mat,dye):
 # Stock leather color multiplication and exact palette replacement. This is an unlit diagnostic, not a client screenshot.
 rgb=tuple(bytes.fromhex(dye));im=Image.new('RGBA',base.size)
 for y in range(base.height):
  for x in range(base.width):
   r,g,b,a=base.getpixel((x,y));im.putpixel((x,y),tuple(int(v*c/255) for v,c in zip((r,g,b),rgb))+(a,))
 im=Image.alpha_composite(im,overlay);t=Image.new('RGBA',trim.size);mapping=dict(zip(key,mat,strict=True))
 for y in range(trim.height):
  for x in range(trim.width):
   c=trim.getpixel((x,y))
   if c[3]:t.putpixel((x,y),mapping[c])
 return Image.alpha_composite(im,t)
def body_panel(layer1,layer2,back=False):
 # Native-facing front/back UV panels arranged as a flat wardrobe mockup; mirrored arm/leg texture by stock biped geometry.
 out=Image.new('RGBA',(24,32))
 h=layer1.crop((24 if back else 8,8,32 if back else 16,16));out.paste(h,(8,0),h)
 chest=layer1.crop((32 if back else 20,20,40 if back else 28,32));out.paste(chest,(8,8),chest)
 arm=layer1.crop((52 if back else 44,20,56 if back else 48,32))
 out.paste(arm,(4,8),arm);out.paste(arm.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(16,8),arm.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
 leg=layer2.crop((12 if back else 4,20,16 if back else 8,32));boot=layer1.crop((12 if back else 4,20,16 if back else 8,32))
 leg=Image.alpha_composite(leg,boot);out.paste(leg,(8,20),leg);mir=leg.transpose(Image.Transpose.FLIP_LEFT_RIGHT);out.paste(mir,(12,20),mir)
 # Native inner body waist is rendered under outer chest; show it only where outer chest is transparent.
 waist=layer2.crop((32 if back else 20,20,40 if back else 28,32));body=Image.alpha_composite(waist,chest);out.paste(body,(8,8))
 return out
def board(rows,path):
 b=Image.new('RGB',(1170,950),'#28363e');d=ImageDraw.Draw(b)
 font=lambda n,bd=False:ImageFont.truetype('DejaVuSans-Bold.ttf' if bd else 'DejaVuSans.ttf',n)
 d.text((20,12),'ORIGINS / wearable armor trim concepts',font=font(24,True),fill='#f8efd9')
 d.text((20,49),'Original native 64×32 outer/leggings trims over exact tinted vanilla leather | flat UV assembly, NOT client render',font=font(13),fill='#c9d9d5')
 for i,(s,a,b_) in enumerate(rows):
  x=20+i%3*385;y=88+i//3*280
  d.rectangle((x,y,x+365,y+258),fill='#3b4c53',outline='#687a80')
  d.text((x+8,y+6),s['label'],font=font(15,True),fill='#f6ecd7')
  d.text((x+8,y+27),s['realm'].upper()+' · TIER '+str(s['tier'])+' · '+s['material'].upper(),font=font(10),fill='#d4dedc')
  for j,back in enumerate((False,True)):
   im=body_panel(a,b_,back);im=im.resize((144,192),Image.Resampling.NEAREST)
   xx=x+30+j*166;slot=Image.new('RGB',(144,192),'#53616a');slot.paste(im,(0,0),im);b.paste(slot,(xx,y+45));d.text((xx,y+239),'back' if back else 'front',font=font(11),fill='#e6e7d8')
 b.save(path)
def export(client,index,out,boardpath):
 need(not out.exists() and not boardpath.exists(),'refuse overwrite')
 raw=index.read_bytes();need(digest(raw)==INDEX,'exact basic index');j=json.loads(raw);need(not j['nativeIssuance'] and len(j['rows'])==126,'inactive index')
 armor=[r for r in j['rows'] if r['slot'] in ('head','chest','legs','feet')];need(len(armor)==36,'exact armor scope')
 z,key,base,overlay,source,hashes=stock(client)
 d=json.loads((HERE/'manual.json').read_text());need(d['reviewOnly'] and len(d['patterns'])==9,'exact trim scope')
 patterns={};components={};refs={};rows=[];pngfiles={};datafiles={};matrefs={}
 for s in d['patterns']:
  realm,tier=s['realm'],s['tier'];slug=s['patternId'].split(':')[1];id_=NS+':'+slug
  need(s['patternId']==id_ and id_ not in patterns,'unique pattern ID')
  mat=s['material'];material=json.loads(z.read('data/minecraft/trim_material/'+mat+'.json'))
  need(material['asset_name']==mat and 'minecraft:leather' not in material.get('override_armor_materials',{}),'actual selected material name')
  matim=texture(z,'trims/color_palettes/'+mat);need(matim.size==(8,1),'material palette')
  matcolors=[matim.getpixel((i,0)) for i in range(8)]
  matrefs[mat]={'jsonSHA256':digest(z.read('data/minecraft/trim_material/'+mat+'.json')),'paletteSHA256':digest(z.read('assets/minecraft/textures/trims/color_palettes/'+mat+'.png')),'assetName':mat}
  pattern={'asset_id':id_,'decal':False,'description':{'translate':'trim_pattern.'+NS+'.'+slug},'template_item':PLACEHOLDER}
  datafiles['data/'+NS+'/trim_pattern/'+slug+'.json']=pretty(pattern)
  a=layer(s,1,Image.alpha_composite(base[1],overlay[1]),key);b=layer(s,2,Image.alpha_composite(base[2],overlay[2]),key)
  for k,im in ((1,a),(2,b)):
   name=NS+':trims/models/armor/'+slug+('_leggings' if k==2 else '')
   pngfiles['assets/'+name.replace(':','/textures/',1)+'.png']=png(im)
   refs[name]={'sha256':digest(png(im)),'opaquePixels':sum(im.getchannel('A').histogram()[1:]),'selectedAtlasSprite':name+'_'+mat}
  rows.append((s,compose(base[1],overlay[1],a,key,matcolors,s['dye']),compose(base[2],overlay[2],b,key,matcolors,s['dye'])))
  patterns[id_]={'material':'minecraft:'+mat,'dyeHex':s['dye'],'templatePlaceholder':PLACEHOLDER,'tier':tier,'realm':realm,'description':s['label']}
  for r in armor:
   if r['identity'].split(':')[1].split('/')[0]==realm and r['tier']==tier:
    need(r['slot'] in ('head','chest','legs','feet') and r['nativeCarrierProposal'].startswith('minecraft:leather_') and r['roleMask']==31,'exact leather carrier')
    components[r['identity']]={'nativeCarrierProposal':r['nativeCarrierProposal'],'dyed_color':{'rgb':int(s['dye'],16),'show_in_tooltip':False},'trim':{'material':'minecraft:'+mat,'pattern':id_,'show_in_tooltip':False},'approvedForIssue':False}
 need(len(components)==36 and len(patterns)==9 and len(refs)==18 and len({r['sha256'] for r in refs.values()})==18,'complete unique trim coverage')
 atlas={'sources':[{'type':'paletted_permutations','textures':sorted(refs),'palette_key':'minecraft:trims/color_palettes/trim_palette','permutations':{m:'minecraft:trims/color_palettes/'+m for m in sorted(matrefs)}}]}
 lang={'trim_pattern.'+NS+'.'+s['patternId'].split(':')[1]:s['label'] for s in d['patterns']}
 files={}
 files.update({'OPTIONAL_RESOURCE_REVIEW/'+k:v for k,v in pngfiles.items()});files.update({'OPTIONAL_DATA_REVIEW/'+k:v for k,v in datafiles.items()})
 files['OPTIONAL_RESOURCE_REVIEW/assets/minecraft/atlases/armor_trims.json']=pretty(atlas)
 files['OPTIONAL_RESOURCE_REVIEW/assets/'+NS+'/lang/en_us.json']=pretty(lang)
 files['OPTIONAL_RESOURCE_REVIEW/pack.mcmeta']=pretty({'pack':{'pack_format':34,'description':'OFF review wearable trims; not automatically installed'}})
 files['OPTIONAL_DATA_REVIEW/pack.mcmeta']=pretty({'pack':{'pack_format':48,'description':'OFF review wearable trim registry candidates'}})
 proof={'schema':'origins/regional-native-wearable-trim-review/1','basicNativeIndexSHA256':INDEX,'clientSHA1':CLIENT,'manualSHA256':digest((HERE/'manual.json').read_bytes()),'stockReferenceSHA256':hashes,'materialReferences':matrefs,'patterns':patterns,'trimSources':refs,'armorComponentProposals':components,'originalPNGCount':18,'registryPatternCount':9,'proposedArmorCount':36,'stockMaterialPermutations':len(matrefs),'nativeSpriteCandidates':len(refs)*len(matrefs),'packFormatResource':34,'packFormatData':48,'customModelDataAssigned':False,'registeredOrMounted':False,'nativeClientObserved':False,'wornClientAcceptance':False,'templateAcquisitionImplemented':False,'files':{k:digest(v) for k,v in files.items()}}
 with ZipFile(out,'x') as zp:
  for name,raw in sorted(files.items()):
   zi=ZipInfo(name,date_time=(2020,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED;zp.writestr(zi,raw)
  zi=ZipInfo('Review-Only.json',date_time=(2020,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED;zp.writestr(zi,pretty(proof))
 board(rows,boardpath);z.close();return proof
if __name__=='__main__':
 p=ArgumentParser()
 for k in ('client','index','zip','board'):p.add_argument(k,type=Path)
 a=p.parse_args();export(a.client,a.index,a.zip,a.board)
