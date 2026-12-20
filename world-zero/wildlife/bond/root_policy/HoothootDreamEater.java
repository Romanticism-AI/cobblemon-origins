package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.IdentityHashMap;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Affinity;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** F013 private sleep-dependent lifesteal settlement. No damage, sleep, group debuff or registration. */
final class HoothootDreamEater {
    private static final String STAGE_II="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    private static final int MAX_HP_MILLI=1_000_000, MAX_RECEIPTS=1024;
    enum Source { DREAM_EATER, DOT, OTHER }
    enum Target { CONTROLLED_PVE, PLAYER, UNCONTROLLED }
    enum Outcome { OFF, BUSY, INVALID, REPLAY, INELIGIBLE, STALE, NO_SLEEP, NO_EFFECTIVE_DAMAGE,
                   FULL_HEALTH, NO_CONVERSION, COOLDOWN, EXHAUSTED, REFUSED, HEALED }

    /** Rehearsal parameters only. F013 catalogue approval does not attest production coefficients. */
    record Rules(int lifestealBps,int cooldownTicks,double range) {
        boolean valid(){return lifestealBps>=1&&lifestealBps<=10_000&&cooldownTicks>=1&&cooldownTicks<=1200
            &&Double.isFinite(range)&&range>=1&&range<=24;}
    }
    /** Trusted engine pre/post health of just this action, not requested damage or absorb consumption. */
    record Hit(Object action,Object event,Object actor,Object target,UUID targetId,Object encounter,int tick,Source source,
               int hpBefore,int hpAfter,int engineEffectiveDamage) {
        boolean same(Hit o){return o!=null&&action==o.action&&event==o.event&&actor==o.actor&&target==o.target
            &&Objects.equals(targetId,o.targetId)&&encounter==o.encounter&&tick==o.tick&&source==o.source
            &&hpBefore==o.hpBefore&&hpAfter==o.hpAfter&&engineEffectiveDamage==o.engineEffectiveDamage;}
        int effective(){
            if(hpBefore<1||hpBefore>MAX_HP_MILLI||hpAfter<0||hpAfter>=hpBefore||engineEffectiveDamage!=hpBefore-hpAfter)return 0;
            return engineEffectiveDamage;
        }
    }
    /** Independently captured immediately before this exact impact; the hit may subsequently wake the target. */
    record SleepAtImpact(Object sleepInstance,Object witness,Object action,Object target,UUID targetId,Object encounter,
                         int sampledTick,int since,int expires,boolean actualSleep) {
        boolean matches(Hit h){
            return sleepInstance!=null&&witness!=null&&witness!=h.event&&witness!=h.action&&actualSleep&&action==h.action&&target==h.target
                &&Objects.equals(targetId,h.targetId)&&encounter==h.encounter&&sampledTick==h.tick
                &&since>=0&&since<=sampledTick&&sampledTick<expires;
        }
        boolean same(SleepAtImpact o){
            return o!=null&&sleepInstance==o.sleepInstance&&witness==o.witness&&action==o.action&&target==o.target
                &&Objects.equals(targetId,o.targetId)&&encounter==o.encounter&&sampledTick==o.sampledTick
                &&since==o.since&&expires==o.expires&&actualSleep==o.actualSleep;
        }
    }
    record Witness(Read root,PlayerClass role,Affinity affinity,Object boundBond,UUID specimen,
                   Object encounter,Object hostile,UUID hostileId,Target targetKind,
                   V eye,V contact,Body body,boolean loaded,boolean visible,int health,int maxHealth,
                   Hit hit,SleepAtImpact sleep) {
        boolean same(Witness o){
            return o!=null&&root.same(o.root)&&role==o.role&&affinity==o.affinity&&boundBond==o.boundBond
                &&Objects.equals(specimen,o.specimen)&&encounter==o.encounter&&hostile==o.hostile
                &&Objects.equals(hostileId,o.hostileId)&&targetKind==o.targetKind&&Objects.equals(eye,o.eye)
                &&Objects.equals(contact,o.contact)&&Objects.equals(body,o.body)&&loaded==o.loaded&&visible==o.visible
                &&health==o.health&&maxHealth==o.maxHealth&&hit.same(o.hit)
                &&(sleep==null?o.sleep==null:sleep.same(o.sleep));
        }
    }
    interface Host {
        Witness current();
        /** Atomically recheck the exact wearer and current missing health, heal only expected.root.player().
         * Amount is pre-capped. A false result promises no mutation; an ambiguous sink permanently retires the lease.
         * Must not modify anyone else, status, damage, party vulnerability, inventory, XP or threat. */
        boolean healCaster(Witness expected,int amountMilli);
    }

    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final Rules rules;
    private final Thread thread=Thread.currentThread();
    private final IdentityHashMap<Object,Boolean> usedEvents=new IdentityHashMap<>();
    private final IdentityHashMap<Object,Boolean> usedActions=new IdentityHashMap<>();
    private boolean revoked,busy;
    private int lastTick=-1,readyAt;
    private long sequence=-1;

    private HoothootDreamEater(RootBondPolicy roots,Object server,UUID account,Rules rules){
        this.roots=roots;this.server=server;this.account=account;this.rules=rules;
    }
    static HoothootDreamEater candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account,Rules rule,
                                            Path stageII)throws IOException{
        if(!enabled)return new HoothootDreamEater(null,null,null,null);
        if(roots==null||server==null||!real(account)||rule==null||!rule.valid()||stageII==null)
            throw new IllegalArgumentException("exact F013 rehearsal scope required");
        if(!STAGE_II.equals(RootBondPolicy.digest(stageII)))throw new IOException("unreviewed F013 Stage II catalogue");
        return new HoothootDreamEater(roots,server,account,rule);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean eligible(Witness w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!account.equals(w.root.account())||w.role!=PlayerClass.HUNTER
            ||(w.affinity!=Affinity.NORMAL&&w.affinity!=Affinity.FLYING)||w.boundBond==null||!real(w.specimen)
            ||w.encounter==null||w.hostile==null||!real(w.hostileId)||w.targetKind!=Target.CONTROLLED_PVE||w.hostile==w.root.player()
            ||w.hostile==w.root.pokemon()||w.hostileId.equals(account)||w.hostileId.equals(w.specimen)||!w.loaded||!w.visible
            ||w.eye==null||!w.eye.valid()||w.body==null||!w.body.includes(w.contact)
            ||w.eye.distance2(w.contact)>rules.range*rules.range
            ||w.health<1||w.maxHealth<w.health||w.maxHealth>MAX_HP_MILLI)return false;
        var h=w.hit;
        if(h==null||h.action==null||h.event==null||h.actor!=w.root.player()||h.target!=w.hostile
            ||!w.hostileId.equals(h.targetId)||h.encounter!=w.encounter||h.tick!=tick||h.source!=Source.DREAM_EATER
            ||!"cobblemon:hoothoot".equals(w.root.species()))return false;
        var root=roots.assess(w.role,tick,w.specimen,w.root,w.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F013".equals(root.family());
    }
    Outcome settle(long id,int tick,Host host){
        if(revoked||roots==null||Thread.currentThread()!=thread)return Outcome.OFF;
        if(busy)return Outcome.BUSY;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-rules.cooldownTicks||host==null)return Outcome.INVALID;
        if(id<0||id<=sequence)return Outcome.REPLAY;
        sequence=id;lastTick=tick;
        busy=true;
        try {
            var a=host.current();
            if(!eligible(a,tick))return Outcome.INELIGIBLE;
            var h=a.hit;
            if(usedEvents.containsKey(h.event)||usedActions.containsKey(h.action))return Outcome.REPLAY;
            var b=host.current();
            if(!eligible(b,tick)||!a.same(b))return Outcome.STALE;
            if(usedEvents.size()>=MAX_RECEIPTS)return Outcome.EXHAUSTED;
            // Even a zero-heal adjudication is final for this exact authenticated action.
            usedEvents.put(h.event,Boolean.TRUE);usedActions.put(h.action,Boolean.TRUE);
            if(b.sleep==null||!b.sleep.matches(h))return Outcome.NO_SLEEP;
            int actual=h.effective();
            if(actual==0)return Outcome.NO_EFFECTIVE_DAMAGE;
            if(b.health==b.maxHealth)return Outcome.FULL_HEALTH;
            if(tick<readyAt)return Outcome.COOLDOWN;
            int heals=(int)Math.min(b.maxHealth-b.health,(long)actual*rules.lifestealBps/10_000);
            if(heals==0)return Outcome.NO_CONVERSION;
            if(revoked||!host.healCaster(b,heals))return Outcome.REFUSED;
            readyAt=tick+rules.cooldownTicks;
            return Outcome.HEALED;
        }catch(RuntimeException|LinkageError ambiguous){
            revoked=true;return Outcome.OFF;
        }finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==thread)revoked=true;}
}
