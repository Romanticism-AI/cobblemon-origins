"""Archive fresh, read-back-verified Minecraft 1.21.1 region geometry, with no world boot."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
import math
import os
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sparse_world as sparse
from save_evidence import NBT

VERSION=3955
SECTOR=4096
MIN_Y=-64
MAX_SELECTED=24_000
MAX_CELLS=8_000_000
MAX_JOBS=256
MAX_REGION_BYTES=(1024*64+2)*SECTOR
AIR='minecraft:air'
MACRO_WOODLAND_LOGS={'minecraft:spruce_log','minecraft:oak_log','minecraft:acacia_log','minecraft:birch_log'}
MACRO_WOODLAND_LEAVES={'minecraft:spruce_leaves','minecraft:oak_leaves','minecraft:acacia_leaves','minecraft:birch_leaves'}
WETLAND_PLANTS={'minecraft:short_grass','minecraft:fern'}
COOK_PLANTS={'minecraft:brown_mushroom'}
COOK_SOILS={'minecraft:podzol'}
COMMERCIAL_SHELF={'minecraft:smithing_table','minecraft:copper_ore','minecraft:iron_ore'}
STORMFERN_HOSTS={'minecraft:dirt'}
MELTWATER_SOURCES=frozenset((x,104,z) for x,z in ((-1288,-442),(-1287,-442),(-1288,-441),(-1287,-441),(-1286,-441)))
# Separate prospective Rimewood pool. This flag is deliberately not implied
# by the five-cell Meltwater fishing codec; both exact scopes stay distinct.
RIMEWOOD_POOL_ROWS=((-1531,-1673,-1669),(-1530,-1675,-1667),(-1529,-1675,-1666),
                    (-1528,-1675,-1666),(-1527,-1675,-1666),(-1526,-1674,-1668),
                    (-1525,-1672,-1670))
RIMEWOOD_POOL_SOURCES=frozenset((x,y,z) for z,a,b in RIMEWOOD_POOL_ROWS for x in range(a,b+1) for y in (94,95))
# Independent naturally shallow Rushwater backswale with a deeper center
# and one exact horizontal fallen wood remnant. No generic pool or log flag.
RUSHWATER_MARSH_ROWS=((553,921,925),(554,919,927),(555,918,929),(556,918,930),
                     (557,919,931),(558,921,931),(559,922,930),(560,922,929),
                     (561,923,928),(562,923,926))
RUSHWATER_MARSH_SOURCES=(frozenset((x,67,z) for z,a,b in RUSHWATER_MARSH_ROWS for x in range(a,b+1))|
                        frozenset((x,66,z) for x in range(923,928) for z in range(555,560)))
RUSHWATER_FALLEN_LOGS=frozenset((x,69,553) for x in range(914,918))
RUSHWATER_LOG_X='minecraft:spruce_log[axis=x]'
# Fixed actual native fallen trunks in individually reviewed macro vistas.
MACRO_VISTA_HORIZONTAL={
    **{(x,168,-1490):'minecraft:spruce_log[axis=x]' for x in range(-2350,-2345)},
    **{(x,74,479):'minecraft:oak_log[axis=x]' for x in range(919,924)},
    **{(-995,92,z):'minecraft:acacia_log[axis=z]' for z in range(844,849)}
}
MACRO_VISTA_LOG_KEYS=frozenset(MACRO_VISTA_HORIZONTAL.values())
def horizontal_log_allowed(key,position,rushwater,macro_vista):
    return (rushwater and key==RUSHWATER_LOG_X and position in RUSHWATER_FALLEN_LOGS) or (macro_vista and MACRO_VISTA_HORIZONTAL.get(position)==key)

# Individually authored macro tarn/oxbow shapes; exact source positions only.
MACRO_HABITAT_POOLS=(
    ('Rimeglass Riffle',-2321,164,-1460,((-6,-4,2),(-5,-7,6),(-4,-9,7),(-3,-9,9),(-2,-10,9),(-1,-11,9),(0,-11,8),(1,-10,8),(2,-9,7),(3,-8,6),(4,-7,5),(5,-4,3),(6,-2,1))),
    ('Hollowice Tarn',-1551,105,-2611,((-7,-3,2),(-6,-6,5),(-5,-8,7),(-4,-9,9),(-3,-10,10),(-2,-11,10),(-1,-11,11),(0,-11,11),(1,-11,11),(2,-10,10),(3,-9,10),(4,-8,8),(5,-6,7),(6,-4,4),(7,-1,2))),
    ('Willowreed Oxbow',880,72,438,((-7,-7,-2),(-6,-9,0),(-5,-10,3),(-4,-11,6),(-3,-11,8),(-2,-10,10),(-1,-9,11),(0,-8,11),(1,-7,11),(2,-5,10),(3,-4,9),(4,-3,8),(5,-1,7),(6,1,5),(7,2,3))))
def macro_pool_columns(spec):
    _,X,Y,Z,rows=spec
    return frozenset((X+x,Z+z) for z,a,b in rows for x in range(a,b+1))
def macro_pool_cells(spec):
    _,X,Y,Z,rows=spec
    f=macro_pool_columns(spec)
    def inside(x,z,r):
        return all((x+a,z+b) in f for a in range(-r,r+1) for b in range(-r,r+1))
    return frozenset((x,Y-d,z) for x,z in f for d in range(1+int(inside(x,z,1))+int(spec[0]=='Hollowice Tarn' and inside(x,z,3))))
MACRO_HABITAT_SOURCES=frozenset().union(*(macro_pool_cells(s) for s in MACRO_HABITAT_POOLS))
# Separate actual cooled volcanic water scopes: no lava or generic source water.
MOLTRES_COOL_POOLS=(
    ('Scoria Cistern Runoff',-971,84,806,((-7,-1,1),(-6,-1,1),(-5,-2,2),(-4,-3,3),(-3,-6,4),(-2,-8,6),(-1,-9,8),(0,-10,9),(1,-10,10),(2,-9,10),(3,-8,9),(4,-7,8),(5,-5,6),(6,-3,3),(7,-1,1))),
    ('Redwash Mineral Spring',-1306,114,496,((-6,-2,2),(-5,-4,5),(-4,-6,7),(-3,-8,7),(-2,-9,8),(-1,-9,9),(0,-9,9),(1,-8,10),(2,-8,10),(3,-7,9),(4,-6,8),(5,-3,6),(6,-1,3))))
MOLTRES_COOL_SOURCES=frozenset().union(*(macro_pool_cells(s) for s in MOLTRES_COOL_POOLS))
LATE_COLD_SHORE_POOLS=(
 ('Shelterwood Sedge Melt Pond',-1300,103,-465,((-4,-1,1),(-3,-2,2),(-2,-3,2),(-1,-3,3),(0,-3,3),(1,-2,3),(2,-2,2),(3,-1,1))),
 ('Moraine Pebble Run',-1791,94,-1130,((-3,-1,1),(-2,-2,1),(-1,-3,2),(0,-2,3),(1,-1,2),(2,0,2),(3,1,1))),
 ('Iceglass Shiver Tarn',-1457,129,-1927,((-3,-1,1),(-2,-2,2),(-1,-3,3),(0,-3,3),(1,-3,2),(2,-2,2),(3,-1,1))))
def late_cold_shore_cells(spec):
    name,X,Y,Z,rows=spec;f=macro_pool_columns(spec)
    def inside(x,z,r):return all((x+a,z+b) in f for a in range(-r,r+1) for b in range(-r,r+1))
    return frozenset((x,Y-d,z) for x,z in f for d in range(1+int(inside(x,z,1))+int(name=='Iceglass Shiver Tarn' and inside(x,z,2))))
LATE_COLD_SHORE_SOURCES=frozenset().union(*(late_cold_shore_cells(s) for s in LATE_COLD_SHORE_POOLS))
# Separate OFF Reedlock wet habitat; keep every previous exact source
# scope unchanged and refuse these positions unless specifically enabled.
REEDLOCK_SEDGE_POOL=('Reedlock Sedge Backswale',1281,64,469,((-5,-1,2),(-4,-3,4),(-3,-4,5),(-2,-5,5),(-1,-5,6),(0,-6,6),(1,-6,5),(2,-5,5),(3,-4,4),(4,-3,3),(5,-1,1)))
REEDLOCK_SEDGE_SOURCES=late_cold_shore_cells(REEDLOCK_SEDGE_POOL)
assert len(REEDLOCK_SEDGE_SOURCES)==156 and not REEDLOCK_SEDGE_SOURCES&LATE_COLD_SHORE_SOURCES
def reviewed_source_water(meltwater_sources=False,rimewood_pool_sources=False,rushwater_marsh_sources=False,macro_habitat_sources=False,moltres_cool_sources=False,late_cold_shore_sources=False,reedlock_sedge_sources=False):
    return ((MELTWATER_SOURCES if meltwater_sources else frozenset())|
            (RIMEWOOD_POOL_SOURCES if rimewood_pool_sources else frozenset())|
            (RUSHWATER_MARSH_SOURCES if rushwater_marsh_sources else frozenset())|
            (MACRO_HABITAT_SOURCES if macro_habitat_sources else frozenset())|
            (MOLTRES_COOL_SOURCES if moltres_cool_sources else frozenset()) |
            (LATE_COLD_SHORE_SOURCES if late_cold_shore_sources else frozenset())|
            (REEDLOCK_SEDGE_SOURCES if reedlock_sedge_sources else frozenset()))
HEIGHTS=('MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES','OCEAN_FLOOR','WORLD_SURFACE')
NEUTRAL_MASK='origins.world-zero.neutral-mask.v1'
NEUTRAL_JOB='origins.world-zero.neutral-job.v1'
# Deliberately pinned to the reviewed central polygon for this realm snapshot.
CENTRAL_BOUNDARIES={
    '7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c':
        tuple((224*x,224*z) for x,z in ((-4,0),(-1,-1),(0,-2),(1,-2),(1,2),(2,4),(-1,1),(-4,1)))
}



def u16(b):return struct.pack('>H',b)
def i32(b):return struct.pack('>i',b)
def i64(b):return struct.pack('>q',b)
def string(s):
    raw=s.encode()
    return u16(len(raw))+raw


def field(tag,key,value):
    return bytes((tag,))+string(key)+value


def compound(fields):
    return b''.join(fields)+b'\0'


def root(fields):return b'\x0a\0\0'+compound(fields)


def tag_list(sub,values):
    return bytes((sub,))+i32(len(values))+b''.join(values)


def tag_array(values):
    return i32(len(values))+b''.join(struct.pack('>Q',word) for word in values)


def padded_words(values,bits):
    per=64//bits
    words=[0]*math.ceil(len(values)/per)
    mask=(1<<bits)-1
    for i,k in enumerate(values):
        if k&~mask:raise ValueError('Encountered value outside the palette width')
        words[i//per]|=k<<((i%per)*bits)
    return words


def decode_words(raw,bits,n):
    per=64//bits
    if len(raw)!=math.ceil(n/per)*8:raise ValueError('Invalid palette word count')
    words=tuple(x[0] for x in struct.iter_unpack('>Q',raw))
    mask=(1<<bits)-1
    return [(words[i//per]>>((i%per)*bits))&mask for i in range(n)]


# Exact OFF Lamp House shape positions; no general stair/slab palette.
LAMP_ROOF_STATES={}
def _lamp_shape(i,y,j,name,props):
    key='minecraft:'+name+'['+','.join(k+'='+v for k,v in sorted(props.items()))+']';LAMP_ROOF_STATES[-1480+i,y,-1939+j]=key
for i in range(-6,7):
 for j in range(-3,5):
  if (i<=-3 and j>=2) or (i>=4 and j<=-2):continue
  y=145-abs(i)
  if i==0:_lamp_shape(i,y,j,'spruce_slab',{'type':'bottom','waterlogged':'false'})
  else:_lamp_shape(i,y,j,('spruce' if abs(i)==6 else 'dark_oak')+'_stairs',{'facing':'east' if i<0 else 'west','half':'bottom','shape':'straight','waterlogged':'false'})
for i in range(6,10):
 for j in range(-1,3):
  if i==9 and j==2:continue
  if i in(6,9) or j in(-1,2):
   facing=('east' if i==6 else 'west') if i in(6,9) else ('south' if j==-1 else 'north');_lamp_shape(i,147,j,'dark_oak_stairs',{'facing':facing,'half':'bottom','shape':'straight','waterlogged':'false'})
  else:_lamp_shape(i,147,j,'spruce_slab',{'type':'bottom','waterlogged':'false'})
for i in range(5,11):
 for j in range(-2,4):
  if i not in(5,10) and j not in(-2,3):continue
  facing='east' if i==5 else 'west' if i==10 else 'south' if j==-2 else 'north';_lamp_shape(i,143,j,'stone_brick_stairs',{'facing':facing,'half':'top','shape':'straight','waterlogged':'false'})
for j in range(-3,2):_lamp_shape(-7,138,j,'dark_oak_slab',{'type':'top','waterlogged':'false'})
_lamp_shape(7,138,4,'dark_oak_slab',{'type':'top','waterlogged':'false'})
LAMP_ROOF_KEYS=frozenset(LAMP_ROOF_STATES.values());LAMP_ROOF_NAMES=frozenset(k.split('[',1)[0] for k in LAMP_ROOF_KEYS)
assert len(LAMP_ROOF_STATES)==127
def lamp_shape_properties(key):return dict(v.split('=',1) for v in key.split('[',1)[1][:-1].split(','))

def chunk_nbt(cx,cz,cells,*,persistent_spruce=False,wetland_plants=False,cook_plants=False,commercial_shelf=False,stormfern_hosts=False,meltwater_sources=False,rimewood_pool_sources=False,rushwater_marsh_sources=False,macro_habitat_sources=False,moltres_cool_sources=False,macro_woodland=False,macro_vista_logs=False,late_cold_shore_sources=False,lamp_roof_shapes=False,reedlock_sedge_sources=False):
    water_cells=reviewed_source_water(meltwater_sources,rimewood_pool_sources,rushwater_marsh_sources,macro_habitat_sources,moltres_cool_sources,late_cold_shore_sources,reedlock_sedge_sources);wet_mode=bool(water_cells)
    sections=defaultdict(dict)
    height=[0]*256
    solid_height=[0]*256
    blocking_height=[0]*256
    ocean_height=[0]*256
    for (x,y,z),material in cells.items():
        if material=="minecraft:water" and (cx*16+x,y,cz*16+z) not in water_cells:
            raise ValueError("Only independently reviewed source water cells allowed")
        if material in MACRO_VISTA_LOG_KEYS|{RUSHWATER_LOG_X} and not horizontal_log_allowed(material,(cx*16+x,y,cz*16+z),rushwater_marsh_sources,macro_vista_logs):
            raise ValueError('Exact reviewed horizontal fallen log only')
        if material in LAMP_ROOF_KEYS and not (lamp_roof_shapes and LAMP_ROOF_STATES.get((cx*16+x,y,cz*16+z))==material):raise ValueError('Exact reviewed Lamp roof shape only')
        if material in LAMP_ROOF_NAMES:raise ValueError('Unspecified partial shape refused')
        if material in STORMFERN_HOSTS and not stormfern_hosts:
            raise ValueError('Stormfern physical host requires explicit candidate codec')
        if material in COMMERCIAL_SHELF and not commercial_shelf:
            raise ValueError('Commercial shelf requires explicit candidate codec')
        if material in COOK_PLANTS|COOK_SOILS and not cook_plants:
            raise ValueError('Cook flora/soil requires explicit candidate codec')
        if not 0<=x<16 or not 0<=z<16 or not MIN_Y<=y<=318:
            raise ValueError('Chunk cell outside dry build envelope')
        sections[y//16][x+(z<<4)+((y%16)<<8)]=material
        col=x+(z<<4);height[col]=max(height[col],y-MIN_Y+1)
        if not ((wetland_plants and material in WETLAND_PLANTS) or (cook_plants and material in COOK_PLANTS)):
            blocking_height[col]=max(blocking_height[col],y-MIN_Y+1)
            if material!="minecraft:water":ocean_height[col]=max(ocean_height[col],y-MIN_Y+1)
            if not ((persistent_spruce and material=='minecraft:spruce_leaves') or (macro_woodland and material in MACRO_WOODLAND_LEAVES)):
                solid_height[col]=max(solid_height[col],y-MIN_Y+1)
    encoded=[]
    for sy,voxels in sorted(sections.items()):
        palette=([AIR] if len(voxels)!=4096 else [])+sorted(set(voxels.values()))
        indices={b:i for i,b in enumerate(palette)}
        def entry(v):
            props=[]
            if v in MACRO_VISTA_LOG_KEYS|{RUSHWATER_LOG_X}:
                props=[field(10,'Properties',compound([field(8,'axis',string(v[-2]))]))]
            if v in LAMP_ROOF_KEYS:
                props=[field(10,'Properties',compound([field(8,k,string(val)) for k,val in sorted(lamp_shape_properties(v).items())]))]
            if v=='minecraft:water' and wet_mode:
                props=[field(10,'Properties',compound([field(8,'level',string('0'))]))]
            if v=='minecraft:podzol' and cook_plants:
                props=[field(10,'Properties',compound([field(8,'snowy',string('false'))]))]
            if (v=='minecraft:spruce_leaves' and persistent_spruce) or (macro_woodland and v in MACRO_WOODLAND_LEAVES):
                props=[field(10,'Properties',compound([field(8,k,string(val))
                    for k,val in (('distance','7'),('persistent','true'),('waterlogged','false'))]))]
            return compound([field(8,'Name',string(v.split('[',1)[0] if v in MACRO_VISTA_LOG_KEYS|{RUSHWATER_LOG_X}|LAMP_ROOF_KEYS else v)),*props])
        entries=[entry(v) for v in palette]
        data=[]
        if len(palette)>1:
            values=[indices[voxels[i]] if i in voxels else indices[AIR] for i in range(4096)]
            data=[field(12,'data',tag_array(padded_words(values,max(4,(len(palette)-1).bit_length()))))]
        states=compound([field(9,'palette',tag_list(10,entries)),*data])
        biome=compound([field(9,'palette',tag_list(8,[string('minecraft:plains')]))])
        encoded.append(compound([field(1,'Y',struct.pack('>b',sy)),field(10,'block_states',states),field(10,'biomes',biome)]))
    hm=tag_array(padded_words(height,9))
    below_leaves=tag_array(padded_words(solid_height,9)) if persistent_spruce or macro_woodland or wetland_plants or cook_plants or wet_mode else hm
    blocking=tag_array(padded_words(blocking_height,9)) if wetland_plants or cook_plants or wet_mode else hm
    return root([
        field(3,'DataVersion',i32(VERSION)),field(3,'xPos',i32(cx)),field(3,'zPos',i32(cz)),
        field(3,'yPos',i32(-4)),field(8,'Status',string('minecraft:full')),
        field(4,'LastUpdate',i64(0)),field(4,'InhabitedTime',i64(0)),
        field(1,'isLightOn',b'\0'),field(9,'sections',tag_list(10,encoded)),
        field(9,'block_entities',tag_list(10,[])),field(9,'block_ticks',tag_list(10,[])),
        field(9,'fluid_ticks',tag_list(10,[])),
        field(9,'PostProcessing',tag_list(9,[tag_list(2,[]) for _ in range(24)])),
        field(10,'Heightmaps',compound([field(12,n,below_leaves if n=='MOTION_BLOCKING_NO_LEAVES' else hm if n=='WORLD_SURFACE' else tag_array(padded_words(ocean_height,9)) if wet_mode and n=='OCEAN_FLOOR' else blocking) for n in HEIGHTS])),
        field(10,'structures',compound([field(10,'starts',b'\0'),field(10,'References',b'\0')])),
    ])


def cell_digest(cx,cz,cells):
    h=sha256()
    h.update(struct.pack('>ii',cx,cz))
    for (x,y,z),m in sorted(cells.items()):
        h.update(struct.pack('>BhB',x,y,z));h.update(m.encode()+b'\0')
    return h.hexdigest()


def parse_chunk(raw,cx,cz,*,extra_dry=frozenset(),persistent_spruce=False,wetland_plants=False,cook_plants=False,commercial_shelf=False,stormfern_hosts=False,meltwater_sources=False,rimewood_pool_sources=False,rushwater_marsh_sources=False,macro_habitat_sources=False,moltres_cool_sources=False,macro_woodland=False,macro_vista_logs=False,late_cold_shore_sources=False,lamp_roof_shapes=False,reedlock_sedge_sources=False):
    water_cells=reviewed_source_water(meltwater_sources,rimewood_pool_sources,rushwater_marsh_sources,macro_habitat_sources,moltres_cool_sources,late_cold_shore_sources,reedlock_sedge_sources);wet_mode=bool(water_cells)
    # Exact candidate-only readers may supply additional full-cube materials.
    # Default production/native verification retains the reviewed dry palette.
    extra=frozenset(extra_dry)
    if not extra<={'moss_block'}:
        raise ValueError('Unreviewed opt-in full-cube palette')
    allowed=sparse.DRY|extra|({'spruce_leaves','spruce_log'} if persistent_spruce else set())
    if macro_woodland:
        allowed=allowed|{v.removeprefix('minecraft:') for v in MACRO_WOODLAND_LOGS|MACRO_WOODLAND_LEAVES}
    if wetland_plants:
        allowed=allowed|{v.removeprefix('minecraft:') for v in WETLAND_PLANTS}
    if cook_plants:
        allowed=allowed|{v.removeprefix('minecraft:') for v in COOK_PLANTS|COOK_SOILS}
    if wet_mode:allowed=allowed|{'water'}
    if lamp_roof_shapes:allowed=allowed|{v.removeprefix('minecraft:') for v in LAMP_ROOF_KEYS}
    if rushwater_marsh_sources:allowed=allowed|{'spruce_log[axis=x]'}
    if macro_vista_logs:allowed=allowed|{v.removeprefix('minecraft:') for v in MACRO_VISTA_LOG_KEYS}
    if stormfern_hosts:
        allowed=allowed|{v.removeprefix('minecraft:') for v in STORMFERN_HOSTS}
    if commercial_shelf:
        allowed=allowed|{v.removeprefix('minecraft:') for v in COMMERCIAL_SHELF}
    stream=NBT(raw);c=stream.root()
    if stream.s.read(1) or (c.get('DataVersion'),c.get('xPos'),c.get('zPos'),c.get('yPos'),c.get('Status'))!=(VERSION,cx,cz,-4,'minecraft:full'):
        raise ValueError('Chunk identity/version mismatch')
    if any(c[k] for k in ('block_entities','block_ticks','fluid_ticks')):raise ValueError('Unexpected block entity or tick')
    cells={};seen=set()
    for s in c['sections']:
        sy=s['Y']
        if sy in seen or not -4<=sy<=19:raise ValueError('Invalid section position')
        seen.add(sy)
        if s['biomes']!={'palette':['minecraft:plains']}:raise ValueError('Unexpected biome palette')
        p=s['block_states'];pal=[]
        for entry in p['palette']:
            name=entry['Name']
            if name in MACRO_WOODLAND_LOGS and entry.get('Properties',{}).get('axis') in ('x','z'):
                axis=entry['Properties']['axis'];key=name+'[axis='+axis+']'
                if entry.get('Properties')!={'axis':axis} or not ((rushwater_marsh_sources and key==RUSHWATER_LOG_X) or (macro_vista_logs and key in MACRO_VISTA_LOG_KEYS)):raise ValueError('Unreviewed horizontal log state')
                name=key
            if name in LAMP_ROOF_NAMES:
                key=name+'['+','.join(k+'='+v for k,v in sorted(entry.get('Properties',{}).items()))+']'
                if not lamp_roof_shapes or key not in LAMP_ROOF_KEYS:raise ValueError('Unreviewed native Lamp shape state')
                name=key
            pal.append(name)
        if not pal or len(pal)!=len(set(pal)) or any(k!=AIR and k.removeprefix('minecraft:') not in allowed for k in pal):
            raise ValueError('Invalid dry palette')
        for entry in p['palette']:
            if entry['Name']=='minecraft:water' and (not wet_mode or entry.get('Properties')!={'level':'0'}):
                raise ValueError('Exact reviewed source water only')
            if entry['Name'] in STORMFERN_HOSTS and (not stormfern_hosts or entry.get('Properties',{})!={}):
                raise ValueError('Stormfern host soil must be exact propertyless dry dirt')
            if entry['Name'] in COMMERCIAL_SHELF and (not commercial_shelf or entry.get('Properties',{})!={}):
                raise ValueError('Commercial shelf blocks must be exact propertyless dry full cubes')
            if entry['Name']=='minecraft:podzol' and (not cook_plants or entry.get('Properties')!={'snowy':'false'}):
                raise ValueError('Cook podzol must be explicit dry unsnowed support')
            if entry['Name']=='minecraft:brown_mushroom' and (not cook_plants or entry.get('Properties',{})!={}):
                raise ValueError('Cook mushroom must be exact propertyless flora')
            if entry['Name'] in MACRO_WOODLAND_LEAVES and (not (macro_woodland or (persistent_spruce and entry['Name']=='minecraft:spruce_leaves')) or
                    entry.get('Properties')!={'distance':'7','persistent':'true','waterlogged':'false'}):
                raise ValueError('New spruce leaves must be persistent, dry and fully specified')
        if len(pal)==1:
            if 'data' in p:raise ValueError('Single palette must be implicit')
            values=(0,)*4096
        else:
            values=decode_words(p['data'],max(4,(len(pal)-1).bit_length()),4096)
        for i,v in enumerate(values):
            if v>=len(pal):raise ValueError('Palette index out of bounds')
            m=pal[v]
            if m!=AIR:
                x=i&15;z=(i>>4)&15;y=sy*16+(i>>8)
                if m=='minecraft:water' and (cx*16+x,y,cz*16+z) not in water_cells:raise ValueError('Unreviewed source water cell')
                if m in MACRO_VISTA_LOG_KEYS|{RUSHWATER_LOG_X} and not horizontal_log_allowed(m,(cx*16+x,y,cz*16+z),rushwater_marsh_sources,macro_vista_logs):
                    raise ValueError('Unreviewed horizontal log cell')
                if m in LAMP_ROOF_KEYS and not (lamp_roof_shapes and LAMP_ROOF_STATES.get((cx*16+x,y,cz*16+z))==m):raise ValueError('Unreviewed native Lamp shape position')
                cells[x,y,z]=m
    heights=[0]*256
    solid_heights=[0]*256
    blocking_heights=[0]*256
    ocean_heights=[0]*256
    for (x,y,z),m in cells.items():
        i=x+16*z;heights[i]=max(heights[i],y-MIN_Y+1)
        if not ((wetland_plants and m in WETLAND_PLANTS) or (cook_plants and m in COOK_PLANTS)):
            blocking_heights[i]=max(blocking_heights[i],y-MIN_Y+1)
            if m!="minecraft:water":ocean_heights[i]=max(ocean_heights[i],y-MIN_Y+1)
            if not ((persistent_spruce and m=='minecraft:spruce_leaves') or (macro_woodland and m in MACRO_WOODLAND_LEAVES)):
                solid_heights[i]=max(solid_heights[i],y-MIN_Y+1)
    if set(c['Heightmaps'])!=set(HEIGHTS):
        raise ValueError('Incomplete heightmaps')
    for name,raw_height in c['Heightmaps'].items():
        expected=solid_heights if name=='MOTION_BLOCKING_NO_LEAVES' else heights if name=='WORLD_SURFACE' else ocean_heights if wet_mode and name=='OCEAN_FLOOR' else blocking_heights
        if decode_words(raw_height,9,256)!=expected:raise ValueError('Heightmap differs from authored solids')
    return cells


def make_region(rx,rz,chunks):
    head=bytearray(SECTOR*2);body=bytearray();scope={}
    for cx,cz,cells in chunks:
        if (cx//32,cz//32)!=(rx,rz):raise ValueError('Wrong region assignment')
        pos=(cx%32)+32*(cz%32)
        if pos in scope:raise ValueError('Duplicate region chunk')
        raw=chunk_nbt(cx,cz,cells)
        digest=cell_digest(cx,cz,cells)
        if cell_digest(cx,cz,parse_chunk(raw,cx,cz))!=digest:raise ValueError('Chunk roundtrip failed')
        packed=b'\x02'+zlib.compress(raw,6)
        payload=i32(len(packed))+packed
        n=math.ceil(len(payload)/SECTOR)
        start=2+len(body)//SECTOR
        if not 1<=n<=64 or start>0xffffff:raise ValueError('Chunk allocation limit exceeded')
        head[pos*4:pos*4+4]=start.to_bytes(3,'big')+bytes((n,))
        body.extend(payload)
        body.extend(b'\0'*(n*SECTOR-len(payload)))
        scope[pos]=(cx,cz,digest,len(cells))
    return head+body,scope


def verify_region(raw,rx,rz,scope):
    if not 8192<=len(raw)<=MAX_REGION_BYTES or len(raw)%SECTOR:raise ValueError('Invalid region length')
    used=set();observed=set()
    for pos in range(1024):
        table=raw[pos*4:pos*4+4]
        if table==b'\0'*4:continue
        offset,n=int.from_bytes(table[:3],'big'),table[3]
        span=set(range(offset,offset+n))
        if offset<2 or not n or len(raw)<(offset+n)*SECTOR or span&used or pos not in scope:
            raise ValueError('Unexpected or overlapping region sector')
        used.update(span);observed.add(pos)
        start=offset*SECTOR
        size=int.from_bytes(raw[start:start+4],'big')
        if not 2<=size<=n*SECTOR-4 or raw[start+4]!=2:raise ValueError('Unexpected region codec or size')
        if any(raw[start+4+size:(offset+n)*SECTOR]):raise ValueError('Nonzero sector padding')
        d=zlib.decompressobj()
        decoded=d.decompress(raw[start+5:start+4+size],512_000)
        if not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError('Invalid chunk compression')
        cx=rx*32+pos%32;cz=rz*32+pos//32
        cells=parse_chunk(decoded,cx,cz)
        if (cx,cz,cell_digest(cx,cz,cells),len(cells))!=scope[pos]:
            raise ValueError('On-disk region roundtrip differs from intended voxels')
    if observed!=set(scope) or len(used)!=len(raw)//SECTOR-2:raise ValueError('Region allocation inventory mismatch')


def within_central(poly,x,z):
    # Same half-open scanline convention as the pinned geographic reserve.
    sample_x=x+.5;sample_z=z+.5
    edges=[]
    for (a,b),(u,v) in zip(poly,poly[1:]+poly[:1]):
        if (b<=sample_z<v) or (v<=sample_z<b):
            edges.append(round(a+(u-a)*(sample_z-b)/(v-b),9))
    ordered=sorted(edges)
    return any(lo<=sample_x<hi for lo,hi in zip(ordered[::2],ordered[1::2]))


def regular(path):
    if not path.is_file() or path.is_symlink():raise ValueError('Expected a regular explicit input file')
    return sparse.bounded_read(path)


def parse_neutral(mask_path,job_path,realm_sha,masks):
    raw=regular(mask_path);job_raw=regular(job_path)
    digest=sha256(raw).hexdigest();job_digest=sha256(job_raw).hexdigest()
    mask=sparse.strict(raw);job=sparse.strict(job_raw)
    sparse.exact(mask,('schema','chunk_size','jurisdiction','pinned_realm_mask_sha256','chunks'),'neutral mask')
    sparse.exact(job,('schema','jurisdiction','private_test','pinned_realm_mask_sha256','neutral_mask_sha256','chunks'),'neutral job')
    if (mask['schema'],job['schema'])!=(NEUTRAL_MASK,NEUTRAL_JOB) or type(mask['chunk_size'])is not int or mask['chunk_size']!=16:
        raise ValueError('Expected neutral mask/job paired v1 formats')
    if mask['jurisdiction']!='central' or job['jurisdiction']!='central' or job['private_test'] is not True:
        raise ValueError('Neutral geometry must be explicit private central scope')
    if (mask['pinned_realm_mask_sha256']!=realm_sha or job['pinned_realm_mask_sha256']!=realm_sha
            or job['neutral_mask_sha256']!=digest or realm_sha not in CENTRAL_BOUNDARIES):
        raise ValueError('Neutral mask/job must bind to the reviewed exact realm snapshot and paired digest')
    poly=CENTRAL_BOUNDARIES[realm_sha]
    sections=mask['chunks'];ops=job['chunks']
    if (not isinstance(sections,list) or not isinstance(ops,list) or
            not 1<=len(sections)==len(ops)<=sparse.MAX_SELECTED_CHUNKS):
        raise ValueError('Invalid neutral mask and write chunk counts')
    authored={};count=0
    for item in sections:
        sparse.exact(item,('cx','cz','rows'),'neutral terrain mask')
        k=sparse.pos(item);cx,cz=k
        r=item['rows']
        if (k in authored or not isinstance(r,list) or len(r)!=16 or
                not all(isinstance(t,str) and sparse.ROW.fullmatch(t) for t in r)):
            raise ValueError('Invalid or duplicated neutral row mask')
        rows=tuple(int(t,16) for t in r)
        if not any(rows):raise ValueError('Empty neutral chunk mask')
        if any(cx*16<=x1 and cx*16+15>=x0 and cz*16<=z1 and cz*16+15>=z0
               for x0,z0,x1,z1 in sparse.BUILT_CORE_EXCLUSIONS):
            raise ValueError('Neutral mask touches a protected existing authored core')
        for group in masks.values():
            if any(a&b for a,b in zip(rows,group.get(k,(0,)*16))):
                raise ValueError('Neutral mask claims realm-owned columns')
        allowed={(x,z) for z,row in enumerate(rows) for x in range(16) if row&(1<<x)}
        if any(not within_central(poly,cx*16+x,cz*16+z) for x,z in allowed):
            raise ValueError('Neutral mask claims columns outside the exact central polygon')
        authored[k]=allowed
    chunks=[];claimed=set()
    for entry in ops:
        sparse.exact(entry,('cx','cz','columns'),'neutral authored chunk')
        k=sparse.pos(entry)
        if k in claimed or k not in authored:raise ValueError('Duplicated or undeclared neutral chunk')
        claimed.add(k)
        if not isinstance(entry['columns'],list) or not entry['columns']:
            raise ValueError('Empty neutral authored chunk')
        cells={}
        for item in entry['columns']:
            if not isinstance(item,list) or len(item)!=5:raise ValueError('Invalid neutral column record')
            x=sparse.integer(item[0],0,15,'neutral local X');z=sparse.integer(item[1],0,15,'neutral local Z')
            a=sparse.integer(item[2],-64,318,'neutral y_min');b=sparse.integer(item[3],a,318,'neutral y_max')
            m=sparse.block(item[4])
            if (x,z) not in authored[k] or m.removeprefix('minecraft:') not in sparse.DRY:
                raise ValueError('Neutral write outside owned mask or invalid non-dry material')
            for y in range(a,b+1):
                if (x,y,z) in cells:raise ValueError('Overlapping neutral authored voxels')
                if m in LAMP_ROOF_KEYS and not (lamp_roof_shapes and LAMP_ROOF_STATES.get((cx*16+x,y,cz*16+z))==m):raise ValueError('Unreviewed native Lamp shape position')
                cells[x,y,z]=m;count+=1
                if len(cells)>sparse.MAX_PER_CHUNK or count>sparse.MAX_WRITTEN_BLOCKS:
                    raise ValueError('Neutral geometry budget exceeded')
        if {(x,z) for x,_,z in cells}!=authored[k]:
            raise ValueError('The declared neutral mask must exactly equal authored write columns')
        chunks.append(sparse.Chunk('central',*k,cells))
    return 'neutral_'+digest[:16],chunks,{'neutral_mask_sha256':digest,'sha256':job_digest,'jurisdiction':'central'}


def job_dirs(dirs):
    seen=set();out=[]
    for directory in dirs:
        if not directory.is_dir() or directory.is_symlink():raise ValueError('Job directory must be a real generated folder')
        for path in sorted(directory.glob('*.json')):
            if path.resolve() in seen:continue
            seen.add(path.resolve())
            data=sparse.strict(regular(path))
            if isinstance(data,dict) and data.get('schema')==sparse.JOB_SCHEMA:out.append(path)
    return out


def stage_inputs(db,paths,mask_sha,masks,neutral_pairs=()):
    if not 1<=len(paths)+len(neutral_pairs)<=MAX_JOBS:raise ValueError('Provide 1..256 sparse or paired neutral jobs')
    db.execute('CREATE TABLE chunks(rx INTEGER, rz INTEGER, cx INTEGER, cz INTEGER, job TEXT, blocks BLOB, PRIMARY KEY(rx,rz,cx,cz,job))')
    db.execute('CREATE TABLE owners(cx INTEGER, cz INTEGER, local INTEGER, PRIMARY KEY(cx,cz,local)) WITHOUT ROWID')
    jobs={};total=0
    def sources():
        for p in paths:
            raw=regular(p)
            name,chunks=sparse.parse_job(sparse.strict(raw),mask_sha,masks)
            yield name,chunks,{'sha256':sha256(raw).hexdigest(),'jurisdiction':'realm'}
        for nm,nj in neutral_pairs:
            yield parse_neutral(nm,nj,mask_sha,masks)
    for name,chunks,source in sources():
        if name in jobs:raise ValueError('Repeated sparse job ID')
        entries=[(c.cx//32,c.cz//32,c.cx,c.cz,name,
                  zlib.compress(json.dumps([[x,y,z,m] for (x,y,z),m in sorted(c.cells.items())],separators=(',',':')).encode(),1))
                 for c in chunks]
        count=sum(len(c.cells) for c in chunks)
        total+=count
        if total>MAX_CELLS:raise ValueError('Whole-preview cell budget exceeded')
        jobs[name]={**source,'chunks':len(chunks),'dry_blocks':count}
        for c in chunks:
            occupied={(x,z) for x,_,z in c.cells}
            try:
                db.executemany('INSERT INTO owners VALUES(?,?,?)',((c.cx,c.cz,x+16*z) for x,z in sorted(occupied)))
            except sqlite3.IntegrityError as exc:
                raise ValueError(f'Sparse job {name} overlaps previous jobs at chunk {(c.cx,c.cz)}') from exc
        db.executemany('INSERT INTO chunks VALUES(?,?,?,?,?,?)',entries)
    db.commit()
    unique=db.execute('SELECT count(*) FROM (SELECT DISTINCT cx,cz FROM chunks)').fetchone()[0]
    if unique>MAX_SELECTED:raise ValueError('Whole-preview chunk budget exceeded')
    return jobs,total,unique


def iter_region(db,rx,rz):
    previous=None
    owners=set();merged={}
    for cx,cz,job,data in db.execute(
            'SELECT cx,cz,job,blocks FROM chunks WHERE rx=? AND rz=? ORDER BY cx,cz,job',(rx,rz)):
        k=cx,cz
        if previous!=k:
            if previous is not None:yield (*previous,merged)
            previous=k;owners=set();merged={}
        c={(x,y,z):m for x,y,z,m in json.loads(zlib.decompress(data))}
        occupied={(x,z) for x,_,z in c}
        if occupied&owners:raise ValueError(f'Jobs own the same horizontal column in chunk {k}')
        owners.update(occupied);merged.update(c)
    if previous is not None:yield (*previous,merged)


def zip_item(z,name,data):
    handle=ZipInfo(name,(2026,1,1,0,0,0))
    handle.external_attr=(0o100644<<16)
    z.writestr(handle,data,compress_type=ZIP_DEFLATED,compresslevel=4)


def export(mask,paths,output,neutral_pairs=()):
    # Atomic no-replace publication. No argument is a save root, no save is opened.
    if output.suffix!='.zip' or os.path.lexists(output):raise ValueError('Expected an absent output ZIP path')
    if not mask.is_file() or mask.is_symlink():raise ValueError('Must supply an explicit regular territorial mask file')
    raw=sparse.bounded_read(mask);mask_sha=sha256(raw).hexdigest()
    masks=sparse.parse_masks(sparse.strict(raw))
    with tempfile.TemporaryDirectory(prefix='.anvil-stage-',dir=output.parent) as stage:
        folder=Path(stage);payload=folder/'geometry.zip'
        with sqlite3.connect(folder/'stage.sqlite3') as db, ZipFile(payload,'x') as z:
            jobs,total,unique=stage_inputs(db,paths,mask_sha,masks,neutral_pairs)
            columns=db.execute('SELECT count(*) FROM owners').fetchone()[0]
            regions={}
            counts=0
            for rx,rz in db.execute('SELECT DISTINCT rx,rz FROM chunks ORDER BY rx,rz'):
                density,scope=make_region(rx,rz,iter_region(db,rx,rz))
                name=f'region/r.{rx}.{rz}.mca'
                zip_item(z,name,density)
                # Verify the bytes stored inside the actual deliverable, not just input data.
                verify_region(z.read(name),rx,rz,scope)
                block_count=sum(x[3] for x in scope.values());counts+=block_count
                regions[name]={'sha256':sha256(density).hexdigest(),'chunks':len(scope),'dry_blocks':block_count}
            if counts!=total or sum(r['chunks'] for r in regions.values())!=unique:
                raise ValueError('Region count differs from preflight')
            receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','game_version':'1.21.1',
                     'chunk_data_version':VERSION,'mask_sha256':mask_sha,'jobs':jobs,
                     'regions':regions,'terrain_chunks':unique,'dry_columns':columns,'dry_blocks':total,
                     'neutral_jobs':sum(j['jurisdiction']=='central' for j in jobs.values()),
                     'region_readback_verified':True,'has_world_metadata':False,
                     'runtime_client_verified':False,'runtime_server_verified':False,'realms_activated':[],
                     'import_policy':'region_geometry_preview_only_no_existing_saves'}
            zip_item(z,'geometry-receipt.json',(json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode())
            zip_item(z,'README.txt',b'OFFLINE GEOMETRY ONLY. No level.dat, spawn, entities, datapacks, EULA, or ready-to-play world.\nUse only in a disposable isolated import workspace. Never overwrite an existing save.\n')
        with payload.open('rb') as f:os.fsync(f.fileno())
        os.link(payload,output)
        dirfd=os.open(output.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(dirfd)
        finally:os.close(dirfd)
    return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',type=Path,required=True)
    p.add_argument('--job',type=Path,action='append',default=[])
    p.add_argument('--job-dir',type=Path,action='append',default=[],help='Select sparse-job v1 JSONs from a generated folder (not recursive)')
    p.add_argument('--neutral',type=Path,nargs=2,action='append',default=[],metavar=('MASK','JOB'),help='Explicit reviewed central mask/job pair')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    try:
        r=export(a.mask,a.job+job_dirs(a.job_dir),a.output,a.neutral)
        print(json.dumps({k:v for k,v in r.items() if k not in ('regions','jobs')} | {'regions':len(r['regions']),'jobs':len(r['jobs'])},indent=2))
    except (ValueError,OSError,sqlite3.Error) as exc:
        p.exit(2,f'Offline Anvil export: {exc}\n')
