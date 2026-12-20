package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF private Frillish Hex/own Abyssal Sting interaction; never a Guardian unlock or damage formula. */
final class FrillishHex {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    private static final int MAX_ACTIONS=65536;
    enum Affinity { WATER, GHOST, OTHER }
    enum Outcome { OFF, INVALID, REPLAY, STALE, BASE_ONLY, COOLDOWN, QUALIFIED, REFUSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Guardian(UUID account,Object session,Object roleGrant,Object profileRevision) {}
    enum Action { HEX, OTHER }
    enum Status { ABYSSAL_STING_POISON, OTHER_POISON }
    record Impact(UUID id,Object event,Action action,Object caster,Object target,UUID targetId,Object room,int tick,
                  boolean direct,boolean hostileLivingAtImpact) {}
    /** Immutable status at the impact phase, resolved separately from the hit evaluator. */
    record Poison(UUID statusId,Object evaluator,Object linkedImpact,Status kind,UUID sourceAccount,Object sourceBond,
                  Object target,UUID targetId,Object room,int observedTick,int since,int expires,boolean poisonedAtImpact) {}
    record Frame(Read root,Guardian guardian,Affinity affinity,UUID frillish,Object bond,Object room,
                 V eye,V contact,Body box,boolean loaded,boolean clearRay,Impact impact) {}
    record Interaction(UUID account,Impact impact,Poison qualifyingStatus) {}
    /** Fixtures only; neither a final range nor final cooldown is defined in approvedNotes. */
    record Rules(double range,int cooldownTicks) {
        boolean valid(){return Double.isFinite(range)&&range>=1&&range<=24&&cooldownTicks>=1&&cooldownTicks<=400;}
    }
    interface Host {
        Frame readImpact(UUID owner,int tick);
        boolean provisionalGuardian(Guardian exact);
        Poison independentPoisonAtImpact(Impact exact);
        /** Commit one synergy interaction for this pending native Hex, never a new hit or poison stack. */
        Commit settleOnce(Frame current,Interaction exact);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> decisions=new HashSet<>();
    private int tickBefore=-1,readyAt;
    private long sequence=-1;
    private boolean stopped,busy;

    private FrillishHex(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static FrillishHex candidateOnly(boolean active,RootBondPolicy roots,Object server,UUID owner,Rules rules,
                                    Host host,Path source)throws IOException{
        if(!active)return new FrillishHex(null,null,null,null,null);
        if(roots==null||server==null||!real(owner)||rules==null||!rules.valid()||host==null||source==null)
            throw new IllegalArgumentException("private reviewed F012 scope required");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F012");
        return new FrillishHex(roots,server,owner,rules,host);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean eligible(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())
            ||f.guardian==null||!owner.equals(f.guardian.account)||f.guardian.session!=f.root.session()
            ||f.guardian.roleGrant==null||f.guardian.profileRevision==null||!host.provisionalGuardian(f.guardian)
            ||(f.affinity!=Affinity.WATER&&f.affinity!=Affinity.GHOST)||!real(f.frillish)||f.bond==null||f.room==null
            ||!"cobblemon:frillish".equals(f.root.species())||!f.loaded||!f.clearRay||f.eye==null||!f.eye.valid()
            ||f.box==null||!f.box.includes(f.contact)||f.eye.distance2(f.contact)>rules.range*rules.range)return false;
        var h=f.impact;
        if(h==null||!real(h.id)||h.event==null||h.action!=Action.HEX||h.caster!=f.root.player()||h.target==null
            ||h.target==h.caster||h.target==f.root.pokemon()||!real(h.targetId)||h.targetId.equals(owner)
            ||h.targetId.equals(f.frillish)||h.room!=f.room||h.tick!=tick||!h.direct||!h.hostileLivingAtImpact)return false;
        var d=roots.assess(null,tick,f.frillish,f.root,f.root); // not a native class authorization
        return d.reason()==Reason.BASE_ELIGIBLE&&"F012".equals(d.family());
    }
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.guardian.roleGrant==b.guardian.roleGrant
            &&a.guardian.profileRevision==b.guardian.profileRevision&&a.affinity==b.affinity
            &&a.frillish.equals(b.frillish)&&a.bond==b.bond&&a.room==b.room&&a.eye.equals(b.eye)
            &&a.contact.equals(b.contact)&&a.box.equals(b.box)&&a.impact.equals(b.impact)
            &&a.impact.event==b.impact.event&&a.impact.target==b.impact.target;
    }
    private static boolean sameStatus(Poison a,Poison b){
        return a==null||b==null?a==b:a.equals(b)&&a.evaluator==b.evaluator&&a.linkedImpact==b.linkedImpact
            &&a.sourceBond==b.sourceBond&&a.target==b.target&&a.room==b.room;
    }
    private boolean qualifies(Frame f,Poison p,int tick){
        var h=f.impact;
        return p!=null&&real(p.statusId)&&p.evaluator!=null&&p.evaluator!=h.event&&p.linkedImpact==h.event
            &&p.kind==Status.ABYSSAL_STING_POISON&&owner.equals(p.sourceAccount)&&p.sourceBond==f.bond
            &&p.target==h.target&&h.targetId.equals(p.targetId)&&p.room==h.room&&p.observedTick==tick
            &&p.since>=0&&p.since<=tick&&tick<p.expires&&p.poisonedAtImpact;
    }
    Outcome resolve(long serial,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return Outcome.OFF;
        if(tick<0||tick<tickBefore||tick>Integer.MAX_VALUE-rules.cooldownTicks)return Outcome.INVALID;
        if(serial<0||serial<=sequence)return Outcome.REPLAY;
        sequence=serial;tickBefore=tick;busy=true;
        try{
            var a=host.readImpact(owner,tick);
            if(!eligible(a,tick))return Outcome.INVALID;
            if(decisions.contains(a.impact.id))return Outcome.REPLAY;
            if(decisions.size()>=MAX_ACTIONS){stopped=true;return Outcome.OFF;}
            // Every authenticated action has one terminal evaluation, including a stale or nonpoisoned result.
            decisions.add(a.impact.id);
            var p=host.independentPoisonAtImpact(a.impact);
            var b=host.readImpact(owner,tick);
            if(!eligible(b,tick)||!same(a,b))return Outcome.STALE;
            var q=host.independentPoisonAtImpact(b.impact);
            if(stopped)return Outcome.OFF;
            if(!sameStatus(p,q))return Outcome.STALE;
            if(!qualifies(b,q,tick))return Outcome.BASE_ONLY;
            if(tick<readyAt)return Outcome.COOLDOWN;
            try {
                var c=host.settleOnce(b,new Interaction(owner,b.impact,q));
                if(c==Commit.APPLIED){readyAt=tick+rules.cooldownTicks;return Outcome.QUALIFIED;}
                if(c==Commit.REFUSED)return Outcome.REFUSED;
            }catch(RuntimeException uncertain){/* A possibly applied interaction may never be replayed. */}
            stopped=true;
            return Outcome.UNKNOWN;
        }catch(RuntimeException unavailable){return Outcome.STALE;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
