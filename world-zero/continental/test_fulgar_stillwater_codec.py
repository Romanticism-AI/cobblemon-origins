"""Exact offline Mojang codec plus synthetic saved-chunk controls. No game."""
import argparse,zlib
from pathlib import Path
from zipfile import ZipFile
from fulgar_backwater_integrity_runner import compare_saved,native_identity,state_key,chunk_data
from fulgar_backwater_wet import field,compound,string
from galespine_lee_spall import records,payload

def region(raw,k):
    data=zlib.compress(raw)
    entry=(len(data)+1).to_bytes(4,'big')+b'\2'+data
    entry+=bytes(-len(entry)%4096)
    hdr=bytearray(8192)
    hdr[4*k:4*k+4]=b'\0\0\2'+bytes([len(entry)//4096])
    return bytes(hdr)+entry

def test(wet,dry,java,jar,scratch):
    k=533
    with ZipFile(wet) as z: chunks=records(z.read('region/r.3.1.mca'))
    with ZipFile(dry) as z: control=records(z.read('region/r.3.1.mca'))[599]
    chunk=chunks[k]
    source=chunks[599]
    raw=payload(chunk)
    original=field(8,'Name',string('minecraft:basalt'))+b'\0'
    assert raw.count(original)==1
    variants={}
    states={state_key(n) for p in (chunk,source,control) for s in chunk_data(p)['sections'] for n in s['block_states']['palette']}
    for axis in ('x','y'):
        expressed=original[:-1]+field(10,'Properties',compound([field(8,'axis',string(axis))]))+b'\0'
        variants[axis]=region(raw.replace(original,expressed),k)
        states.add(('minecraft:basalt',(('axis',axis),)))
    mapping=native_identity(states,java,jar,scratch)
    def codec(wanted):return {k:mapping[k] for k in wanted}
    assert compare_saved(region(raw,k),variants['y'],codec,{})==1
    failed={}
    try:compare_saved(region(raw,k),variants['x'],codec,failed)
    except ValueError:pass
    else:raise AssertionError('actual axis-x accepted')
    d=failed['firstDiscrepancy']
    assert d['xyz']==[1886,71,779] and d['expected'][1]==(('axis','y'),) and d['actual'][1]==(('axis','x'),),d
    assert not any(d[x] for x in ('expectedFluidTicks','actualFluidTicks','expectedBlockEntities','actualBlockEntities'))
    water_failure={}
    try:compare_saved(region(payload(source),599),region(payload(control),599),codec,water_failure)
    except ValueError:pass
    else:raise AssertionError('missing exact signed water accepted')
    m=water_failure['firstDiscrepancy']
    assert m['expected']==('minecraft:water',(('level','0'),)) and m['actual']==('minecraft:air',()),m
    print(f'Official codec accepts omitted vs y; rejects axis-x at {d["xyz"]} and missing source water at {m["xyz"]}.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('wet','dry','java','jar','scratch'):p.add_argument(name,type=Path)
    a=p.parse_args();test(a.wet,a.dry,a.java,a.jar,a.scratch)
