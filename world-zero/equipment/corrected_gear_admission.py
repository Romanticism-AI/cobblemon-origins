"""Durable corrected title admission signer. Native writer independently recomputes exact live
41-cell before/after, exact item fingerprint and owner fence before using this proof.
This signer neither claims nor changes a common owner operation.
"""
from dataclasses import dataclass
from hmac import digest
from hashlib import sha256
from corrected_owner_fence import canonical,need,tick
from corrected_gear_journal import parse_plan

SCHEMA="origins/corrected-woodland-gear-admission/1"
TITLE="CURRENT_TITLE"
RANK="EARNED_RANK"
def h(raw):return sha256(raw).hexdigest()
@dataclass(frozen=True)
class Signed:
    raw:bytes
    tag:bytes

def sign_current_title(journal,raw,key,now):
    """Exact same correction-stage title genesis and latest settled custody; no legacy migration."""
    g=parse_plan(raw);p=g.owner_plan
    need(type(key)is bytes and len(key)==32 and any(key) and key not in journal.common.keys.values() and key not in (journal.key,journal.common._coordinator),"independent corrected title admission key")
    need(p.lane=="GEAR" and tick(now) and p.observed<=now<=min(p.expires,p.observed+40),"expired corrected title admission scope")
    end=min(p.expires,p.observed+40);journal._scope(g)
    with journal.txn():
        row=journal._row(g);need(row[5]=="reserved","title admission requires pending local reservation")
        current=journal._open(g,("reserved","started"))
        title=journal._current_title(g);need(title is not None,"exact corrected title absent")
        genesis=journal.settled_receipt(title[-1]);need(genesis is not None,"settled native corrected title genesis absent")
        last=journal.db.execute("SELECT nonce,revision FROM corrected_gear_operation_v1 WHERE owner=? AND serial=? AND lane='GEAR' AND phase='committed' ORDER BY revision DESC LIMIT 1",(p.owner,g.serial)).fetchone()
        latest=journal.settled_receipt(last[0]) if last is not None else None
        move=g.body["move"]
        if latest is None:
            need(last is None and move["equip"] is True,"prior corrected title custody absent")
        else:
            prior=latest.plan.body["move"]
            need(latest.plan.owner_plan.revision==last[1]<p.revision and latest.plan.serial==g.serial and latest.plan.title_fingerprint==g.title_fingerprint and prior["epoch"]==move["epoch"] and prior["equip"] is not move["equip"] and (not prior["equip"] or prior["slot"]==move["slot"]),"stale or contradictory corrected title custody")
        source=h(canonical(dict(schema="origins/corrected-gear-title-admission-source/1",plan=p.intent,genesis=genesis.receipt_sha,lastMove=latest.receipt_sha if latest else "none",serial=g.serial,owner=p.owner,fingerprint=g.title_fingerprint,epoch=move["epoch"],loadedVisualProfile=g.body["loadedVisualProfile"])))
        body=dict(g.body["scope"],schema=SCHEMA,kind=TITLE,intent=p.intent,titleFingerprint=g.title_fingerprint,observed=p.observed,expires=end,sourceSha=source,instance=g.serial,epoch=move["epoch"],correctedTitleBound=True,legacyTitleAdmission=False)
        payload=canonical(body)
        need(journal.common.outstanding(p.owner)==current,"corrected common title state changed during signing")
        return Signed(payload,digest(key,(SCHEMA+"\0"+TITLE+"\0").encode("ascii")+payload,"sha256"))

def sign_earned_rank(journal,workshop,raw,key,now):
    """Combined settled Workshop + corrected basic-paid XP, not caller-supplied level or rank."""
    from corrected_workshop_paid import Journal as WorkshopJournal,json_plan
    from corrected_gear_profession_progress import CorrectedBasicGearContribution,PROFESSIONS
    g=parse_plan(raw);p=g.owner_plan
    need(type(workshop)is WorkshopJournal and type(workshop.basic_bridge)is CorrectedBasicGearContribution and workshop.basic_bridge.journal is journal and workshop.shared is journal.common,"independent exact corrected profession authority required")
    need(type(key)is bytes and len(key)==32 and any(key) and key not in journal.common.keys.values() and key not in (journal.key,journal.common._coordinator,workshop._key),"independent corrected rank admission key")
    need(p.lane=="GEAR_CRAFT" and tick(now) and p.observed<=now<=min(p.expires,p.observed+40),"expired corrected rank admission scope")
    end=min(p.expires,p.observed+40);journal._scope(g)
    with journal.txn():
        row=journal._row(g);need(row[5]=="reserved","rank admission requires pending local reservation")
        current=journal._open(g,("reserved","started"));journal._current_title(g)
        xp,levels=workshop.levels(p.owner);basic=workshop.basic_bridge.calculate(p.owner)
        d=g.body["craft"];i=PROFESSIONS.index(d["profession"]);rank=1 if levels[i]<4 else 2 if levels[i]<7 else 3
        need(d["rank"]==rank,"caller rank differs from exact combined earned profession")
        settled=[]
        for scope_bytes, in journal.common.db.execute("SELECT plan FROM owner_operation WHERE owner=? AND lane='WORKSHOP' AND state='settled' ORDER BY revision",(p.owner,)):
            plan=json_plan(scope_bytes);receipt=workshop.durable(plan);permit=journal.common.release_permit(plan)
            need(permit is not None and permit.payload==canonical(dict(plan=plan.body(),phase="SETTLED",tick=receipt.settled_tick,receipt=receipt.receipt)),"unverified exact Workshop contribution")
            settled.append((plan.nonce,plan.revision,receipt.receipt))
        source=h(canonical(dict(schema="origins/corrected-gear-rank-admission-source/1",plan=p.intent,owner=p.owner,workshop=settled,basic=basic.evidence_sha,xp=list(xp),levels=list(levels))))
        body=dict(g.body["scope"],schema=SCHEMA,kind=RANK,intent=p.intent,titleFingerprint=g.title_fingerprint,observed=p.observed,expires=end,sourceSha=source,profession=d["profession"],professionXp=xp[i],professionLevel=levels[i],rank=rank)
        payload=canonical(body)
        need(journal.common.outstanding(p.owner)==current and workshop.levels(p.owner)==(xp,levels) and workshop.basic_bridge.calculate(p.owner)==basic,"corrected profession state changed during signing")
        return Signed(payload,digest(key,(SCHEMA+"\0"+RANK+"\0").encode("ascii")+payload,"sha256"))

PREVIEW_RANK="PREVIEW_EARNED_RANK"
def sign_preview_earned_rank(journal,workshop,raw,key,now):
    """Distinct no-reservation preview: exact settled rank on next owner revision.
    This HMAC kind never substitutes for the reserved native writer's EARNED_RANK."""
    from corrected_workshop_paid import Journal as WorkshopJournal,json_plan
    from corrected_gear_profession_progress import CorrectedBasicGearContribution,PROFESSIONS
    g=parse_plan(raw);p=g.owner_plan
    need(type(workshop)is WorkshopJournal and type(workshop.basic_bridge)is CorrectedBasicGearContribution and workshop.basic_bridge.journal is journal and workshop.shared is journal.common,"independent exact corrected profession authority required")
    need(type(key)is bytes and len(key)==32 and any(key) and key not in journal.common.keys.values() and key not in (journal.key,journal.common._coordinator,workshop._key),"independent corrected rank preview key")
    need(p.lane=="GEAR_CRAFT" and tick(now) and now==p.observed and now<=p.expires,"expired corrected rank preview scope")
    journal._scope(g)
    def head():
        row=journal.common.db.execute("SELECT revision,tick FROM owner_head WHERE owner=?",(p.owner,)).fetchone()
        return row if row is not None else (0,0)
    with journal.txn():
        current=head();need(p.revision==current[0]+1 and now>=current[1] and journal.common.outstanding(p.owner)is None,"preview requires exact next released revision")
        journal._current_title(g);need(journal.db.execute("SELECT 1 FROM corrected_gear_operation_v1 WHERE nonce=?",(p.nonce,)).fetchone()is None,"preview nonce already used")
        xp,levels=workshop.levels(p.owner);basic=workshop.basic_bridge.calculate(p.owner)
        d=g.body["craft"];i=PROFESSIONS.index(d["profession"]);rank=1 if levels[i]<4 else 2 if levels[i]<7 else 3
        need(d["rank"]==rank,"preview rank differs from earned profession")
        settled=[]
        for scope_bytes, in journal.common.db.execute("SELECT plan FROM owner_operation WHERE owner=? AND lane='WORKSHOP' AND state='settled' ORDER BY revision",(p.owner,)):
            plan=json_plan(scope_bytes);receipt=workshop.durable(plan);permit=journal.common.release_permit(plan)
            need(permit is not None and permit.payload==canonical(dict(plan=plan.body(),phase="SETTLED",tick=receipt.settled_tick,receipt=receipt.receipt)),"unverified exact Workshop contribution")
            settled.append((plan.nonce,plan.revision,receipt.receipt))
        source=h(canonical(dict(schema="origins/corrected-gear-preview-rank-source/1",plan=p.intent,owner=p.owner,head=list(current),workshop=settled,basic=basic.evidence_sha,xp=list(xp),levels=list(levels))))
        body=dict(g.body["scope"],schema=SCHEMA,kind=PREVIEW_RANK,intent=p.intent,titleFingerprint=g.title_fingerprint,observed=now,expires=min(p.expires,now+5),sourceSha=source,profession=d["profession"],professionXp=xp[i],professionLevel=levels[i],rank=rank)
        payload=canonical(body)
        need(head()==current and journal.common.outstanding(p.owner)is None and workshop.levels(p.owner)==(xp,levels) and workshop.basic_bridge.calculate(p.owner)==basic,"corrected preview profession state changed")
        return Signed(payload,digest(key,(SCHEMA+"\0"+PREVIEW_RANK+"\0").encode("ascii")+payload,"sha256"))

PHYSICAL_DOMAIN="origins/corrected-woodland-physical-binding-status/1"
def sign_physical_status(journal,owner,session,serial,epoch,fingerprint,observed,key):
    """Independent current settled title/binding proof; native gate checks exact observed
    server-player session, actual stack fingerprint, tick and scope before allowing unbound sorting.
    A missing/outstanding/contradictory receipt never yields an unbound proof.
    """
    from corrected_owner_fence import uid,sh
    need(uid(owner) and uid(session) and uid(serial) and len({owner,session,serial})==3 and type(epoch)is int and epoch>=1 and tick(observed) and sh(fingerprint),"invalid physical corrected title status query")
    need(type(key)is bytes and len(key)==32 and any(key) and key not in journal.common.keys.values() and key not in (journal.key,journal.common._coordinator),"independent physical custody proof key")
    with journal.txn():
        need(journal.common.outstanding(owner)is None,"corrected owner operation currently held")
        title=journal.settled_title(serial);need(title is not None and title[0]==owner and title[2]==epoch and title[3]==fingerprint,"unknown corrected title genesis")
        genesis=journal.settled_receipt(title[-1]);need(genesis is not None,"missing independent settled native title")
        prior=journal.db.execute("SELECT nonce,revision FROM corrected_gear_operation_v1 WHERE owner=? AND serial=? AND lane='GEAR' AND phase='committed' ORDER BY revision DESC LIMIT 1",(owner,serial)).fetchone()
        latest=journal.settled_receipt(prior[0]) if prior else None
        need(prior is None or latest is not None and latest.plan.owner_plan.revision==prior[1],"unknown current corrected binding history")
        bound=journal.db.execute("SELECT owner,slot FROM corrected_gear_binding_v1 WHERE serial=?",(serial,)).fetchone()
        binding="NONE";equip="none"
        if bound is not None:
            need(bound[0]==owner and latest is not None and latest.plan.body["move"]["equip"] is True and latest.plan.body["move"]["slot"]==bound[1],"contradictory current corrected equipped title")
            want=journal.settled_binding(owner,bound[1]);need(want==(serial,epoch,fingerprint,latest.plan.owner_plan.nonce,latest.plan.owner_plan.revision),"current corrected binding not exactly settled")
            binding=bound[1];equip=latest.receipt_sha
        else:
            need(latest is None or latest.plan.body["move"]["equip"] is False,"missing active binding after settled corrected equip")
        p=genesis.plan.owner_plan
        body=dict(owner=owner,session=session,serial=serial,epoch=epoch,fingerprint=fingerprint,stage=p.stage,geometry=p.geometry,packset=p.packset,world=p.world,deployment=p.deployment,tick=observed,binding=binding,titleReceipt=genesis.receipt_sha,equipReceipt=equip)
        payload=canonical(body)
        need(journal.common.outstanding(owner)is None,"corrected owner operation changed during binding status read")
        return Signed(payload,digest(key,(PHYSICAL_DOMAIN+"\0").encode("ascii")+payload,"sha256"))
