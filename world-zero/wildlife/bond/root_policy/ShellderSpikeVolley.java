package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F021 fixed cadenced Spike Volley and Skill Link eligibility; not a projectile or armor writer. */
final class ShellderSpikeVolley {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=7,INTERVAL=3,COOLDOWN=100,LOCK_TICKS=16,LINK_CD=160;
    enum Step { AIM, IMPACT }
    enum Status { OFF, INVALID, STALE, REPLAY, NOT_READY, AIMING, SKIPPED, HIT, MISS, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    enum Tier { PRIMARY, FOLLOWUP, SKILL_LINK }
    record Target(UUID id,Object actor,Object room,Body body,V impact,boolean hostile,boolean alive) {}
    record Hunter(Read root,PlayerClass role,boolean water,UUID shellder,Object activeBond,Object profile,Object life,
                  Object room,V feet,V eye,boolean canCast,Target target) {}
    /** Trust only deliberate native lock evidence, never merely repeated positions or anti-lag fallback. */
    record Brace(Object evaluator,Object generation,Object actor,Object life,int since,int observed,boolean voluntary,
                 boolean stillLocked,boolean interrupted) {}
    record Trace(Object evaluator,Object caster,Object target,Object room,V from,V to,int tick,
                 boolean loaded,boolean visible,boolean firstHostile) {}
    record Pulse(UUID owner,long volley,int ordinal,int tick,Tier tier,Target target,boolean externalProcs) {}
    record Result(Status status,int ordinal,boolean fourthArmed) {}
    interface Host {
        Hunter current(UUID owner,int tick,Step step);
        Trace trace(Hunter exact,int tick);
        Brace movementBrace(Hunter exact,int tick);
        /** One audited native action or miss for this exact cast+ordinal. No independent procs for callbacks 2–4. */
        Commit emitOnce(Hunter exact,Pulse pulse);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Hunter aimed,anchored;
    private long sequence=-1,castId=-1;
    private int lastTick=-1,first,ordinal,ready,linkReady;
    private boolean fourth,busy,stopped;

    private ShellderSpikeVolley(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static ShellderSpikeVolley candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                           Path catalog)throws IOException {
        if(!on)return new ShellderSpikeVolley(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing F021 private scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F021");
        return new ShellderSpikeVolley(roots,server,owner,host);
    }
    private static boolean id(UUID v){return v!=null&&!v.equals(new UUID(0,0));}
    private boolean valid(Hunter h,int tick){
        if(h==null||h.root==null||h.root.server()!=server||!owner.equals(h.root.account())||h.role!=PlayerClass.HUNTER
            ||!h.water||!id(h.shellder)||h.activeBond==null||h.profile==null||h.life==null||h.room==null||!h.canCast
            ||h.feet==null||!h.feet.valid()||h.eye==null||!h.eye.valid()||h.feet.distance2(h.eye)>9
            ||!"cobblemon:shellder".equals(h.root.species()))return false;
        var t=h.target;
        if(t==null||!id(t.id)||t.actor==null||t.actor==h.root.player()||t.actor==h.root.pokemon()
            ||owner.equals(t.id)||h.shellder.equals(t.id)||t.room!=h.room||!t.hostile||!t.alive
            ||t.body==null||!t.body.includes(t.impact)||h.eye.distance2(t.impact)>196)return false;
        var root=roots.assess(h.role,tick,h.shellder,h.root,h.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F021".equals(root.family());
    }
    private static boolean scope(Hunter a,Hunter b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.shellder.equals(b.shellder)
            &&a.activeBond==b.activeBond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room
            &&a.target.id.equals(b.target.id)&&a.target.actor==b.target.actor;
    }
    private static boolean exact(Hunter a,Hunter b){
        return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet)&&a.eye.equals(b.eye)&&a.target.equals(b.target);
    }
    private static boolean trace(Trace t,Hunter h,int tick,boolean initial){
        return t!=null&&t.evaluator!=null&&t.caster==h.root.player()&&t.target==h.target.actor&&t.room==h.room
            &&h.eye.equals(t.from)&&h.target.impact.equals(t.to)&&t.tick==tick&&t.loaded&&t.visible&&(!initial||t.firstHostile);
    }
    private static boolean sameTrace(Trace a,Trace b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.caster==b.caster&&a.target==b.target&&a.room==b.room;
    }
    private static boolean braced(Brace b,Hunter a,int tick){
        return b!=null&&b.evaluator!=null&&b.generation!=null&&b.actor==a.root.player()&&b.life==a.life
            &&b.since>=0&&b.since<=tick-LOCK_TICKS&&b.observed==tick&&b.voluntary&&b.stillLocked&&!b.interrupted;
    }
    private static boolean sameBrace(Brace a,Brace b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.generation==b.generation&&a.actor==b.actor&&a.life==b.life;
    }
    private void clear(){aimed=null;anchored=null;ordinal=0;fourth=false;castId=-1;}
    private Result no(Status s){return new Result(s,-1,false);}
    private int limit(){return fourth?4:3;}
    private int due(){return first+ordinal*INTERVAL;}
    private void skipLate(int tick){
        while(aimed!=null&&ordinal<limit()&&tick>due())advance();
    }
    private void advance(){if(++ordinal>=limit())clear();}
    Result update(long event,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-LINK_CD||step==null)return no(Status.INVALID);
        if(event<0||event<=sequence)return no(Status.REPLAY);
        lastTick=tick;sequence=event;
        skipLate(tick);
        if(step==Step.AIM&&(aimed!=null||tick<ready))return no(Status.NOT_READY);
        if(step==Step.IMPACT&&(aimed==null||tick!=due()))return no(Status.NOT_READY);
        busy=true;
        try {
            var a=host.current(owner,tick,step);
            if(!valid(a,tick)||(aimed!=null&&!scope(aimed,a))
                ||(anchored!=null&&!anchored.feet.equals(a.feet))){clear();return no(Status.STALE);}
            var firstRay=host.trace(a,tick);
            boolean primary=step==Step.IMPACT&&ordinal==0;
            var ba=primary?host.movementBrace(a,tick):null;
            var b=host.current(owner,tick,step);
            if(!valid(b,tick)||!exact(a,b)){clear();return no(Status.STALE);}
            var second=host.trace(b,tick);
            var bb=primary?host.movementBrace(b,tick):null;
            if(stopped)return no(Status.OFF);
            if(step==Step.AIM){
                if(!trace(firstRay,a,tick,true)||!trace(second,b,tick,true)||!sameTrace(firstRay,second))return no(Status.STALE);
                aimed=b;castId=event;first=tick+CAST;ordinal=0;ready=first+COOLDOWN;
                return no(Status.AIMING);
            }
            int slot=ordinal;
            if(anchored==null)anchored=b;
            if(!trace(firstRay,a,tick,primary)||!trace(second,b,tick,primary)||!sameTrace(firstRay,second)){
                advance();return new Result(Status.SKIPPED,slot,fourth);
            }
            var tier=slot==0?Tier.PRIMARY:slot==3?Tier.SKILL_LINK:Tier.FOLLOWUP;
            try{
                var c=host.emitOnce(b,new Pulse(owner,castId,slot,tick,tier,b.target,primary));
                if(c==Commit.HIT||c==Commit.MISS||c==Commit.REFUSED){
                    if(c==Commit.HIT&&primary&&tick>=linkReady&&braced(ba,a,tick)&&braced(bb,b,tick)
                        &&sameBrace(ba,bb)&&bb.evaluator!=second.evaluator){
                        fourth=true;linkReady=tick+LINK_CD;
                    }
                    boolean kept=fourth;
                    advance();
                    return new Result(c==Commit.HIT?Status.HIT:c==Commit.MISS?Status.MISS:Status.SKIPPED,slot,kept);
                }
            }catch(RuntimeException ambiguous){/* Do not issue further pulses after an ambiguous prior mutation. */}
            clear();stopped=true;
            return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return no(Status.STALE);}
        finally{busy=false;}
    }
    /** Native host may cancel remaining pulses after a clean failed/foreign target receipt; never reset cooldown. */
    void cancelPending(){if(Thread.currentThread()==worker&&!busy)clear();}
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
