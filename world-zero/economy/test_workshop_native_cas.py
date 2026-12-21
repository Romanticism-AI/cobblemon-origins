"""Exact actual workshop source/debit fixtures and durable synthetic CAS restart proof."""
from dataclasses import replace,asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
import json,os,re,sys,unittest
from zipfile import ZipFile
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ("","economy","continental","platform","qa","zapdos")]
import workshop_native_cas as w
import workshop_native_journal as j
from iceglass_commercial_miner import Order,Receipt,Profile,Tool,PICK,MAX_USES,BENCH,Refused
from iceglass_slot_plan import MATERIAL_DIGESTS

U=lambda i:str(UUID(int=i));OWNER,WORLD,SESSION,SERIAL=map(U,(1,2,3,4));Z=w.Progress((0,)*3,(0,)*9,(0,)*3,())

def cell(book,key,q,count):return w.Cell(MATERIAL_DIGESTS[2+q] if key=='frostiron_ingot' else book.recipes[key,q].native_output_sha if (key,q) in book.recipes else w.digest(f'synthetic-native-{key}-{q}'),key,q,book.catalog[key,q],count)
def request(key,q,nonce=50,tick=30):return w.Request(U(nonce),OWNER,WORLD,SESSION,tick,key,q)
def snapshot(cells,progress=Z,rev=0,last=None):return w.Snapshot(OWNER,WORLD,SESSION,rev,last,0,tuple(cells),progress)
def credit(q,nonce=20,level=6):
    p=Profile(OWNER,SESSION,WORLD,10,BENCH,1,1,level,15,1,4,3,7,(7,7,7),True,True,True,True)
    t0=Tool(PICK,OWNER,SERIAL,1,2,423215,'minecraft:stone_pickaxe',MAX_USES,'inventory');t=replace(t0,uses=15,hand='mainhand');zero=(0,)*6
    a=Order(U(10),OWNER,SESSION,WORLD,10,7,'issue',SERIAL,0,zero,zero,0,MAX_USES,5,None);i=Receipt(a,1,zero,t0,5,True)
    before=tuple(2 if i==q-1 else 0 for i in range(6));after=tuple(1 if i==q+2 else 0 for i in range(6));b=Order(U(nonce),OWNER,SESSION,WORLD,20,7,'smelt',SERIAL,2,before,after,15,15,6,None);s=Receipt(b,3,after,t,6,True)
    return w.CommercialCredit(i,s,p,'a'*64,True)
def eligibility(book,r,s,c=None,**kwargs):
    recipe=book.recipes[r.recipe,r.grade];d=dict(request=r,before_sha=w.snapsha(s),check_sha=recipe.check_sha,court_sha=recipe.court_sha,output_descriptor_sha=w.digest(recipe.output_spec),output_native_unit_sha=recipe.native_output_sha,
        native_check_passed=True,authenticated=True,adventure=True,living=True,grounded=True,station_loaded=True,screen_empty=True,xp_gate=True,exclusive_owner_fence=True,other_transaction_pending=False,
        forge_qualified=r.recipe=='frostiron_brace',issued_herbal_tool=False,herbal_wear=0,ordinary_herbal_tool=False,issued_mining_tool=False,mining_wear=0,residual_fitting_eligible=False,credit=c)
    return w.Eligibility(**{**d,**kwargs})

class SyntheticFileHost:
    """Atomic local synthetic JSON replacement only; never a native game save."""
    def __init__(self,path,book,state,*,commercial=None):
        self.path=Path(path);self.book=book;self.commercial=commercial;self.mode=None;self.invocations=0
        if not self.path.exists():self.write({'snapshot':asdict(state),'marker':None})
    def write(self,d):
        raw=json.dumps(d,sort_keys=True,separators=(',',':')).encode();p=self.path.with_suffix('.tmp')
        with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        os.replace(p,self.path);fd=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    def snapshot(self,owner):return j.snapshot_doc(json.loads(self.path.read_bytes())['snapshot'])
    def fresh_enrollment_authorized(self,owner,snapshot):return owner==snapshot.owner
    def eligibility(self,req,before):return eligibility(self.book,req,before,self.commercial)
    def commit_once(self,p):
        self.invocations+=1;w.need(self.snapshot(p.request.owner)==p.before,'native CAS before-state mismatch')
        if self.mode=='before':raise RuntimeError('injected before durable replacement')
        self.write({'snapshot':asdict(p.after),'marker':{'request':asdict(p.request),'before_sha':p.before_sha,'after_sha':p.after_sha}})
        if self.mode=='after':raise RuntimeError('injected after durable replacement before ledger settlement')
    def saved_commit(self,req):
        raw=self.path.read_bytes();d=json.loads(raw);marker=d['marker']
        if marker is None or marker['request']!=asdict(req):return None
        return j.SavedCommit(req,marker['before_sha'],marker['after_sha'],j.snapshot_doc(d['snapshot']),w.h(raw),True,True,True)

class ActualOldCommands:
    """Execute real preflight/debit lines with bounded stock/failure facts."""
    def __init__(self,lines,stock,bad):self.lines=lines;self.stock=dict(stock);self.bad=bad;self.s={};self.output=False;self.debits=[]
    def run(self):
        for line in self.lines:
            if 'conservation/deliver/' in line:self.output=True;return
            if line.startswith('scoreboard players reset @s '):self.s[line.split()[-1]]=0;continue
            z=re.fullmatch(r'scoreboard players set @s (\w+) (\d+)',line)
            if z:self.s[z[1]]=int(z[2]);continue
            z=re.fullmatch(r'scoreboard players operation @s (\w+) ([+-]=) @s (\w+)',line)
            if z:self.s[z[1]]=self.s.get(z[1],0)+(1 if z[2]=='+=' else -1)*self.s.get(z[3],0);continue
            z=re.search(r'store result score @s (\w+) run clear @s (.+) (\d+)$',line)
            if z:
                if line.startswith('execute if score @s owrp_due') and self.s.get('owrp_due',0)<=0:continue
                obj,item,n=z[1],z[2],int(z[3]);stock=self.stock.get(item,0)
                paid=stock if n==0 else 0 if item in self.bad else min(n,stock)
                self.s[obj]=paid
                if n:self.stock[item]=stock-paid;self.debits.append((item,paid))
                continue
            z=re.match(r'execute unless score @s (\w+) matches (\d+)(\.\.)? run return',line)
            if z:
                actual=self.s.get(z[1],0);v=int(z[2]);valid=actual>=v if z[3] else actual==v
                if not valid:return
                continue
            if line.startswith(('execute unless entity','execute unless function','tellraw')):continue # actual native preflight assumed true for failure isolation
            if line.startswith('function '):continue
            raise AssertionError(line)

class Workshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        review=os.getenv('ORIGINS_WORKSHOP_CAS_REVIEW');graph=os.getenv('ORIGINS_WORKSHOP_GRAPH')
        if not review or not graph:raise unittest.SkipTest('exact Workshop review and graph required')
        raw=Path(review).read_bytes();w.need(w.h(raw)==w.REVIEW,'exact reviewed runtime required');z=w.read(raw,w.REVIEW);cls.workshop=z['REVIEW_ONLY/ORIGINS-Canonical-Workshops-OFF.zip'];cls.book=w.Book(Path(graph).read_bytes(),cls.workshop)

    def test_actual_old_multidebit_partial_failure_loses_first_ingredient(self):
        f=w.read(self.workshop,w.WORKSHOP)
        for key,q in (('frostiron_brace',1),('reedlock_poultice',2),('cistern_fitting',3)):
            r=self.book.recipes[key,q];rows=f[w.P+f'craft/{key}/{q}.mcfunction'].decode().splitlines();stock={s:0 for _,_,s in r.selectors};first,second=r.inputs
            a=next(s for material,g,s in r.selectors if material==first[0] and g==q);b=next(s for material,g,s in r.selectors if material==second[0] and g==q);stock[a]=first[1];stock[b]=second[1]
            fixture=ActualOldCommands(rows,stock,{s for material,g,s in r.selectors if material==second[0]});fixture.s[f'owrp_{w.REALMS.index(r.realm)+1}_{r.profession}']=10;fixture.run()
            self.assertEqual(fixture.stock[a],0);self.assertEqual(fixture.stock[b],second[1]);self.assertFalse(fixture.output)

    def test_exact_15_recipe_cost_grades_xp_and_full_capacity(self):
        for (key,q),r in self.book.recipes.items():
            with self.subTest(key=key,q=q):
                cells=[None]*41;i=0
                for material,n in r.inputs:cells[i]=cell(self.book,material,q,n+(1 if key=='blackglass_rivet' else 0));i+=1
                p=replace(Z,practice=tuple(3 for _ in range(9)));s=snapshot(cells,p);req=request(key,q);e=eligibility(self.book,req,s,credit(q) if key=='frostiron_brace' else None)
                plan=w.plan(self.book,req,s,e);self.assertEqual(sum(t[-1] for t in plan.debits),sum(n for _,n in r.inputs));self.assertEqual(plan.after.cells[plan.output_slot].key,key);self.assertEqual(plan.award,r.award+r.first)
                self.assertEqual(plan.after.revision,1);self.assertEqual(plan.after.last_nonce,req.nonce);self.assertEqual(plan.after.progress.first_paid,(r.code,))
                self.assertEqual(sum(plan.after.progress.practice),sum(p.practice)+1)
                full=replace(s,cells=tuple(c or w.Cell('f'*64,None,None,None,64) for c in cells));
                with self.assertRaises(Refused):w.plan(self.book,req,full,eligibility(self.book,req,full,credit(q) if key=='frostiron_brace' else None))

    def test_mixed_grade_least_first_and_actual_repair_reserve(self):
        cells=[None]*41;cells[5]=cell(self.book,'stormfern_fiber',2,1);cells[0]=cell(self.book,'stormfern_fiber',3,1);cells[1]=cell(self.book,'stormfern_fiber',1,9)
        p=replace(Z,practice=tuple(1 for _ in range(9)));s=snapshot(cells,p);r=request('stormfern_wrap',2);plan=w.plan(self.book,r,s,eligibility(self.book,r,s));self.assertEqual([x[2] for x in plan.debits],[2,3]);self.assertEqual(plan.after.cells[1],cells[1])
        cells=[None]*41;cells[0]=cell(self.book,'stormfern_wrap',1,1);cells[1]=cell(self.book,'stormfern_wrap',3,1);cells[2]=cell(self.book,'stormfern_fiber',1,1);s=snapshot(cells);r=request('reedlock_poultice',1)
        with self.assertRaises(Refused):w.plan(self.book,r,s,eligibility(self.book,r,s,issued_herbal_tool=True,herbal_wear=2,ordinary_herbal_tool=True))
        cells=[None]*41;cells[0]=cell(self.book,'blackglass_copper',3,2);s=snapshot(cells);r=request('blackglass_rivet',1)
        with self.assertRaises(Refused):w.plan(self.book,r,s,eligibility(self.book,r,s))

    def test_frostiron_issuer_exact_level_and_grade_no_training_conversion(self):
        cells=[None]*41;cells[0]=cell(self.book,'frostpine_timber',3,1);cells[1]=cell(self.book,'frostiron_ingot',3,1);s=snapshot(cells,replace(Z,practice=(3,)*9));r=request('frostiron_brace',3)
        with self.assertRaises(Refused):w.plan(self.book,r,s,eligibility(self.book,r,s))
        with self.assertRaises(Refused):w.plan(self.book,r,s,eligibility(self.book,r,s,credit(3,level=5)))
        with self.assertRaises(Refused):w.plan(self.book,r,s,eligibility(self.book,r,s,credit(2)))
        malformed=replace(s,cells=(cells[0],replace(cells[1],native_unit_sha='b'*64),*cells[2:]));
        with self.assertRaises(Refused):w.plan(self.book,r,malformed,eligibility(self.book,r,malformed,credit(3)))
        p=w.plan(self.book,r,s,eligibility(self.book,r,s,credit(3)));self.assertEqual(p.credit_nonce,credit(3).smelt.order.nonce)

    def fixture(self):
        cells=[None]*41;cells[0]=cell(self.book,'stormfern_fiber',1,4);return snapshot(cells)

    def test_restart_after_durable_whole_save_once_and_rollback_refusal(self):
        with TemporaryDirectory() as d:
            p=Path(d);db=p/'ledger.sqlite';host=SyntheticFileHost(p/'synthetic.json',self.book,self.fixture());old=host.path.read_bytes();J=j.Journal(db,WORLD,self.book,create=True);J.enroll_fresh(host,OWNER);r=request('stormfern_wrap',1);plan=J.prepare(host,r);host.mode='after'
            with self.assertRaises(RuntimeError):J.invoke(host,r)
            J.close();J=j.Journal(db,WORLD,self.book);host.mode=None;receipt=J.recover(host,r);self.assertEqual(receipt.after,plan.after);self.assertEqual(receipt.after.progress.xp[0],16);self.assertEqual(host.invocations,1);self.assertEqual(J.recover(host,r),receipt)
            with self.assertRaises(Refused):J.invoke(host,r)
            host.path.write_bytes(old)
            with self.assertRaises(Refused):J.prepare(host,request('stormfern_wrap',1,51))
            J.close()

    def test_started_before_write_unknown_holds_no_retry_or_reward(self):
        with TemporaryDirectory() as d:
            p=Path(d);host=SyntheticFileHost(p/'synthetic.json',self.book,self.fixture());before=host.path.read_bytes();J=j.Journal(p/'ledger.sqlite',WORLD,self.book,create=True);J.enroll_fresh(host,OWNER);r=request('stormfern_wrap',1);J.prepare(host,r);host.mode='before'
            with self.assertRaises(RuntimeError):J.invoke(host,r)
            J.close();J=j.Journal(p/'ledger.sqlite',WORLD,self.book);self.assertEqual(host.path.read_bytes(),before)
            with self.assertRaises(Refused):J.recover(host,r)
            with self.assertRaises(Refused):J.invoke(host,r)
            with self.assertRaises(Refused):J.prepare(host,request('stormfern_wrap',1,51))
            self.assertEqual(host.invocations,1);self.assertEqual(host.snapshot(OWNER).progress,Z);J.close()

    def test_exact_output_and_cap_shared_first_bonus(self):
        s=self.fixture();r=request('stormfern_wrap',1)
        with self.assertRaises(Refused):w.plan(self.book,r,s,eligibility(self.book,r,s,output_native_unit_sha='f'*64))
        p=replace(s.progress,first_paid=(20,),xp=(575,0,0));s=replace(s,progress=p)
        plan=w.plan(self.book,r,s,eligibility(self.book,r,s));self.assertEqual(plan.award,1);self.assertEqual(plan.after.progress.xp[0],576)
        p=replace(p,xp=(10,0,0),practice=(3,)*9);cells=list(s.cells);cells[0]=cell(self.book,'stormfern_fiber',3,4);s=replace(s,progress=p,cells=tuple(cells));r=request('stormfern_wrap',3)
        plan=w.plan(self.book,r,s,eligibility(self.book,r,s));self.assertEqual(plan.award,self.book.recipes['stormfern_wrap',3].award)

    def test_prepare_then_other_slot_change_refuses_write(self):
        with TemporaryDirectory() as d:
            p=Path(d);host=SyntheticFileHost(p/'synthetic.json',self.book,self.fixture());J=j.Journal(p/'ledger.sqlite',WORLD,self.book,create=True);J.enroll_fresh(host,OWNER);r=request('stormfern_wrap',1);J.prepare(host,r)
            changed=host.snapshot(OWNER);cells=list(changed.cells);cells[40]=w.Cell('f'*64,None,None,None,1);changed=replace(changed,cells=tuple(cells));host.write({'snapshot':asdict(changed),'marker':None})
            with self.assertRaises(Refused):J.invoke(host,r)
            self.assertEqual(host.snapshot(OWNER),changed)
            with self.assertRaises(Refused):J.recover(host,r)
            J.close()

    def test_one_commercial_credit_cannot_mint_two_braces(self):
        with TemporaryDirectory() as d:
            p=Path(d);cells=[None]*41;cells[0]=cell(self.book,'frostpine_timber',1,2);cells[1]=cell(self.book,'frostiron_ingot',1,2);host=SyntheticFileHost(p/'synthetic.json',self.book,snapshot(cells),commercial=credit(1));J=j.Journal(p/'ledger.sqlite',WORLD,self.book,create=True);J.enroll_fresh(host,OWNER)
            r=request('frostiron_brace',1);J.prepare(host,r);J.invoke(host,r)
            with self.assertRaises(Refused):J.prepare(host,request('frostiron_brace',1,51))
            self.assertEqual(host.invocations,1);J.close()

if __name__=='__main__':unittest.main()
