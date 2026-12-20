package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;

/** OFF-only F003 low-life qualification for a real Warrior attack. No speculative move names or buffs. */
final class MagikarpDesperateFighter {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF, INVALID, REPLAY, STALE, NORMAL, COOLDOWN, QUALIFIED, REFUSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    enum Source { WARRIOR_DIRECT, INDIRECT, OTHER }
    /** Fixture policy only; Stage II consensus does not define a threshold or repeat interval. */
    record Rules(int healthPermille,int cooldownTicks){
        boolean valid(){return healthPermille>0&&healthPermille<1000&&cooldownTicks>=1&&cooldownTicks<=400;}
    }
    record Strike(UUID id,Object nativeAction,Object warrior,Object target,UUID targetId,Object room,int tick,
                  Source source,boolean pending,boolean livingControlledHostile) {}
    /** Native current HP/max exclude absorption; independently sampled for exact action and life identity. */
    record Health(Object observer,Object action,Object actor,Object life,int tick,float hp,float max,boolean alive) {}
    record Frame(Read root,PlayerClass role,boolean waterAffinity,UUID magikarp,Object activeBond,Object profile,Object life,
                 Object room,Strike strike) {}
    record Risk(UUID warrior,Strike strike,Health health) {}
    interface Host {
        Frame current(UUID actor,int tick);
        Health nativeHealthAtAction(Strike exact);
        /** Atomically qualify this exact pending attack only, without a separate damage or heal event.
         * The reviewed damage formula and engine integration are intentionally absent.
         */
        Commit claimLowLifeAttackOnce(Frame current,Risk qualified);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> decided=new HashSet<>();
    private boolean busy,stopped;
    private int lastTick=-1,ready;
    private long sequence=-1;

    private MagikarpDesperateFighter(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static MagikarpDesperateFighter candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID owner,
                                                  Rules rules,Host host,Path catalog)throws IOException {
        if(!enabled)return new MagikarpDesperateFighter(null,null,null,null,null);
        if(roots==null||server==null||!id(owner)||rules==null||!rules.valid()||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F003 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F003");
        return new MagikarpDesperateFighter(roots,server,owner,rules,host);
    }
    private static boolean id(UUID v){return v!=null&&!v.equals(new UUID(0,0));}
    private boolean eligible(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())
            ||f.role!=PlayerClass.WARRIOR||!f.waterAffinity||!id(f.magikarp)||f.activeBond==null||f.profile==null
            ||f.life==null||f.room==null||!"cobblemon:magikarp".equals(f.root.species()))return false;
        var h=f.strike;
        if(h==null||!id(h.id)||h.nativeAction==null||h.warrior!=f.root.player()||h.target==null||!id(h.targetId)
            ||h.target==h.warrior||h.target==f.root.pokemon()||owner.equals(h.targetId)||f.magikarp.equals(h.targetId)
            ||h.room!=f.room||h.tick!=tick||h.source!=Source.WARRIOR_DIRECT||!h.pending||!h.livingControlledHostile)return false;
        var decision=roots.assess(f.role,tick,f.magikarp,f.root,f.root);
        return decision.reason()==Reason.BASE_ELIGIBLE&&"F003".equals(decision.family());
    }
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.role==b.role&&a.waterAffinity==b.waterAffinity&&a.magikarp.equals(b.magikarp)
            &&a.activeBond==b.activeBond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room
            &&a.strike.equals(b.strike)&&a.strike.nativeAction==b.strike.nativeAction&&a.strike.target==b.strike.target;
    }
    private static boolean health(Health h,Frame f,int tick){
        return h!=null&&h.observer!=null&&h.observer!=f.strike.nativeAction&&h.action==f.strike.nativeAction
            &&h.actor==f.root.player()&&h.life==f.life&&h.tick==tick&&h.alive&&Float.isFinite(h.hp)
            &&Float.isFinite(h.max)&&h.hp>0.0f&&h.max>=h.hp;
    }
    private static boolean exactHealth(Health a,Health b){
        return a.equals(b)&&a.observer==b.observer&&a.actor==b.actor&&a.action==b.action&&a.life==b.life;
    }
    State evaluate(long event,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return State.OFF;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-rules.cooldownTicks)return State.INVALID;
        if(event<0||event<=sequence)return State.REPLAY;
        sequence=event;lastTick=tick;busy=true;
        try{
            var a=host.current(owner,tick);
            if(!eligible(a,tick))return State.INVALID;
            if(decided.contains(a.strike.id))return State.REPLAY;
            if(decided.size()>=65536){stopped=true;return State.OFF;}
            decided.add(a.strike.id);
            var hp=host.nativeHealthAtAction(a.strike);
            var b=host.current(owner,tick);
            if(!eligible(b,tick)||!same(a,b))return State.STALE;
            var current=host.nativeHealthAtAction(b.strike);
            if(stopped)return State.OFF;
            if(!health(hp,a,tick)||!health(current,b,tick)||!exactHealth(hp,current))return State.STALE;
            if((double)current.hp*1000.0>(double)current.max*rules.healthPermille)return State.NORMAL;
            if(tick<ready)return State.COOLDOWN;
            try {
                var settled=host.claimLowLifeAttackOnce(b,new Risk(owner,b.strike,current));
                if(settled==Commit.APPLIED){ready=tick+rules.cooldownTicks;return State.QUALIFIED;}
                if(settled==Commit.REFUSED)return State.REFUSED;
            }catch(RuntimeException uncertain){/* Never grant after ambiguous mutation. */}
            stopped=true;
            return State.UNKNOWN;
        }catch(RuntimeException unavailable){return State.STALE;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
