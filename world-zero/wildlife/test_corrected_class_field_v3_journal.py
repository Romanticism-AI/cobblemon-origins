"""Independent 6-site class V3 scope and actual shared SQLite regression."""
import tempfile,unittest
from pathlib import Path
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,PACKSET,POLICY as BASE,GEOMETRY as BASIS,PAIR,SOLO
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL as PA,ORDINARY,CAPTURE,POLICY,MODES,CLASS_FIELD_V3_SITES
from corrected_class_field_v3_journal import *
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sha(i):return f'{i:064x}'
class Tests(unittest.TestCase):
 def test_six_separate_sites_one_global_actor_and_generation(self):
  with tempfile.TemporaryDirectory() as directory:
   now=2**34;scope=dict(deployment=uid(9000),world=uid(9001),archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65',packset=PACKSET,policy=BASE,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
   keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))};auth,deploy_mac=wire(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in keys.items()},issued=now,expires=now+100000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=sha(1),rawWitnessRetentionSha=sha(2),puzzleInstallationSha=sha(3),nativeHostProofSha=sha(4)),key(99))
   appr,tag=wire(PA,dict(scope=scope,policySha=POLICY,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=now,expires=now+99999),key(70))
   j=SelectedJournal(Path(directory)/'global.sqlite',auth,deploy_mac,key(99),keys,now,explicit=True);p=CorrectedPhysicalModeFence(j,appr,tag,key(70),key(71),now,explicit=True)
   def make(slot,i,alias=False):
    n=100+i*10;nk={k:key(n+x+2) for x,k in enumerate(KEYS)}
    if alias:nk['prepared']=key(102)
    raw,mac=wire(APPROVAL,dict(scope=scope,mode=MODE,slot=slot,fieldPolicy=CLASS_FIELD_V3_SITES[slot][1],basePolicy=POLICY,baseApproval=p.approvalPin,review=REVIEW,baseCurve=BASE_CURVE,extensionKey=digest(key(n+1)),nativeKeys={k:digest(v) for k,v in nk.items()},issued=now,expires=now+99998),key(n))
    return Journal(p,slot,raw,mac,key(n),key(n+1),nk,now,explicit=True),nk
   slots=sorted(CLASS_FIELD_V3_SITES)
   first,native=make(slots[0],0)
   with self.assertRaises(ValueError):make(slots[1],1,alias=True)
   journals=[(first,native)]+[make(slot,i) for i,slot in enumerate(slots[1:],1)]
   self.assertEqual({(f.policy['site']['realm'],f.policy['site']['level']) for f,_ in journals},{(r,l) for r in ('Articuno','Zapdos','Moltres') for l in (1,3)})
   def prepared(f,i,actor=20,level=None):
    q=f.policy['site'];return dict(scope=scope,mode=MODE,policy=f.policySha,slot=f.slot,generation=1,encounterBoot=uid(900),actor=uid(actor),session=uid(21+i*10),lead=uid(22+i*10),entity=uid(23+i*10),pokemon=uid(24+i*10),species=q['species'],family=q['family'],level=q['level'],geometryWitness=q['cellWitness'],characterLevel=q['level'] if level is None else level,classRole=2,regionalMilestoneLevel=0,profileSha=sha(41+i),authSha=sha(51+i),regionalSha=sha(61+i),observed=now,actualNativePrepared=True,inserted=False,uncatchable=True,stockBattleBlocked=True)
   def send(f,native,a):
    raw,mac=wire(PREPARED,a,native['prepared']);return f.prepare(raw,mac,now)
   a=send(first,native,prepared(first,0));self.assertEqual(a['phase'],'PREPARED')
   with self.assertRaises(ValueError):send(journals[1][0],journals[1][1],prepared(journals[1][0],1))
   for i,(f,n) in enumerate(journals[1:],1):
    wrong=prepared(f,i,actor=200+i,level=0)
    with self.assertRaises(ValueError):send(f,n,wrong)
    v=send(f,n,prepared(f,i,actor=200+i));self.assertEqual(v['phase'],'PREPARED')
   with j.txn():
    self.assertEqual(len(p.active_refs_locked()),18)
    for f,n in journals:
     self.assertEqual(p.latest_locked(f.slot)['mode'],MODE)
     self.assertEqual(p.latest_locked(f.slot)['generation'],1)
   for i,(f,n) in enumerate(journals):
    with self.assertRaises(ValueError),j.txn():p.reserve_locked(ORDINARY,f.slot,2,uid(700+i*2),uid(701+i*2),sha(77),now+1)
    with j.txn():v=f._row(1)
    f.schedule(1,now+1,now+3)
    d=f._doc(v);b=dict(**d,preparedSha=v['preparedSha'],inserted=now+3,observed=now+4,fieldHpBits=bits(7),fieldMaxHpBits=bits(7),absorptionBits=bits(0),pokemonHp=16,pokemonMax=16,actualNativeBound=True,actualEntityAssociation=True,uncatchable=True,stockBattleBlocked=True)
    raw,mac=wire(BOUND,b,n['bound']);v=f.bound(raw,mac,now+4)
    permit,tag=f.ticket(1,uid(500+i),now+5,now+20)
    b=1000+125*(v['characterLevel']-1);operand=bits(b/1000);operand-=int(fp(operand)>b/1000)
    h=dict(**d,action=uid(500+i),ticketSha=digest(permit),boundSha=v['boundSha'],fieldBeforeBits=bits(7),fieldAfterBits=bits(7-fp(operand)),fieldMaxHpBits=bits(7),absBeforeBits=bits(0),absAfterBits=bits(0),operandBits=operand,pokemonBefore=16,pokemonAfter=16,pokemonMax=16,accepted=True,observed=now+6,skill='INCISION',baseCurve=BASE_CURVE,baseMilliB=b,nominalMilliDamage=b,bonusPct=0,gearPowerBps=0,source='player_attack',actualNativeReadback=True,fieldOnly=True,battleHpProven=False,captureWeakeningProven=False,persistentPokemonHpProven=False)
    raw,mac=wire(HIT,h,n['hit']);self.assertEqual(f.hit(raw,mac,now+6)['phase'],'ACTIVE')
   j.close()
if __name__=='__main__':unittest.main()
