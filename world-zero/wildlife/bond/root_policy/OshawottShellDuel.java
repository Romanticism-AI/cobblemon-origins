package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;

/** OFF-only F016 Shell Guard/Riposte. No Resistance, threat, invulnerability, or native effect hooks. */
final class OshawottShellDuel {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int GUARD_TICKS=16, GUARD_CD=280, TOKEN_TICKS=40, RIPOSTE_CD=140, GUARD_PERCENT=40;
    private static final double GUARD_CONE=Math.cos(Math.toRadians(55)), RIPOSTE_CONE=Math.cos(Math.toRadians(35));
    enum Phase { ARM, PARRY, RIPOSTE }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, ARMED, NO_GUARD, NO_EFFECT, PARRIED, RIPOSTE, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    enum Tier { BASIC, EMPOWERED }
    record Event(UUID id,Object action,Object actor,Object victim,UUID rivalId,Object rival,Object room,int tick,
                 boolean pending,boolean directControlledPve,boolean scripted,boolean periodic,int finalDamageUnits) {}
    record Duel(Read root,PlayerClass role,boolean water,UUID oshawott,Object bond,Object life,Object room,Object profile,
                V feet,V eye,double forwardX,double forwardZ,V rivalFeet,Body rivalBox,Event event) {}
    record Contact(Object evaluator,Object action,Object rival,Object room,int tick,V touch,boolean loaded,
                   boolean unobstructed,boolean approvedEventGeometry) {}
    record Parry(UUID owner,Event event,Contact sight,int reduction,int remainder) {}
    record Riposte(UUID owner,Event event,Contact sight,Tier tier) {}
    record Result(State state,int guardUntil,int tokenUntil,Tier tier) {}
    interface Host {
        Duel current(UUID owner,int tick,Phase phase);
        Contact trace(Duel exact,int tick,Phase phase);
        /** Atomic, only this pending ordinary hit after all prior reduction, not subsequent hits. */
        Commit parryOnce(Duel exact,Parry delta);
        /** Atomic tier classification for this pending attack; no extra attack/coefficients are supplied here. */
        Commit classifyRiposteOnce(Duel exact,Riposte mark);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> events=new HashSet<>();
    private Duel guard,token;
    private int guardUntil,tokenUntil,nextGuard,nextRiposte,lastTick=-1;
    private long serial=-1;
    private boolean busy,stopped;

    private OshawottShellDuel(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static OshawottShellDuel candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                         Path catalog)throws IOException {
        if(!on)return new OshawottShellDuel(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F016 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F016");
        return new OshawottShellDuel(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean trusted(Duel d,int tick){
        if(d==null||d.root==null||d.root.server()!=server||!owner.equals(d.root.account())||d.role!=PlayerClass.WARRIOR
            ||!d.water||!id(d.oshawott)||d.bond==null||d.life==null||d.room==null||d.profile==null
            ||d.feet==null||!d.feet.valid()||d.eye==null||!d.eye.valid()||d.feet.distance2(d.eye)>9
            ||!"cobblemon:oshawott".equals(d.root.species()))return false;
        var length=Math.hypot(d.forwardX,d.forwardZ);
        if(!Double.isFinite(length)||Math.abs(length-1)>1e-6)return false;
        var root=roots.assess(d.role,tick,d.oshawott,d.root,d.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F016".equals(root.family());
    }
    private static boolean scope(Duel a,Duel b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.oshawott.equals(b.oshawott)
            &&a.room==b.room&&a.life==b.life&&a.bond==b.bond&&a.profile==b.profile;
    }
    private static boolean same(Duel a,Duel b){
        if(!a.root.same(b.root)||!scope(a,b)||!a.feet.equals(b.feet)||!a.eye.equals(b.eye)
            ||a.forwardX!=b.forwardX||a.forwardZ!=b.forwardZ)return false;
        var x=a.event;var y=b.event;
        return x==null||y==null?x==y:x.equals(y)&&x.action==y.action&&x.actor==y.actor&&x.victim==y.victim&&x.rival==y.rival
            &&java.util.Objects.equals(a.rivalFeet,b.rivalFeet)&&java.util.Objects.equals(a.rivalBox,b.rivalBox);
    }
    private boolean allowed(Duel d,int tick,Phase phase){
        var e=d.event;
        if(e==null||!id(e.id)||e.action==null||!id(e.rivalId)||e.rival==null||owner.equals(e.rivalId)
            ||d.oshawott.equals(e.rivalId)||e.rival==d.root.player()||e.rival==d.root.pokemon()
            ||e.room!=d.room||e.tick!=tick||!e.pending||!e.directControlledPve||e.scripted||e.periodic
            ||d.rivalFeet==null||d.rivalBox==null||!d.rivalBox.includes(d.rivalFeet))return false;
        if(phase==Phase.PARRY)
            return e.actor==e.rival&&e.victim==d.root.player()&&e.finalDamageUnits>0;
        return e.actor==d.root.player()&&e.victim==e.rival&&e.finalDamageUnits==0;
    }
    private static boolean direction(Duel d,double threshold){
        double dx=d.rivalFeet.x()-d.feet.x(),dz=d.rivalFeet.z()-d.feet.z();
        double length=Math.hypot(dx,dz);
        return length>1e-6&&dx*d.forwardX+dz*d.forwardZ>=threshold*length;
    }
    private static boolean contact(Contact c,Duel d,int tick,Phase phase){
        return c!=null&&c.evaluator!=null&&c.evaluator!=d.event.action&&c.action==d.event.action
            &&c.rival==d.event.rival&&c.room==d.room&&c.tick==tick&&c.loaded&&c.unobstructed&&c.approvedEventGeometry
            &&d.rivalBox.includes(c.touch)&&(phase==Phase.PARRY||d.eye.distance2(c.touch)<=9);
    }
    private static boolean sameContact(Contact a,Contact b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.action==b.action&&a.rival==b.rival&&a.room==b.room;
    }
    private Result out(State s){return new Result(s,guard==null?-1:guardUntil,token==null?-1:tokenUntil,null);}
    private void clear(){guard=null;token=null;}
    Result dispatch(long id,int tick,Phase phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,-1,-1,null);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-GUARD_CD||phase==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;
        if(guard!=null&&tick>=guardUntil)guard=null;
        if(token!=null&&tick>=tokenUntil)token=null;
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(!trusted(a,tick)){clear();return out(State.INVALID);}
            if(guard!=null&&!scope(guard,a))guard=null;
            if(token!=null&&!scope(token,a))token=null;
            if(phase==Phase.ARM){
                if(tick<nextGuard||guard!=null)return out(State.NOT_READY);
                var b=host.current(owner,tick,phase);
                if(a.event!=null||!trusted(b,tick)||!same(a,b)){clear();return out(State.STALE);}
                if(stopped)return out(State.OFF);
                guard=b;guardUntil=tick+GUARD_TICKS;nextGuard=tick+GUARD_CD;
                return out(State.ARMED);
            }
            if(!allowed(a,tick,phase))return out(State.NO_EFFECT);
            if(events.contains(a.event.id))return out(State.REPLAY);
            if(events.size()>=65536){clear();stopped=true;return out(State.OFF);}
            events.add(a.event.id);
            if(phase==Phase.PARRY&&guard==null)return out(State.NO_GUARD);
            if(phase==Phase.RIPOSTE&&tick<nextRiposte)return out(State.NOT_READY);
            var first=host.trace(a,tick,phase);
            var b=host.current(owner,tick,phase);
            if(!trusted(b,tick)||!same(a,b)||!allowed(b,tick,phase)){clear();return out(State.STALE);}
            var second=host.trace(b,tick,phase);
            if(stopped)return out(State.OFF);
            if(!contact(first,a,tick,phase)||!contact(second,b,tick,phase)||!sameContact(first,second))return out(State.STALE);
            if(!direction(b,phase==Phase.PARRY?GUARD_CONE:RIPOSTE_CONE))return out(State.NO_EFFECT);
            try {
                if(phase==Phase.PARRY){
                    int loss=b.event.finalDamageUnits;
                    int reduction=(int)((long)loss*GUARD_PERCENT/100L);
                    var status=host.parryOnce(b,new Parry(owner,b.event,second,reduction,loss-reduction));
                    if(status==Commit.REFUSED)return out(State.NO_EFFECT);
                    if(status==Commit.APPLIED){
                        guard=null;token=b;tokenUntil=tick+TOKEN_TICKS;
                        return out(State.PARRIED);
                    }
                }else{
                    var tier=token==null?Tier.BASIC:Tier.EMPOWERED;
                    var status=host.classifyRiposteOnce(b,new Riposte(owner,b.event,second,tier));
                    if(status==Commit.REFUSED)return out(State.NO_EFFECT);
                    if(status==Commit.APPLIED){
                        if(tier==Tier.EMPOWERED)token=null;
                        nextRiposte=tick+RIPOSTE_CD;
                        return new Result(State.RIPOSTE,guard==null?-1:guardUntil,token==null?-1:tokenUntil,tier);
                    }
                }
            }catch(RuntimeException ambiguous){/* Do not repeat a possibly committed attack. */}
            clear();stopped=true;
            return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
