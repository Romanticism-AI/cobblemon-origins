from pathlib import Path
import os
import json,hashlib
from zipfile import ZipFile
from io import BytesIO
import ember_scrape_sootcap_cook as soot
import rushwater_field_poultice as field
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from moltres.ashford_ember_scrape import navigate
from blackglass_survey_chalk import build as chalk
Q=Path(os.environ['ORIGINS_QUALIFIED'])
B=Path(os.environ['ORIGINS_HISTORICAL_BUILD'])
O=Path(os.environ['ORIGINS_RECOVERED'])
L=Path(os.environ['ORIGINS_TERRAIN_LINEAGE'])
def check(raw,pin,path):
    got=hashlib.sha256(raw).hexdigest();print(path.name,got,got==pin)
    if got==pin:path.write_bytes(raw);return True
    return False
# Archive-byte reconstruction, not independent geometry requalification. Original
# geometry is missing; use actual surviving native packets for candidate path matrix,
# and verify final historical byte pin instead of changing any source check.
proof=json.loads((B/'hunts/Ashford-Ember-Scrape-Proof.json').read_text())
pts=tuple(tuple(x) for x in proof['retreat_check']['source_join_feet'])+tuple(tuple(proof[k]) for k in ('field','quiet_ledge'))+tuple(tuple(x) for x in proof['habitat_candidate_cells'])+(soot.STAND,)
expected={soot.SOIL:'basalt',soot.BED:'air',soot.HOST:'air',(-1015,88,631):'air',(-1014,86,631):'basalt',soot.STAND:'air',(-1014,88,631):'air',(-1016,88,631):'blackstone',(-1015,88,633):'basalt'}
footprint={soot.BED:'podzol',soot.HOST:'brown_mushroom'}
for path in [L/'ORIGINS-Continental-Geometry.zip',L/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip',L/'ashford.zip',L/'ashford-v3.zip',L/'wet72-macro-landmass.zip']:
    if not path.is_file():continue
    try:
        orig={}
        with ZipFile(path) as z:
            packs={rx:records(z.read(f'region/r.{rx}.1.mca')) for rx in soot.REGIONS}
        for cx in range(-65,-60):
            for cz in range(36,41):
                pkt=packs[cx//32].get(cx%32+32*(cz%32))
                if pkt:orig.update({(cx*16+x,y,cz*16+t):v.removeprefix('minecraft:') for (x,y,t),v in parse_chunk(payload(pkt),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'}).items()})
        if not all(orig.get(k,'air')==v for k,v in expected.items()):print(path.name,'shape mismatch');continue
        d=[[len(navigate(orig,a,b))-1 for b in pts] for a in pts]
        if any(n<0 for row in d for n in row):continue
        ev={'expected':list(expected.items()),'footprint':list(footprint.items()),'stand':soot.STAND,'waypoints':pts,'dryDistancesUnchanged':d,'quietLedgeSteps':7,'eastJoinSteps':56,'westJoinSteps':41,'regionSha256':soot.REGIONS,'nativeSourceSha256':soot.GEOMETRY,'fluidCellsWritten':0}
        raw=soot.compile_pack(ev,(Q/'workshop-foundation.zip').read_bytes(),(Q/'shore-foundation.zip').read_bytes())
        if check(raw,'32c5fdc6cfa660bdfa5cd84c0b1f81c7e87123f021ad119fdd742a3167531255',O/'original-3.zip'):break
    except Exception as e:print(path.name,type(e).__name__,str(e)[:200])
if (O/'original-3.zip').is_file():
    result=chalk((O/'original-3.zip').read_bytes(),(O/'economy.zip').read_bytes())
    print('chalk result',type(result),len(result))
    for raw,pin,name in zip(result,['907d077e9685f68e4ed3cd6af717ee3dacfd57eb98665013bb75f0a3d9a83c13','9bde4d63f3761ddd25d27b15db70f4a80e250b1536802830e15a2c3a484c90be'],['chalk.zip','sootcap.zip']):check(raw,pin,O/name)
# Exact known four stances copied from original immutable signed route. Verify
# reconstructed ZIP against historical SHA; not a new terrain verification.
feet={k+'/'+which:{'feet':pos,'floor':floor,'airLayers':3} for k,inside in field.FEET.items() for which,pos,floor in [('inner',inside,'polished_tuff'),('outer',field.OUTER[k],'clay')]}
old=field.bind
try:
    field.bind=lambda unused,route:feet
    raw=field.build((O/'economy.zip').read_bytes(),None,(B/'hunts/Rushwater-Flats-Hunt-Proof.json').read_bytes())
    check(raw,'fbc4859902f0184677b00d6a9cdd1a483b6a9fb34365f5bcd924dce634f32ac7',O/'field.zip')
finally:field.bind=old
