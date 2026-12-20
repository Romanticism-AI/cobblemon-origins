"""Independent rebuild of the unbound editable model and inventory source."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from hashlib import sha256
import json, os, sys
from PIL import Image
HERE=Path(__file__).resolve().parent

def main():
    expected=json.loads((HERE/'Proof.json').read_text())
    env=dict(os.environ,PYTHONPATH=str(HERE.parent/'pursuit_horn'))
    with TemporaryDirectory() as d:
        out=[Path(d)/s for s in ('a','b')]
        for p in out:
            run([sys.executable,'-B',str(HERE/'export_rift_scepter_review.py'),
                 str(HERE/'rift_scepter_source.json'),str(p)],check=True,env=env)
        aa={str(p.relative_to(out[0])):sha256(p.read_bytes()).hexdigest() for p in out[0].rglob('*') if p.is_file()}
        bb={str(p.relative_to(out[1])):sha256(p.read_bytes()).hexdigest() for p in out[1].rglob('*') if p.is_file()}
        assert aa==bb
        receipt=json.loads((out[0]/'Proof.json').read_text())
        assert all(receipt[k]==expected[k] for k in receipt)
        assert not any(receipt[k] for k in ('mounted','gameIssued','nativeClientVerified','workingSpatialAnchorVerified'))
        models=[p for p in out[0].rglob('*.json') if 'models' in p.parts]
        assert len(models)==1
        model=json.loads(models[0].read_text())
        edit=json.loads(next(out[0].glob('*.bbmodel')).read_text())
        assert len(model['elements'])==len(edit['elements'])==30
        for v,b in zip(model['elements'],edit['elements']):
            for direction,face in v['faces'].items():
                assert face['uv']==[n/4 for n in b['faces'][direction]['uv']]
        imgs=[Image.open(p).convert('RGBA') for p in out[0].rglob('*.png')]
        spr=next(p for p in imgs if p.size==(32,32))
        assert sha256(spr.tobytes()).hexdigest()==expected['spriteRGBA']
        for scaled,sz in ((spr,32),(spr.resize((16,16),Image.Resampling.NEAREST),16)):
            remaining={(x,y) for x in range(sz) for y in range(sz) if scaled.getpixel((x,y))[3]}
            components=[]
            while remaining:
                stack=[remaining.pop()];n=0
                while stack:
                    x,y=stack.pop();n+=1
                    for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                        if q in remaining:
                            remaining.remove(q);stack.append(q)
                components.append(n)
            assert sorted(components,reverse=True)==expected['alphaComponent32' if sz==32 else 'alphaComponent16Nearest']
        assert not any('pack.mcmeta' in p or 'minecraft' in p for p in aa)
    print('Rift Scepter exact two rebuilds, 180 UVs, detached core at 16/32 and no mounted selector PASS')
if __name__=='__main__':main()
