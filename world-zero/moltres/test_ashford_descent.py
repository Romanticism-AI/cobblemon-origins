import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'articuno'))
from stillwing_terrain import paths, read_voxels
from emberwell import SPAWN,generate as original
from ashford_descent import generate

def test_descent():
    w=generate()
    assert w['terrain'][:131]==original()['terrain'][:131]
    assert len(w['terrain'])==256 and all(len(row)==140 for row in w['terrain'])
    assert w['realms']['moltres']['anchor']==list(SPAWN)
    outbound=paths(w,SPAWN)
    at=read_voxels(w)
    names=('ashford_rise','blackglass_cut','cinder_bench','rainwash_basin','ashford_exit')
    result={}
    for k in names:
        site=w['sites'][k];p=(site['x'],site['feet_y'],site['z'])
        result[k]=outbound[p]
        assert SPAWN in paths(w,p)
    assert result['cinder_bench']>result['ashford_rise']+60
    assert all(v['runtime']=='not_connected' for v in w['activation_plan'].values())
    assert not any(at(x,y-1,z) in ('lava','magma_block') for x,y,z in outbound)
    print(result)

if __name__=='__main__':test_descent()
