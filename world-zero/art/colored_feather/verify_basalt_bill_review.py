"""Independent selector and negative verification: positional argument is exact input directory."""
import sys
from extend_basalt_bill_review import SOURCE,SPECS,Path,prev,build,descriptor,hash_of,json,ZipFile,BytesIO

from copy import deepcopy
p=Path(sys.argv[1])
registry=(p/'Drop-Item-Registry-V2.json').read_bytes()
base=prev.build((p/'ORIGINS-Six-Signature-Drop-Art-Optional-Review.zip').read_bytes(),registry)
sources=json.loads(SOURCE.read_text())
raw=build(base,registry,sources)
assert raw==build(base,registry,sources)
def reject(fn):
    try: fn()
    except ValueError:return
    raise AssertionError('mutation accepted')
reject(lambda:build(base+b' ',registry,sources))
reject(lambda:build(base,registry+b' ',sources))
broken=deepcopy(sources); broken['drop_f001_basalt_knuckle']['rows'][0]='D'+'.'*15
reject(lambda:build(base,registry,broken))
for stem,(label,code,*_) in SPECS.items():
    for field in ['label','carrier','origin','reservedFallbackThreshold','prospectiveArtPath','nativeStackCandidate']:
        rows=json.loads(registry)['descriptors']
        row=next(x for x in rows if x['identity']=='origins:'+stem);row[field]='bad'
        reject(lambda:descriptor(rows,stem,label,code))
    rows=json.loads(registry)['descriptors']
    row=next(x for x in rows if x['identity']=='origins:'+stem);rows.append(row)
    reject(lambda:descriptor(rows,stem,label,code))
    rows=json.loads(registry)['descriptors']
    row=next(x for x in rows if x['identity']!='origins:'+stem);row['modelId']=code
    reject(lambda:descriptor(rows,stem,label,code))
with ZipFile(BytesIO(raw)) as z, ZipFile(BytesIO(base)) as prior:
    assert z.testzip() is None
    assert sorted(k for k in prior.namelist() if z.read(k)!=prior.read(k))==sorted((prev.VANILLA,'pack.mcmeta'))
    assert set(z.namelist())-set(prior.namelist()) == {
      'origins-basalt-bill-proposal.json', *[prev.ROOT+sub+stem+ext for stem in SPECS for sub,ext in [('textures/item/','.png'),('models/item/','.json')]]}
    before=json.loads(prior.read(prev.VANILLA))['overrides']; after=json.loads(z.read(prev.VANILLA))['overrides']
    # Offset sweeps prove exact integers and preserve the historical IDs even on this carrier.
    for v in range(429980,642090):
        wanted=next(('origins_drop:item/'+stem for stem,(_,code,*_) in SPECS.items() if v==code),None)
        assert prev.selected(after,v)==(wanted if wanted is not None else prev.selected(before,v))
    print(json.dumps({'sha256':hash_of(raw),'baseSha256':hash_of(base),'size':len(raw),'members':len(z.namelist()),
       'selectorSweep':642090-429980,'negatives':19,'manifest':json.loads(z.read('origins-basalt-bill-proposal.json'))}))
