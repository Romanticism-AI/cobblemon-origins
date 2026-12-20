package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF-only F001 Sturdy candidate. Private lethal pending loss replacement, not revival or invulnerability. */
final class GeodudeSturdy {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    private static final int MAX_EVENTS=65536;
    /** Minecraft native HP units, not integer hearts. */
    static final float ONE_HEART=2.0f;
    enum Affinity { ROCK, GROUND, OTHER }
    enum Damage { ORDINARY_CONTROLLED_PVE, UNAVOIDABLE, ENVIRONMENT, PLAYER, SCRIPTED, OTHER }
    enum State { OFF, INVALID, REPLAY, STALE, NO_EFFECT, SPENT, COOLDOWN, SAVED, REFUSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Guardian(UUID owner,Object session,Object profile,Object provisionalRole) {}
    record Encounter(UUID id,Object identity) {}
    record Hit(UUID id,Object action,UUID attackerId,Object attacker,Object victim,Encounter encounter,
               int tick,Damage kind,boolean hostile,boolean pending) {}
    /** The exact native tail evaluator, distinct from the hit source. HP loss excludes absorption/passives
     * already applied; no further armor, absorption, modifier, or totem step may re-interpret the result.
     */
    record Prediction(Object evaluator,Object action,Object victim,int observedTick,float nativeHealth,
                      float nativeMax,float effectiveHealthLoss,boolean finalMitigated,
                      boolean deathProtectionAlreadyPresent,boolean actorAlive) {}
    record Frame(Read root,Guardian guardian,Affinity affinity,UUID geodude,Object bond,Encounter encounter,Hit hit) {}
    record Plan(UUID owner,UUID encounterId,Hit hit,Prediction prediction,float allowedHealthLoss,float resultingHealth) {}
    /** Account cooldown is provisional, not a claim that an exact cooldown was approved. */
    record Rules(int candidateCooldownTicks) {
        boolean valid(){return candidateCooldownTicks>=1&&candidateCooldownTicks<=72_000;}
    }
    interface Host {
        Frame read(UUID owner,int tick);
        boolean provisionalGuardian(Guardian exact);
        Prediction predictFinalHealthLoss(Hit exact);
        /** Atomically replace this exact pending final health loss only once, comparing HP, status,
         * encounter and action snapshot; persist encounter-use fence if ever integrated beyond fixtures.
         * Does not call hurt(), heal(), resurrect, clear cooldowns, or modify all damage for a tick.
         */
        Commit commitExactOnce(Frame current,Plan loss);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> events=new HashSet<>(),spentEncounters=new HashSet<>();
    private long prior=-1;
    private int priorTick=-1,ready;
    private boolean stopped,busy;

    private GeodudeSturdy(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static GeodudeSturdy candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Rules rules,
                                      Host host,Path source)throws IOException {
        if(!on)return new GeodudeSturdy(null,null,null,null,null);
        if(roots==null||server==null||!real(owner)||rules==null||!rules.valid()||host==null||source==null)
            throw new IllegalArgumentException("missing F001 private scope");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F001");
        return new GeodudeSturdy(roots,server,owner,rules,host);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private static boolean sameEncounter(Encounter a,Encounter b){
        return a!=null&&b!=null&&real(a.id)&&a.id.equals(b.id)&&a.identity!=null&&a.identity==b.identity;
    }
    private boolean eligible(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())
            ||f.guardian==null||!owner.equals(f.guardian.owner)||f.guardian.session!=f.root.session()
            ||f.guardian.profile==null||f.guardian.provisionalRole==null||!host.provisionalGuardian(f.guardian)
            ||(f.affinity!=Affinity.ROCK&&f.affinity!=Affinity.GROUND)||!real(f.geodude)||f.bond==null
            ||!"cobblemon:geodude".equals(f.root.species()))return false;
        var h=f.hit;
        if(h==null||!real(h.id)||h.action==null||!real(h.attackerId)||h.attacker==null||h.attacker==f.root.player()
            ||h.attacker==f.root.pokemon()||h.attackerId.equals(owner)||h.attackerId.equals(f.geodude)
            ||h.victim!=f.root.player()||h.kind==null||!h.pending||h.tick!=tick||!sameEncounter(h.encounter,f.encounter))return false;
        var decision=roots.assess(null,tick,f.geodude,f.root,f.root);
        return decision.reason()==Reason.BASE_ELIGIBLE&&"F001".equals(decision.family());
    }
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.guardian.profile==b.guardian.profile
            &&a.guardian.provisionalRole==b.guardian.provisionalRole&&a.affinity==b.affinity&&a.geodude.equals(b.geodude)
            &&a.bond==b.bond&&sameEncounter(a.encounter,b.encounter)&&a.hit.equals(b.hit)
            &&a.hit.action==b.hit.action&&a.hit.attacker==b.hit.attacker&&a.hit.victim==b.hit.victim;
    }
    private static boolean valid(Prediction p,Hit h,int tick){
        return p!=null&&p.evaluator!=null&&p.evaluator!=h.action&&p.action==h.action&&p.victim==h.victim
            &&p.observedTick==tick&&Float.isFinite(p.nativeHealth)&&Float.isFinite(p.nativeMax)
            &&Float.isFinite(p.effectiveHealthLoss)&&p.nativeMax>=ONE_HEART&&p.nativeHealth>0&&p.nativeHealth<=p.nativeMax
            &&p.effectiveHealthLoss>=0&&p.finalMitigated&&p.actorAlive;
    }
    private static boolean samePrediction(Prediction a,Prediction b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.action==b.action&&a.victim==b.victim;
    }
    State intercept(long serial,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return State.OFF;
        if(tick<0||tick<priorTick||tick>Integer.MAX_VALUE-rules.candidateCooldownTicks)return State.INVALID;
        if(serial<0||serial<=prior)return State.REPLAY;
        prior=serial;priorTick=tick;busy=true;
        try{
            var a=host.read(owner,tick);
            if(!eligible(a,tick))return State.INVALID;
            if(events.contains(a.hit.id))return State.REPLAY;
            if(events.size()>=MAX_EVENTS){stopped=true;return State.OFF;}
            events.add(a.hit.id);
            if(a.hit.kind!=Damage.ORDINARY_CONTROLLED_PVE||!a.hit.hostile)return State.NO_EFFECT;
            var p=host.predictFinalHealthLoss(a.hit);
            var b=host.read(owner,tick);
            if(!eligible(b,tick)||!same(a,b))return State.STALE;
            var q=host.predictFinalHealthLoss(b.hit);
            if(stopped)return State.OFF;
            if(!valid(p,a.hit,tick)||!valid(q,b.hit,tick)||!samePrediction(p,q))return State.STALE;
            if(q.deathProtectionAlreadyPresent||q.nativeHealth<ONE_HEART||q.effectiveHealthLoss<q.nativeHealth)
                return State.NO_EFFECT;
            if(spentEncounters.contains(b.encounter.id))return State.SPENT;
            if(tick<ready)return State.COOLDOWN;
            float allowed=q.nativeHealth-ONE_HEART;
            if(q.nativeHealth-allowed!=ONE_HEART)return State.NO_EFFECT; // only promise an exact representable result
            var plan=new Plan(owner,b.encounter.id,b.hit,q,allowed,ONE_HEART);
            try{
                var status=host.commitExactOnce(b,plan);
                if(status==Commit.APPLIED){
                    spentEncounters.add(b.encounter.id);ready=tick+rules.candidateCooldownTicks;return State.SAVED;
                }
                if(status==Commit.REFUSED)return State.REFUSED;
            }catch(RuntimeException ambiguous){/* do not use another hit after uncertain mitigation */}
            stopped=true;
            return State.UNKNOWN;
        }catch(RuntimeException unavailable){return State.STALE;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
