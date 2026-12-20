from hashlib import sha256
import unittest
from compose_landscape_review import rewrite_ash,decoded
from galespine_lee_spall import write_region,chunk_key
from offline_anvil import chunk_nbt,SECTOR

class Combined(unittest.TestCase):
    def test_window_noop_exact_bytes_and_actual_change(self):
        x,y,z=-1600,75,700
        rx,rz=x//512,z//512
        cx,cz=x//16,z//16
        local={(x%16,y,z%16):'minecraft:terracotta',(x%16,y-1,z%16):'minecraft:stone'}
        raw=write_region(bytes(2*SECTOR),{},chunk_key(cx,cz),chunk_nbt(cx,cz,local))
        before={(x,y,z):'terracotta',(x,y-1,z):'stone'}
        unchanged,note=rewrite_ash(raw,rx,rz,before,before)
        self.assertEqual(unchanged,raw)
        self.assertEqual(note['changedVoxelPositions'],0)
        target=dict(before);target[x,y,z]='andesite';target[x+1,y,z]='tuff'
        out,note=rewrite_ash(raw,rx,rz,before,target)
        self.assertNotEqual(sha256(out).digest(),sha256(raw).digest())
        self.assertEqual(decoded(out,rx,rz)[1],target)
        self.assertEqual((note['changedVoxelPositions'],note['newColumns']),(2,1))
        bad=dict(before);bad[x,y,z]='calcite'
        with self.assertRaises(ValueError):rewrite_ash(raw,rx,rz,bad,target)

if __name__=='__main__':unittest.main()
