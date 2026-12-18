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

    def test_wear_case_requires_an_actual_expired_frostpine_claim(self):
        frost = dict(fullInventory=dict(rejectedByServer=True, blockedTimber=0, nodeUnspent=True),
                     partialAndFullSlotDenialWear=0, paidWearPerSuccessfulTimber=3,
                     nativeLeaseExpiryWear=0, expiredClaimYield=0)
        fern = dict(abandonedReservations=5, abandonedAcceptedCuts=10, abandoningWorkerWearSpent=0,
                    successfulWorkerWearSpent=3, freshWorkerRealHits=3, exclusiveActualFiber=1,
                    actualExpiryTicks=[5,10,15,20,25], blockedSecondNoWear=True,
                    noExtensionFromBlockedHit=True, naturalExpiryNoExtraWear=True,
                    abandonedCutsAndQualityReset=True, actualDepletionAfterCompletion=True,
                    noClockInjection=True)
        row = dict(privateCandidate=True, offOnLoad=True, frostpine=frost, stormfern=fern)
        receipt = dict(self.good, checks={'deferredGatheringWear': row})
        self.assertEqual(decision(receipt,self.pin,'native-case','deferredGatheringWear'),'PASS')
        del frost['nativeLeaseExpiryWear']
        self.assertEqual(decision(receipt,self.pin,'native-case','deferredGatheringWear'),'RESULTADO INSUFICIENTE')

    def test_frostpine_requires_both_legs_no_setup_teleport_and_paid_resource(self):
        leg = dict(walkedCells=170, walkedEdges=169, serverMarkers=[62, 169])
        row = dict(noOperatorPlacement=True, setupTeleport=None, forcedCorrections=0,
                   profileBefore=[1, 1, 3, 1, 0], profileAfter=[1, 1, 3, 1, 0],
                   outlook=dict(positiveNativeHits=3, authenticTimber=1),
                   returnedWithAuthenticTimber=1, woodenAxeUsesRemaining=9,
                   outward=leg, returned=dict(leg))
        receipt = dict(self.good, checks={'frostpineForagingWalk':row})
        self.assertEqual(decision(receipt,self.pin,'native-case','frostpineForagingWalk'),'PASS')
        row['setupTeleport']=[1,2,3]
        self.assertEqual(decision(receipt,self.pin,'native-case','frostpineForagingWalk'),'RESULTADO INSUFICIENTE')
        row['setupTeleport']=None
        row['returned']['walkedEdges']=0
        self.assertEqual(decision(receipt,self.pin,'native-case','frostpineForagingWalk'),'RESULTADO INSUFICIENTE')

    def test_mixed_requires_both_realm_receipts(self):
        receipt = dict(self.good, checks={'zapdosMixedWorkshop': {'paidService': True}})
        self.assertEqual(decision(receipt,self.pin,'native-case','mixedWorkshop'),'RECIBO INCOMPLETO')
