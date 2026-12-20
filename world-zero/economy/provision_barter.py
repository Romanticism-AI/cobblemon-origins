"""OFF exact provisions exchange at the Threshold. No new craft, stock, or native writer."""
from dataclasses import asdict, dataclass
from hashlib import sha256
from io import BytesIO
import json
from uuid import UUID
from zipfile import ZipFile

import private_barter as b
from private_barter_settlement import _BarterSettlement,Host,need,uuid
import rushwater_siltbud_cook as zap
import ember_scrape_sootcap_cook as moltres

SILT='c21750f8b1369ff62fb360a49b5982023c6e66e01fd618c6ddd09b3e88808aba'
SOOT='32c5fdc6cfa660bdfa5cd84c0b1f81c7e87123f021ad119fdd742a3167531255'
SCHEMA='origins/provision-barter-dry/1'
ZAP=b.Stock('minecraft:bread',0,'{origins_rushwater:{ration:1b,quality:2}}')
MOLTRES=b.Stock('minecraft:cookie',0,'{origins_ember_scrape:{crumble:1b,quality:3}}')
DIGESTS={
    2:'49c2fb7e0fbf82038a871a18ad45658f03c4aadb149d4f566e972e14937049eb',
    3:'82b63fc9bc53efbde361e319da13e9cec7e4c8352e3076d675b4b7d0fea53f04',
}
PROVISIONS={2:ZAP,3:MOLTRES}


def compact(v):
    return json.dumps(v,sort_keys=True,separators=(',',':')).encode()


@dataclass(frozen=True)
class Product:
    name:str
    nutrition:int
    saturation_tenths:int
    eat_ticks:int
    inputs:int
    proof:str


TERMS={
  2:Product('Rushwater Trail Ration Q2',3,6,32,2,DIGESTS[2]),
  3:Product('Cinder Cap Crumble Q3',3,14,48,3,DIGESTS[3]),
}
TERMS_SHA=sha256(compact({'route':'threshold_provisions_1_for_1','sources':[SILT,SOOT],
                         'offer':[asdict(TERMS[r]) for r in (2,3)],'gold':0})).hexdigest()


@dataclass(frozen=True)
class ProvisionApproval:
    actor:UUID
    account_session:UUID
    revision:int
    partner:UUID
    rendezvous:UUID
    nonce:UUID
    tick:int
    shown_terms_sha256:str


class ProvisionHost(Host):
    def approved_provision_terms(self,world:UUID,rendezvous:UUID,nonce:UUID)->tuple[ProvisionApproval,...]|None:
        """Independent authenticated acceptance of the exact offered terms and native inventories."""
        ...


def source(raw,pin,code,q,expected):
    need(type(raw) is bytes and sha256(raw).hexdigest()==pin,'exact approved-for-review Cook source required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(z.namelist())==len(set(z.namelist())),'ambiguous Cook source')
        member=z.read(code.B+f'cook/deliver/{q}.mcfunction').decode().splitlines()
        names=[k for k in z.namelist() if k.startswith('origins-') and k.endswith('-cook.json')]
        need(len(names)==1,'expected one exact Cook proof')
        proof=json.loads(z.read(names[0]))
    values=[ln.split(' with ',1)[1] for ln in member if 'run item replace entity' in ln]
    declared=f'nutrition:{expected.nutrition},saturation:{expected.saturation_tenths/10:.1f}f,can_always_eat:0b,eat_seconds:{expected.eat_ticks/20:.1f}f'
    need(len(values)==36 and set(values)=={code.food(q)+' 1'} and declared in values[0],
         'changed native provision payment output or terms')
    need(proof['cookCosts'][q-1]==expected.inputs and proof['active'] is False,
         'different paid ingredient demand or activated provider')


def quote(view,approvals,archive_job):
    """Exact given bilateral terms; cannot be used to mint or edit an inventory."""
    need(type(approvals) is tuple and len(approvals)==2,'two explicit provision acceptances required')
    need(tuple(a.observation.realm for a in view.people)==(2,3),'provision lane needs Zapdos and Moltres')
    need(tuple(a.observation.feet for a in view.people)==b.archive_feet(archive_job),'incorrect barter court')
    plans=[]
    for index,(actor,old_approval,shown) in enumerate(zip(view.people,view.approvals,approvals,strict=True)):
        p=actor.observation;other=view.people[1-index].observation
        cons=old_approval.consent
        need(type(shown) is ProvisionApproval and shown.actor==p.uuid and shown.partner==other.uuid
             and shown.account_session==actor.session and type(shown.revision) is int and shown.revision==actor.inventory_revision
             and shown.rendezvous==view.rendezvous and shown.nonce==view.nonce and shown.shown_terms_sha256==TERMS_SHA
             and type(shown.tick) is int and shown.tick==cons.tick and max(0,view.tick-b.LEASE)<=shown.tick<=view.tick
             and cons.actor==p.uuid and cons.partner==other.uuid
             and cons.session==view.rendezvous and cons.nonce==view.nonce, 'explicit provision terms were not accepted')
        need(uuid(p.uuid)!=uuid(other.uuid) and type(p.issuer_id) is int and p.issuer_id>0
             and all(f is True for f in (p.adventure,p.issued,p.paid_service,p.alive,p.overworld))
             and type(p.wear) is int and 3<=p.wear<=12,'eligible paid native profile and healthy tool required')
        goods,tool,reserve=(b.fiber,b.SHEARS,2) if p.realm==2 else (b.copper,b.PICK,3)
        cells=p.inventory
        need(any(c==b.Cell(tool,1) for c in cells),'exact ordinary tool required')
        exact={goods(k) for k in (1,2,3)}
        stock=sum(c.count for c in cells if c is not None and c.item in exact)
        need(stock>=reserve,'would leave less than the native repair-material reserve')
        empty=next((i for i,c in enumerate(cells) if c is None),None)
        need(empty is not None,'receiver needs an independent vacant normal slot')
        candidates=[i for i,c in enumerate(cells) if c is not None and c.item==PROVISIONS[p.realm]
                    and actor.unit_fingerprints[i]==DIGESTS[p.realm]]
        need(candidates,'exact native provision components required')
        slot=candidates[0];cell=cells[slot]
        remainder=asdict(b.Cell(cell.item,cell.count-1)) if cell.count>1 else None
        plans.append({'uuid':str(p.uuid),'offer':{'slot':slot,'before':asdict(cell),'after':remainder},
                      'receive':{'slot':empty,'before':None,'after':asdict(b.Cell(PROVISIONS[other.realm],1))},
                      'retained_repair_stock':stock})
    dry={'schema':SCHEMA,'plan':plans,'terms_sha256':TERMS_SHA,'nonce':view.nonce.hex,
         'rendezvous':view.rendezvous.hex,'world':view.world.hex,'observation_tick':view.tick,'authorized':False}
    return dry|{'dry_quote_sha256':sha256(compact(dry)).hexdigest()}


class _ProvisionBarterSettlement(_BarterSettlement):
    """Same world SQLite lock and exact commit boundary as the original raw-barter lane."""
    def __init__(self,path,world,archive_job,host:ProvisionHost,*,siltbud,sootcap,initialize_absent=False):
        source(siltbud,SILT,zap,2,TERMS[2])
        source(sootcap,SOOT,moltres,3,TERMS[3])
        super().__init__(path,world,archive_job,host,initialize_absent=initialize_absent)

    def _dry_quote(self,view,actors,consents):
        x=self.host.approved_provision_terms(self.world,view.rendezvous,view.nonce)
        result=quote(view,x,self.archive_job)
        need(self.host.approved_provision_terms(self.world,view.rendezvous,view.nonce)==x,
             'provision opt-in changed during validation')
        return result


def open_provision_barter(path):
    raise PermissionError('no reviewed authenticated native atomic market host is registered')
