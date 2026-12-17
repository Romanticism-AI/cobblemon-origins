import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'articuno'))
from stillwing_terrain import paths,read_voxels
from emberwell import generate,SPAWN

def test_emberwell():
    w=generate(); at=read_voxels(w); reached=paths(w,SPAWN)
    assert w['realms']['moltres']['anchor']==list(SPAWN)
    result={}
    for name,site in w['sites'].items():
        p=(site['x'],site['feet_y'],site['z'])
        result[name]=reached[p]
        assert SPAWN in paths(w,p)
    assert result['ashford_rise']>result['rain_cistern']
    for c in w['cameras']:assert tuple(c['feet']) in reached
    for x,y,z in reached:
        assert not ({at(x,y-1,z),at(x,y,z),at(x,y+1,z)} &
                    {'magma_block','lava','fire','soul_fire','water'})
    assert sum(row[x][2]==62 for row in w['terrain'] for x in range(42,49))>12
    print(result)

if __name__=='__main__':test_emberwell()
