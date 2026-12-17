import unittest
from cooperative_summary import decision


class Cases(unittest.TestCase):
    def setUp(self):
        self.pin='a'*64
        self.good=dict(schema='origins/vanilla-bot-gameplay/1',sourceZipSha256=self.pin,
                       scope='native-case',microsoftAuthenticated=False,cobblemonLoaded=False,
                       cleanStop=True,passes=True,checks={'case':{'witness':True}})

    def read(self,row):
        return decision(row,self.pin,'native-case','case')

    def test_no_receipt_is_unrun_not_success(self):
        self.assertEqual(self.read({}),'NO EJECUTADO')

    def test_requires_exact_source_scope_and_positive_case_receipt(self):
        self.assertEqual(self.read(self.good),'PASS')
        self.assertEqual(self.read(dict(self.good,scope='full-vanilla-core')),'RECIBO EXCLUIDO')
        self.assertEqual(self.read(dict(self.good,sourceZipSha256='b'*64)),'RECIBO EXCLUIDO')
        self.assertEqual(self.read(dict(self.good,checks={'other':{}})),'RECIBO INCOMPLETO')
        self.assertEqual(self.read(dict(self.good,checks={'case':{}})),'RECIBO INCOMPLETO')

    def test_named_case_demands_actual_grounded_edges(self):
        def evidence(n):
            return dict(walkedCells=n+1,walkedEdges=n,jumps=6,serverMarkers=[394])
        long=dict(fullArchiveToSanctuaryVerified=False,forcedCorrections=0,
                  profileBefore=[2,2,2,1,0],profileAfter=[2,2,2,1,0],
                  outward=evidence(394),returned=dict(evidence(394),jumps=7))
        good=dict(self.good,checks={'archiveBorderHike':long})
        self.assertEqual(decision(good,self.pin,'native-case','archiveBorderHike'),'PASS')
        bad=dict(self.good,checks={'archiveBorderHike':dict(long,returned=evidence(20))})
        self.assertEqual(decision(bad,self.pin,'native-case','archiveBorderHike'),'RESULTADO INSUFICIENTE')
        self.assertEqual(decision(dict(self.good,checks={'archiveBorderHike':{'status':True}}),
                                  self.pin,'native-case','archiveBorderHike'),'RESULTADO INSUFICIENTE')

    def test_actual_failure_does_not_hide_behind_closed_server(self):
        self.assertEqual(self.read(dict(self.good,cleanStop=True,passes=False)),'FAIL')
