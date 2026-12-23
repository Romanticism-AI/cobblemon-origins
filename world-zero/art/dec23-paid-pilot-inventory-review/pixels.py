"""Independent hand-keyed native32 pilot gear alternatives, never issued."""
from PIL import Image
PAL={'d':'29313c','e':'414957','s':'637384','m':'809aab','h':'a3c2cd','w':'d4e1dd','v':'4c5d74','n':'495b6c','t':'665c5a','l':'92816b','g':'bc9565','a':'ecd5a0','o':'493333','r':'70453c','p':'9f5e48','q':'bf7858','T':'e09b70','x':'51484e','y':'75636b','z':'a38d88'}
# Two steel-blue segmented greaves from distinct angled views, with open boot
# mouth, dark felt lining, layered shin/toe plates and restrained metal edge.
TRACK_BACK=[
 (3,17,'ddddddd'),(4,15,'ddhhhhdd'),(5,14,'dhmssmmhd'),(6,14,'dhmesemhd'),(7,14,'dhesemmsd'),(8,14,'dhhmmmmmd'),(9,14,'dhwmmmmsd'),(10,14,'dhmmmssed'),(11,14,'dhhmmmmmd'),(12,14,'dhmmmssed'),(13,14,'dwhmmmmsd'),(14,14,'dhmmmssed'),(15,14,'dhhmmmmsd'),(16,14,'dmmmsssed'),(17,14,'dwhmmmmsd'),(18,14,'dhmmsmsdd'),(19,14,'dhmmsmdd'),(20,14,'dhmmmsdd'),(21,14,'dhmmmmssdd'),(22,14,'dhwwhhmmmmdd'),(23,14,'dmmmmmmssmmd'),(24,15,'ddddddddddd')]
TRACK_FRONT=[
 (5,8,'ddddddddd'),(6,6,'ddhhwwhhdd'),(7,5,'dhmsssemmhd'),(8,5,'dhmeseemmhd'),(9,5,'dheseseemhd'),(10,5,'dhwwhhhmmmd'),(11,5,'dhhmmmmmssed'),(12,5,'dhhmmmmmssed'),(13,5,'dmmmsssseedd'),(14,5,'dhwwhhhmmmd'),(15,5,'dhhmmmmmssed'),(16,5,'dmmmsssseedd'),(17,5,'dhwwhhhmmmd'),(18,5,'dhhmmmmmssed'),(19,5,'dmmmsssseedd'),(20,5,'dhwhhmmmmmd'),(21,5,'dhmmmssmsed'),(22,5,'dhmmmssmsddd'),(23,5,'dhhmmmmmmssdd'),(24,5,'dhwwwhhhhhmmdd'),(25,5,'dhhhmmmmmmmmssd'),(26,5,'dmmmmmmmmssseed'),(27,6,'dddddddddddddd')]
# Fired ceramic call horn: large recessed elliptical bell, physical broad red
# curved body and tapered brass mouth, short tied cord attached at bell base.
HORN=[
 (4,6,'dddddddd'),(5,5,'ddhhhmmdd'),(6,4,'dhhmssmmmd'),(7,4,'dhmddddmmmd'),(8,4,'dhmdeeedmmmd'),(9,4,'dhmdeeedmmmd'),(10,5,'dhmdeeedmmd'),(11,5,'dhmmmmmmd'),(12,6,'ddhmmssdd'),(13,6,'dTqqppprrd'),(14,7,'dTqqppprrd'),(15,7,'dTqqppprrd'),(16,8,'dTqqppprrd'),(17,8,'dTqqppprrd'),(18,9,'dTqqppprrd'),(19,10,'dTqqppprrd'),(20,11,'dTqqppprrd...ddd'),(21,12,'dTqqppprrd..dagd'),(22,13,'dTqqqppprrddagtd'),(23,14,'dTqqqppprrragtd'),(24,15,'dTqqqppprraagd'),(25,16,'dqqqqppprrrdd'),(26,17,'dppppprrrdd'),(27,19,'ddddddddd')]
# Attached dark red tied cord, with a tiny loose woven end and knot.
CORD=[(12,14,'dd'),(13,14,'drd'),(14,14,'drpd'),(15,15,'drpd'),(16,15,'drd'),(17,16,'drd'),(18,16,'drd'),(19,17,'drd'),(20,17,'dd')]
ART={'trackplate_greaves':TRACK_BACK+TRACK_FRONT,'pursuit_horn':HORN+CORD}
def make(name):
 im=Image.new('RGBA',(32,32))
 for y,x,row in ART[name]:
  for i,k in enumerate(row):
   if k=='.':continue
   assert 0<=x+i<32
   im.putpixel((x+i,y),(*bytes.fromhex(PAL[k]),255))
 return im
# Actual selected comparison revealed prior material richness. Alternate v2
# adds distinct layered dark felt sides, steel face clusters and restrained
# copper strap/catch points rather than endless repeated horizontal banding.
TRACK_BACK_2=[
 (3,17,'ddddddd'),(4,15,'ddhhhhdd'),(5,14,'dhmssmmhd'),(6,14,'dhmesemhd'),(7,14,'dhesemmsd'),(8,14,'dhyymmmmd'),(9,14,'dhwmmmmsd'),(10,14,'dmmmsmmsd'),(11,14,'dhmmmmmsd'),(12,14,'deeeesmsd'),(13,14,'dglggsmd'),(14,14,'dhwmmmmsd'),(15,14,'dhmmmssed'),(16,14,'demmsssed'),(17,14,'dhwmmmmsd'),(18,14,'dhmmsmsdd'),(19,14,'dyvmsmdd'),(20,14,'dyvmmmsdd'),(21,14,'dhmmmmssdd'),(22,14,'dhwwhhmmmmdd'),(23,14,'dmmmmmmssmmd'),(24,15,'ddddddddddd')]
TRACK_FRONT_2=[
 (5,8,'ddddddddd'),(6,6,'ddhhwwhhdd'),(7,5,'dhmsssemmhd'),(8,5,'dhmeseemmhd'),(9,5,'dheseseemhd'),(10,5,'dywwhhhmmmd'),(11,5,'dyhmmmmmssed'),(12,5,'dyhmmmmmssed'),(13,5,'deeeessseedd'),(14,5,'dglaaggllmd'),(15,5,'dyyhhmmmssed'),(16,5,'dyhmmmsmssed'),(17,5,'dyhmmmsmssed'),(18,5,'deeeessseedd'),(19,5,'dglggggllmd'),(20,5,'dywhhmmmmmd'),(21,5,'dyhmmmssmsed'),(22,5,'dyhmmmssmsddd'),(23,5,'dhhmmmmmmssdd'),(24,5,'dhwwwhhhhhmmdd'),(25,5,'dhhhmmmmmmmmssd'),(26,5,'dmmmmmmmmssseed'),(27,6,'dddddddddddddd')]
ART['trackplate_greaves']=TRACK_BACK_2+TRACK_FRONT_2
HORN_2=[
 (4,6,'ddddddddd'),(5,5,'ddzzzyyydd'),(6,4,'dzyyxxxyyyd'),(7,4,'dzyddddxyyyd'),(8,4,'dzydeeedxyyyd'),(9,4,'dzydeeedxyyyd'),(10,5,'dzydeeedzyyd'),(11,5,'dzyyyyyzyd'),(12,6,'ddyzzzzydd'),(13,6,'dTqqppprrrd'),(14,6,'dTqqppprrrd'),(15,7,'dTqqppprrrd'),(16,7,'dTqqppprrd'),(17,8,'dTqqppprrd'),(18,9,'dTqqppprrd'),(19,10,'dTqqppprrrd'),(20,11,'dTqqppprrrd...ddd'),(21,12,'dTqqqppprrd..dagd'),(22,13,'dTqqqppprrddagtd'),(23,14,'dTqqqppprrragtd'),(24,15,'dTqqqppprraagd'),(25,16,'dqqqqppprrrdd'),(26,17,'dppppprrrdd'),(27,19,'ddddddddd')]
CORD_2=[(12,14,'dd'),(13,14,'drd'),(14,14,'drpd'),(15,15,'drpd'),(16,15,'drd'),(17,16,'drd'),(18,16,'drd'),(19,17,'drd'),(20,17,'dd'),(23,13,'drd'),(24,12,'drpd'),(25,11,'drpdd'),(26,11,'drd.drd'),(27,11,'drd.drd'),(28,12,'drprd'),(29,13,'dddd')]
ART['pursuit_horn']=HORN_2+CORD_2
