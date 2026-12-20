from pathlib import Path
import sys
from guardian_neutral_baseline import neutral_stat, report


def check(catalog,jar,milestones):
    for inputs in [('other',10,5,0),('hp',0,5,0),('hp',50,5,32),('hp',50,0,0),('hp',True,5,0)]:
        try:neutral_stat(*inputs)
        except ValueError:pass
        else:raise AssertionError(inputs)
    # A complete authored report, not a cherry-picked species sample.
    expected={
        'moraine':(20,21,10,11,960,1080),
        'iceglass':(26,28,13,15,1560,1800),
        'whiteout':(31,34,28,31,1920,2160),
        'reedglass':(19,20,14,15,1080,1200),
        'fulgar':(22,24,12,14,2400,2640),
        'thunderhead':(36,39,19,22,2880,3240),
        'cinderline':(21,22,8,10,1320,1560),
        'blackglass':(30,33,9,11,2700,3150),
        'ashencrown':(34,37,13,16,3120,3480),
    }
    review=report(catalog,jar,milestones)
    assert not any(review[k] for k in ('activation','authorization','nativeBattleExecuted'))
    assert review['source']['defaultStatProviderClassSha256']=='544b394adfdb84eadfd4cf1e67f80808878d96db601f4c5f18c4d5d66df6770c'
    assert set(expected)=={r['dungeon'] for r in review['rows']} and len(review['rows'])==9
    for r in review['rows']:
        hp,sp,p=(r['neutralStats']['hp'],r['neutralStats']['speed'],r['topNeutralPressureTimesTwo'])
        assert (*hp.values(),*sp.values(),*p.values())==expected[r['dungeon']]
        assert r['minimumParticipants']==(2 if r['levelGate']==10 else 1)
        attacks=[m for m in r['moveLanes'] if not m.get('statusOnly')]
        assert ([m['move'] for m in attacks if m['target']=='allAdjacentFoes']
                ==(['powdersnow'] if r['dungeon'] in ('moraine','iceglass') else []))
        assert all(m['relevantStat']=={'Special':'special_attack','Physical':'attack'}[m['category']] for m in attacks)
    # Whiteout's speed floor exceeds both capstone peers' ceilings, while
    # its largest raw move lane is below either peer's lowest lane.
    assert expected['whiteout'][2] > max(expected[d][3] for d in ('thunderhead','ashencrown'))
    assert expected['whiteout'][5] < min(expected[d][4] for d in ('thunderhead','ashencrown'))
    print('Exact pinned nine neutral guard diagnostics and distinct capstone calibration flags pass; no battle run.')


if __name__=='__main__':
    check(*(Path(a) for a in sys.argv[1:]))
