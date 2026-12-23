"""Hand-keyed original native32 signature inventory candidates.
Every row is manually laid, not interpolated from earlier artwork.
"""
from PIL import Image
# Shared muted deep edge with coherent material-dependent ramps, no pure-black
# decorative outline. Each item has its own layout and direct authored pixels.
PAL={'.':'00000000','d':'292d35','e':'424452','s':'626874','m':'81858b','h':'a4a9a8','w':'d0d5cc','t':'6b6151','l':'927d5c','g':'be9b62','a':'edcf86','b':'353a46','r':'4e5e70','c':'5695af','C':'89d8d9','W':'c8f4ee','v':'3b5248','j':'527e5b','k':'79b779','K':'b1dd91','Z':'e3f4b3','o':'54403d','p':'8b6553','q':'b48a67','T':'d5ad7d','x':'4a3f49','y':'66575d','z':'91828a'}
# F027 parallel angular hardwood guide on bronze crossbar. One clearly
# separate white feather attaches to rail, not a third parallel component.
FLOCK=[
 (2,19,'ddd'),(3,18,'dwhd'),(4,18,'dwhd...ddd'),(5,17,'dhmd...dwhd'),(6,17,'dhmd...dhmd'),(7,16,'dhmd...dhmd'),(8,16,'dCmd...dhmd'),(9,15,'dhmd...dhmd'),(10,15,'dhmd...dhmd'),(11,14,'dhmd...dhmd'),(12,14,'dhmd...dhmdw'),(13,13,'dhmd...dhmdwd'),(14,13,'dhmd...dhmdwhd'),(15,12,'dhmd...dhmdwwhd'),(16,12,'dhmd...dhmdwhdd'),(17,11,'dmgd...dmgdhd'),(18,11,'dggd...dggd'),(19,10,'dhmd...dhed'),(20,10,'dhed...dhed'),(21,9,'dhmd...dhmd'),(22,9,'dhmd...dhmd'),(23,8,'dhed...dhed'),(24,7,'dddggggggdd'),(25,6,'dlgaggaaggd'),(26,6,'dlgggggggdd'),(27,7,'dtttttttdd'),(28,8,'dddddddd')]
# F046 quarry bracer, rectangular beveled plate with stacked rock stratum, not
# coin/boxing glove. Broad leather side and solid wrap visible down its length.
QUARRY=[
 (4,11,'ddddddddd'),(5,9,'ddhwwwwwwhdd'),(6,8,'dhwhhhhhhmmed'),(7,7,'dhwhhmmmhmmsed'),(8,7,'dhwhmmmmhmmsed'),(9,6,'dhwmmsssmmmsed'),(10,6,'dhwhmssmmmmsed'),(11,5,'dhwhmmmssmmmsed'),(12,5,'dhwmmmmssmmmsed'),(13,5,'dhwhmmmmsmmmsed'),(14,5,'dhwhhmmmmmmmsed'),(15,5,'dhhmmmmmmmmsed'),(16,6,'dmmmmmmmsssed'),(17,6,'ddsssssseeeed'),(18,7,'dwwwhhhhmmmd'),(19,7,'dhmmmmmmssmd'),(20,7,'dmmmmmmsssed'),(21,8,'dwwwhhhmmmd'),(22,8,'dhmmmmmmssd'),(23,9,'dmmmmmmssed'),(24,9,'dwwwhhhmmed'),(25,10,'dhmmmmmsed'),(26,11,'dmmmmssed'),(27,12,'dddddddd')]
# F051 closed wrap and cyan pulse seam around short diamond hand plates.
# Diagonal forearm band silhouette distinct from long slab quarry bracer.
PULSE=[
 (4,17,'ddd'),(5,14,'dddWcddd'),(6,12,'ddhWCcmmdd'),(7,11,'dhwwWCcmmsd'),(8,10,'dhwhhWCcmmsd'),(9,9,'dhwmmhWCcmmsd'),(10,8,'dhwmmmhWCcmsed'),(11,7,'dhwmmmmhWCcmsed'),(12,7,'dhhmssmmhWCcsed'),(13,6,'dhwmmhhhmmhWCced'),(14,6,'dhwmmmssmmmhhced'),(15,6,'dhhmmmmssmmmmced'),(16,5,'dwhhmmmmmssmmhCed'),(17,5,'dhmmssmmmmhWWWcd'),(18,5,'dmmmmssmmWCchhed'),(19,6,'dhmmmmmWCcmmmdd'),(20,6,'dhwmmmWCcmmmsd'),(21,6,'dmmmmWCcmmmssed'),(22,7,'dhmmWCcmmmssed'),(23,7,'dhhWCcmmmssed'),(24,8,'dhWCcmmmssed'),(25,9,'dhCmmmssed'),(26,10,'dmmssed'),(27,11,'dddddd')]
# F058 two dark iron ovals clamp one translucent green capsule. Short vertical
# leather grip anchors this silhouette as a held magical focus, not goggles.
MITOSIS=[
 (4,11,'ddd.......ddd'),(5,9,'ddhhdd.....ddhhdd'),(6,8,'dhhmmmd...dhhmmmd'),(7,7,'dhmssemd.dhmssemd'),(8,7,'dhmsvemd.dhmsvemd'),(9,6,'dhmvKjemddhmvKjemd'),(10,6,'dhmvKKjjvvjjKKjemd'),(11,6,'dhmvKZKKKKKKZKjemd'),(12,6,'dhmvKKZZKKZZKKjemd'),(13,6,'dhmvjKKKKKKKKjjemd'),(14,6,'dhmvjKKKKKKKKjjemd'),(15,6,'dhmvjjjjKKjjjjjemd'),(16,7,'dhmsvjedvjemsed'),(17,7,'dhmssed.dhmsed'),(18,8,'dhmmmd...dhmmd'),(19,9,'ddmmdddddddmd'),(20,11,'ddhmmhdd'),(21,12,'dhmmmd'),(22,12,'dtggtd'),(23,12,'dgltld'),(24,12,'dtlltd'),(25,12,'dgltld'),(26,12,'dtlltd'),(27,12,'dggltd'),(28,13,'dddd')]
# F069 broad short stepped shield, inset charcoal stone blocks with exposed
# warm wood border and rectangular handle aperture (alpha is real).
HEWN=[
 (4,10,'ddddddddddd'),(5,7,'dddgggggggggddd'),(6,6,'dgggggaagggggggdd'),(7,5,'dglhhhhhhhhhhmlggd'),(8,5,'dglhmmmssmmmsmlggd'),(9,5,'dglhmmmssmmmsmlggd'),(10,5,'dglhsssdeesssmlggd'),(11,5,'dglhmmde...dmlggd'),(12,5,'dglhmmde...dmlggd'),(13,5,'dglhmmde...dmlggd'),(14,5,'dglhmmde...dmlggd'),(15,5,'dglhsssdeedssmlggd'),(16,5,'dglhmmmssmmmsmlggd'),(17,5,'dglhmmmssmmmsmlggd'),(18,5,'dglhssseeesssmlggd'),(19,6,'dglhmmmssmmmlggd'),(20,6,'dglhmmmssmmmlggd'),(21,7,'dglhsssessmlggd'),(22,8,'dglhmmssmlggd'),(23,9,'dglhssmlggd'),(24,10,'dggggggggd'),(25,12,'ddddddd')]
# F085 two active metal jaws with serrated inner teeth around an actual
# ochre square survey stake. Topographic tool not a pair of pills.
JAW=[
 (3,14,'dddd'),(4,13,'dTaTdd'),(5,13,'daTqpd'),(6,13,'dTqqpd'),(7,13,'dTqqpd'),(8,13,'dTqqpd'),(9,13,'dTqqpd'),(10,7,'ddd...dTqqpd...ddd'),(11,5,'ddhhhdd.dTqqpd.ddhhhdd'),(12,5,'dhmhhmddTqqpddmhhmhed'),(13,4,'dhmssssddTqqpddssssmhed'),(14,4,'dhmssed.dTqqpd.dessmhed'),(15,4,'dhmssed.dTqqpd.dessmhed'),(16,5,'dhmsssddTqqpddsssmhed'),(17,5,'dhmssed.dTqqpd.desshed'),(18,6,'dhmsssddTqqpddssmhed'),(19,6,'dhmsed.gTqqpd.geshed'),(20,7,'dhmssddTqqpddsmhed'),(21,8,'dhmmddTqqpddmhed'),(22,9,'dhmmmddppddmmhed'),(23,10,'dhmmmmhhmmmmhed'),(24,11,'dmmmggggmmmmd'),(25,12,'dmmglgldmmd'),(26,13,'ddddddddd')]
ART={'flockfork_sight':FLOCK,'quarry_knuckles':QUARRY,'pulsebound_wraps':PULSE,'mitosis_lens':MITOSIS,'hewn_shelter':HEWN,'surveyors_jaw':JAW}
def make(key):
 im=Image.new('RGBA',(32,32))
 for y,x,row in ART[key]:
  for i,k in enumerate(row):
   if k=='.':continue
   color=PAL[k];assert 0<=x+i<32 and 0<=y<32
   im.putpixel((x+i,y),(*bytes.fromhex(color),255))
 return im
# Individually revised after comparing actual 1x draft. The quarry bracer now
# has an obviously rectangular angled slab and a short separate rear bracer;
# pulse is a closed fist with stepped knuckle ridge, crossing fabric bands.
QUARRY_BACK=[
 (3,17,'ddddddd'),(4,16,'dhwhhhmd'),(5,15,'dwhmmmmmd'),(6,15,'dhmmmsmsd'),(7,14,'dwhmmmsmsd'),(8,14,'dhmmsssmsd'),(9,14,'dhmmmssmsd'),(10,14,'dhmmsssmsd'),(11,15,'dmmmmssed'),(12,15,'ddssseeed'),(13,15,'dhhhhmmmd'),(14,15,'dmmmsssmd'),(15,15,'dhhhhmmmd'),(16,16,'dmmmssed'),(17,17,'dddddd')]
QUARRY_FRONT=[
 (9,8,'dddddddd'),(10,7,'dhwwwwwhd'),(11,6,'dhwhhhhmmed'),(12,5,'dhwhmmmmmsed'),(13,5,'dhwhmmmsmsed'),(14,5,'dhwhmmssmsed'),(15,5,'dhwhmmssmsed'),(16,5,'dhwhhmmmmsed'),(17,5,'dhmmmmmmssed'),(18,6,'dmmmmmmssed'),(19,6,'ddsssseeedd'),(20,7,'dwwhhhhmmsd'),(21,7,'dhmmmmmssed'),(22,7,'dmmmmsssessd'),(23,8,'dwwhhhhmmsd'),(24,8,'dhmmmmsssed'),(25,9,'dmmmmsssed'),(26,9,'dwwhhmmsed'),(27,10,'dhmmsseed'),(28,11,'dddddddd')]
# Deliberate layering; transparent upper rows do not erase the second bracer.
ART['quarry_knuckles']=QUARRY_BACK+QUARRY_FRONT
PULSE_2=[
 (4,12,'ddd...ddd'),(5,10,'ddwmd.ddwmd...ddd'),(6,9,'dwhhmdhwhhmd.ddwmd'),(7,8,'dwhmmsdhmmmsdhwhhmd'),(8,8,'dhmmssmmhmmssdhmmmd'),(9,7,'dwhmmmhmmmssmmmsssd'),(10,7,'dhmmmssmhhmmmssmmsed'),(11,7,'dhhmmmmmhhmmmmmssed'),(12,7,'dwhhmmmmhWCchmmsed'),(13,7,'dhmmmssmWCchmmmsed'),(14,7,'dmmmmssWCchmmsmsed'),(15,7,'dwhhmmWCchmmssmsed'),(16,7,'dhmmmWCchmmmssmsed'),(17,8,'dmmmWCchmmssmsed'),(18,8,'dwhWCchmmmssmsed'),(19,8,'dhWCchmmmssmmsed'),(20,8,'dWCchmmssmmmed'),(21,9,'dchhmmmssmmed'),(22,9,'dwhhhmmmmmsed'),(23,9,'dhmmmmmmssed'),(24,9,'dmmmsssssmed'),(25,10,'dwwwhhhmmed'),(26,10,'dhmmmmssed'),(27,11,'dmmmmssed'),(28,12,'dddddddd')]
ART['pulsebound_wraps']=PULSE_2
# Refine capsule vs dual ring: real distinct openings in both iron ovals;
# green core is a single thick oval, not a crescent or two green blocks.
MITOSIS_2=[
 (4,8,'dddd.........dddd'),(5,7,'dhhmdd.......ddmhhd'),(6,6,'dhmmedd.....ddemmhd'),(7,6,'dhm..ed.....de..mhd'),(8,5,'dhm...ed.vvv.de...mhd'),(9,5,'dhm...eddjKKjdde...mhd'),(10,5,'dhm...edjKZZKjde...mhd'),(11,5,'dhm...edjKZZKjde...mhd'),(12,5,'dhm...edjKZZKjde...mhd'),(13,5,'dhm...edjKKKKjde...mhd'),(14,5,'dhm...edjjKKjjde...mhd'),(15,5,'dhm...edvjKKjvde...mhd'),(16,6,'dhm..ed.vjjv.de..mhd'),(17,6,'dhmmedd..vv..ddemmhd'),(18,7,'dhhmddddddddddmhhd'),(19,8,'ddmmmhhhhhmmmdd'),(20,11,'ddhmmhdd'),(21,12,'dhmmmd'),(22,12,'dtggtd'),(23,12,'dgltld'),(24,12,'dtlltd'),(25,12,'dgltld'),(26,12,'dtlltd'),(27,12,'dggltd'),(28,13,'dddd')]
ART['mitosis_lens']=MITOSIS_2
# Wider stepped basalt shield; visibly exposed timber planks behind the dark
# masonry and through-handle opening. Less like a small gold pendant.
HEWN_2=[
 (3,8,'dddddddddddddd'),(4,5,'dddtttttttttttttddd'),(5,4,'dttlllllllggllllttdd'),(6,3,'dtthhhhhhhhmmmmlttld'),(7,3,'dthmmmmmmssmmmslttld'),(8,3,'dthmmmmmmssmmmslttld'),(9,3,'dthssssseeeessslttld'),(10,3,'dthmmmssmmmmmslttld'),(11,3,'dthmmmse....dslttld'),(12,3,'dthmmmse....dslttld'),(13,3,'dthmmmse....dslttld'),(14,3,'dthmmmse....dslttld'),(15,3,'dthmmmse....dslttld'),(16,3,'dthssssseeeessslttld'),(17,3,'dthmmmssmmmmslttld'),(18,4,'dthmmmssmmmmslttld'),(19,4,'dthssssseessslttld'),(20,5,'dthmmmssmmmslttld'),(21,5,'dthmmmssmmmslttld'),(22,6,'dthsssseesslttld'),(23,7,'dthmmmssmslttld'),(24,8,'dthmmssslttld'),(25,9,'dthmsmslttld'),(26,10,'dttllttttdd'),(27,11,'dddddddd')]
ART['hewn_shelter']=HEWN_2
