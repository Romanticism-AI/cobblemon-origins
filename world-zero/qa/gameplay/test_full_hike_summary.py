"""Synthetic signed-scope structure tests; no invented native results here."""
from copy import deepcopy
import unittest

from full_hike_summary import EXPECTED, HOSTED, summarize, validate


def shape(realm):
    e=EXPECTED[realm]
    n=e['edges']
    def leg(jumps,border):
        return {'jumps':jumps,'walkedEdges':n,'walkedCells':n+1,
                'serverMarkers':sorted(set((*range(60,n,60),border-1,border,n)))}
    return {'schema':'origins/vanilla-bot-gameplay/1','sourceZipSha256':HOSTED,
            'scope':f'archive-walk-to-{realm}-home-only',
            'runtime':'vanilla-java-1.21.1','transport':'loopback-disposable-offline',
            'microsoftAuthenticated':False,'cobblemonLoaded':False,'passes':True,'cleanStop':True,
            'checks':{'archiveBorderHike':{'scope':f'Threshold Archive to {e["goal"]} and back',
                'realm':realm,'fullArchiveToSanctuaryVerified':True,'forcedCorrections':0,
                'setupTeleport':[-89.5,76,-100.5],'profileBefore':e['profile'][:],
                'profileAfter':e['profile'][:],'outward':leg(e['ups'],e['border']),
                'returned':leg(e['downs'],n-e['border']+1)}}}


class Summary(unittest.TestCase):
    def test_distinct_realms_only(self):
        entries={r:shape(r) for r in EXPECTED}
        result=summarize(entries)
        self.assertEqual(result['total_grounded_route_edges'],8984)
        self.assertFalse(result['authentic_microsoft_sessions_tested'])
        with self.assertRaisesRegex(ValueError,'Exactly one'):
            summarize({'zapdos':entries['zapdos']})
        entries['moltres']=entries['zapdos']
        with self.assertRaisesRegex(ValueError,'wrong exact source'):
            summarize(entries)

    def test_partial_or_wrong_environment_never_reads_as_complete(self):
        valid=shape('zapdos')
        for field,value in (('sourceZipSha256','0'*64),('scope','archive-walk-to-zapdos-border-only'),
                            ('microsoftAuthenticated',True),('passes',False),('cleanStop',False)):
            wrong=dict(valid,**{field:value})
            with self.assertRaises(ValueError, msg=field):validate('zapdos',wrong)

    def test_interval_cannot_omit_the_border_or_replace_profile(self):
        valid=shape('articuno')
        changed=deepcopy(valid)
        changed['checks']['archiveBorderHike']['returned']['serverMarkers'].remove(1281)
        with self.assertRaisesRegex(ValueError,'lacks exact ordered border'):
            validate('articuno',changed)
        changed=deepcopy(valid)
        changed['checks']['archiveBorderHike']['profileAfter'][4]=1
        with self.assertRaisesRegex(ValueError,'profile|record mismatch'):
            validate('articuno',changed)


if __name__=='__main__':
    unittest.main()
