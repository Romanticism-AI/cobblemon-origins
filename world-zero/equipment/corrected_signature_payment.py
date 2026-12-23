"""Corrected signature payment proof. Native material slots alone never become spendable credits.
Material providers must attach exact signature consumption; DROP provider independently signs
its exact settled source proof. No synthetic balance, previous-stage mailbox or caller boolean."""
from dataclasses import dataclass
from hmac import compare_digest,digest
import json
from corrected_owner_fence import canonical,need,sh,tick
from corrected_signature_journal import CorrectedSignatureJournal,parse_plan,RULES,h
from corrected_gear_admission import Signed
PAYMENT="origins/corrected-woodland-signature-payment/1"
CREDIT="origins/corrected-woodland-signature-credit/1"
MATERIAL="MATERIAL";DROP="DROP"
def independent(signature,*keys):
    forbidden=set(signature.common.keys.values())|{signature.common._coordinator,signature.gear.key,signature.key}
    need(all(type(k)is bytes and len(k)==32 and any(k) and k not in forbidden for k in keys) and len(set(keys))==len(keys),"independent signature credit/payment keys")
def charges(g,kind):
    need(kind in (MATERIAL,DROP),"exact credit provider kind")
    r=RULES[g.body["craft"]["recipe"]]
    return [dict(key=k,grade=q,units=n)for k,q,n in sorted(r.debits) if k.startswith("material/")== (kind==MATERIAL)]
def credit_payload(g,kind,source_sha):
    p=g.owner_plan;need(sh(source_sha),"exact durable signature credit evidence")
    return canonical(dict(schema=CREDIT,kind=kind,intent=p.intent,owner=p.owner,session=p.session,nonce=p.nonce,revision=p.revision,observed=p.observed,expires=min(p.expires,p.observed+40),sourceSha=source_sha,charges=charges(g,kind)))
def verify_credit(g,signed,key,kind,now):
    need(type(signed)is Signed and type(signed.raw)is bytes and 1<=len(signed.raw)<=4096 and type(signed.tag)is bytes and len(signed.tag)==32 and compare_digest(signed.tag,digest(key,(CREDIT+"\0"+kind+"\0").encode("ascii")+signed.raw,"sha256")),"unverified exact signature source credit")
    d=json.loads(signed.raw);need(type(d)is dict and sh(d.get("sourceSha")) and signed.raw==credit_payload(g,kind,d["sourceSha"]) and tick(now) and g.owner_plan.observed<=now<=min(g.owner_plan.expires,g.owner_plan.observed+40),"stale or changed signature credit")
    return h(signed.raw)
def pending(signature,g):
    signature.scope(g);row=signature.row(g);p=g.owner_plan;current=signature.common.outstanding(p.owner)
    need(row[5]=="reserved" and current is not None and current[0]==p and current[1]in ("reserved","started") and not signature.common.death_held(p.owner),"exact independently pending signature paid plan")
    return current

def sign_material_credit(signature,budget,commercial,raw,key,now):
    from corrected_starter_material_budget import MaterialBudget,PROTECTED
    from corrected_frostiron_paid import Journal as Commercial
    need(type(signature)is CorrectedSignatureJournal and type(budget)is MaterialBudget and budget.shared is signature.common and getattr(budget,"signature",None)is signature,"exact material provider with signature consumption attached")
    independent(signature,key);g=parse_plan(raw);pending(signature,g);p=g.owner_plan
    need(tick(now) and p.observed<=now<=min(p.expires,p.observed+40),"expired material signature proof")
    def source():
        stock,evidence=budget.ledger(p.owner);need(sh(evidence),"exact material replay evidence")
        ingot=None
        for line in charges(g,MATERIAL):
            k=line["key"].removeprefix("material/");q=line["grade"];n=line["units"]
            if k=="frostiron_ingot":
                need(type(commercial)is Commercial and commercial.shared is signature.common and getattr(commercial,"signature",None)is signature and n==1,"independent normal-smelt Frostiron signature credit required")
                ingot=commercial.paid_ingot(p.owner,q);need(sh(ingot),"exact paid commercial Ingot proof")
            else:need(k in PROTECTED and stock.get((k,q),0)>=n,"insufficient independently earned exact grade signature material")
        return h(canonical(dict(material=evidence,commercialIngot=ingot,intent=p.intent,charges=charges(g,MATERIAL))))
    first=source();need(source()==first,"material source changed during signature evidence")
    payload=credit_payload(g,MATERIAL,first);return Signed(payload,digest(key,(CREDIT+"\0"+MATERIAL+"\0").encode("ascii")+payload,"sha256"))

def sign_payment(signature,workshop,raw,material,material_key,drop,drop_key,key,now):
    from corrected_workshop_paid import Journal as Workshop,json_plan
    from corrected_gear_profession_progress import CorrectedBasicGearContribution,PROFESSIONS
    need(type(signature)is CorrectedSignatureJournal and type(workshop)is Workshop and type(workshop.basic_bridge)is CorrectedBasicGearContribution and workshop.basic_bridge.journal is signature.gear and workshop.shared is signature.common,"independent exact signature Workshop rank/practice")
    independent(signature,material_key,drop_key,key);need(workshop._key not in (material_key,drop_key,key),"distinct Workshop and signature payment keys")
    g=parse_plan(raw);p=g.owner_plan;d=g.body["craft"];r=RULES[d["recipe"]]
    with signature.gear.txn():
        current=pending(signature,g);need(tick(now) and p.observed<=now<=min(p.expires,p.observed+40),"expired signature payment")
        m=verify_credit(g,material,material_key,MATERIAL,now);dr=verify_credit(g,drop,drop_key,DROP,now)
        def profession():
            xp,levels=workshop.levels(p.owner);i=PROFESSIONS.index(r.profession);rank=1 if levels[i]<4 else 2 if levels[i]<7 else 3;trace=[];practice=0
            for scope_bytes, in signature.common.db.execute("SELECT plan FROM owner_operation WHERE owner=? AND lane='WORKSHOP' AND state='settled' ORDER BY revision",(p.owner,)):
                plan=json_plan(scope_bytes);receipt=workshop.durable(plan);permit=signature.common.release_permit(plan);_,proposal,_,_=workshop._row(plan)
                need(permit is not None and permit.payload==canonical(dict(plan=plan.body(),phase="SETTLED",tick=receipt.settled_tick,receipt=receipt.receipt)),"unverified actual paid signature practice contribution")
                if proposal.recipe.realm==r.realm.lower() and proposal.recipe.profession=="art":practice+=1
                trace.append((plan.nonce,plan.revision,receipt.receipt,proposal.recipe.realm,proposal.recipe.profession))
            need(rank==d["rank"] and rank>=r.rank and practice==d["paidPractice"] and practice>=r.practice,"signature actual earned rank or local paid practice differs")
            return xp[i],levels[i],rank,practice,h(canonical(dict(owner=p.owner,realm=r.realm,profession=r.profession,trace=trace,practice=practice,basic=workshop.basic_bridge.calculate(p.owner).evidence_sha)))
        result=profession();need(signature.host.independently_authorized_signature_plan(g)is True and signature.host.independently_authorized_signature_plan(g)is True,"actual active affinity and paid signature scope no longer authorized")
        need(profession()==result and pending(signature,g)==current and verify_credit(g,material,material_key,MATERIAL,now)==m and verify_credit(g,drop,drop_key,DROP,now)==dr,"signature paid authority changed")
        xp,level,rank,practice,practice_sha=result
        payload=canonical(dict(schema=PAYMENT,intent=p.intent,owner=p.owner,session=p.session,nonce=p.nonce,revision=p.revision,observed=p.observed,expires=min(p.expires,p.observed+40),profileSha=d["profileSha"],profileRevision=d["profileRevision"],specimen=d["specimen"],professionXp=xp,professionLevel=level,rank=rank,paidPractice=practice,creditEvidenceSha=h(canonical(dict(material=m,drop=dr))),practiceEvidenceSha=practice_sha))
        return Signed(payload,digest(key,(PAYMENT+"\0").encode("ascii")+payload,"sha256"))
