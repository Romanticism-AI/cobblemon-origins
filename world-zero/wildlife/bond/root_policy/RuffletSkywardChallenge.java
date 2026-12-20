package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F019 Skyward Challenge. Exact frontal proposal; no taunt or target/aggro/cast reset. */
final class RuffletSkywardChallenge {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int WINDUP=9,COOLDOWN=320;
    static final double RANGE=3.5,SHOVE=.8;
    private static final double FRONT=Math.cos(Math.toRadians(52));
    enum Affinity { NORMAL, FLYING, OTHER }
    enum Kind { NORMAL, ELITE, BOSS, PLAYER, ALLY, OTHER }
    enum Status { OFF, INVALID, STALE, REPLAY, NOT_READY, WINDUP, EMPTY, SETTLED, REFUSED, UNKNOWN }
    enum Phase { START, FINISH }
    enum Commit { APPLIED, REFUSED }
    record Fighter(Read root,PlayerClass role,Affinity affinity,UUID rufflet,Object activeBond,Object life,Object profile,
                   Object room,V feet,V eye,double forwardX,double forwardZ,boolean grounded,boolean allowed) {}
    record Rival(UUID id,Object actor,Object room,Kind kind,V feet,Body body,V contact,
                 boolean alive,boolean admittedPve,boolean loaded,boolean visible) {}
    record Wave(Fighter fighter,boolean completeObservedRegion,List<Rival> candidates) {}
    /** Evidence for exact full-body sweep and safe, supported floor at destination. */
    record Push(Object revision,Object actor,V from,V to,boolean loaded,boolean clear,boolean supported,boolean sameRoom) {}
    record Effect(Rival target,Push allowedPush) {}
    record Plan(UUID owner,int tick,long sequence,List<Effect> targets) {}
    record Result(Status status,int targets,int movedCandidates) {}
    interface Host {
        Wave read(UUID owner,int tick,Phase phase);
        Push inspectSafePush(Fighter exact,Rival target,V exactDestination,int tick);
        /** Atomic same encounter pilot settlement. May damage admitted targets according to separate reviewed
         * rules; recheck simultaneous body occupancy before any shove. Does not change enemy focus,
         * issue forced boss movement, taunt, or reset hostile actions.
         */
        Commit settleChallengeOnce(Wave exact,Plan bounded);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Fighter started;
    private int due,ready,lastTick=-1;
    private long sequence=-1;
    private boolean stopped,busy;
    private RuffletSkywardChallenge(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static RuffletSkywardChallenge candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,
                                                Host host,Path catalog)throws IOException {
        if(!on)return new RuffletSkywardChallenge(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F019 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F019");
        return new RuffletSkywardChallenge(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Fighter f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())||f.role!=PlayerClass.WARRIOR
            ||(f.affinity!=Affinity.NORMAL&&f.affinity!=Affinity.FLYING)||!id(f.rufflet)||f.activeBond==null||f.life==null
            ||f.profile==null||f.room==null||!f.grounded||!f.allowed||f.feet==null||!f.feet.valid()||f.eye==null||!f.eye.valid()
            ||f.feet.distance2(f.eye)>9||!"cobblemon:rufflet".equals(f.root.species()))return false;
        var facing=Math.hypot(f.forwardX,f.forwardZ);
        if(!Double.isFinite(facing)||Math.abs(facing-1)>1e-6)return false;
        var d=roots.assess(f.role,tick,f.rufflet,f.root,f.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F019".equals(d.family());
    }
    private static boolean scope(Fighter a,Fighter b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.rufflet.equals(b.rufflet)
            &&a.affinity==b.affinity&&a.activeBond==b.activeBond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean same(Fighter a,Fighter b){
        return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet)&&a.eye.equals(b.eye)
            &&a.forwardX==b.forwardX&&a.forwardZ==b.forwardZ;
    }
    private boolean eligible(Fighter f,Rival t){
        if(t==null||!id(t.id)||t.actor==null||t.actor==f.root.player()||t.actor==f.root.pokemon()
            ||owner.equals(t.id)||f.rufflet.equals(t.id)||t.room!=f.room||!t.alive||!t.admittedPve||!t.loaded||!t.visible
            ||(t.kind!=Kind.NORMAL&&t.kind!=Kind.ELITE&&t.kind!=Kind.BOSS)
            ||t.feet==null||t.body==null||!t.body.includes(t.feet)||!t.body.includes(t.contact)
            ||f.eye.distance2(t.contact)>RANGE*RANGE)return false;
        double dx=t.feet.x()-f.feet.x(),dz=t.feet.z()-f.feet.z(),length=Math.hypot(dx,dz);
        return length>1e-6&&dx*f.forwardX+dz*f.forwardZ>=FRONT*length;
    }
    private Push optional(Fighter f,Rival t,int tick){
        if(t.kind!=Kind.NORMAL)return null;
        double dx=t.feet.x()-f.feet.x(),dz=t.feet.z()-f.feet.z(),length=Math.hypot(dx,dz);
        var end=new V(t.feet.x()+SHOVE*dx/length,t.feet.y(),t.feet.z()+SHOVE*dz/length);
        if(!end.valid())return null;
        var p=host.inspectSafePush(f,t,end,tick);
        return p!=null&&p.revision!=null&&p.actor==t.actor&&t.feet.equals(p.from)&&end.equals(p.to)
            &&p.loaded&&p.clear&&p.supported&&p.sameRoom?p:null;
    }
    private static boolean sameRival(Rival a,Rival b){return a.equals(b)&&a.actor==b.actor&&a.room==b.room;}
    private Map<UUID,Effect> scan(Wave w,int tick){
        if(!w.completeObservedRegion||w.candidates==null)return null;
        var selected=new TreeMap<UUID,Rival>();var distinct=new IdentityHashMap<Object,UUID>();
        for(var r:new ArrayList<>(w.candidates)){
            if(!eligible(w.fighter,r))continue;
            var first=selected.putIfAbsent(r.id,r);var actor=distinct.putIfAbsent(r.actor,r.id);
            if((first!=null&&!sameRival(first,r))||(actor!=null&&!r.id.equals(actor)))return null;
        }
        var results=new TreeMap<UUID,Effect>();
        for(var r:selected.values())results.put(r.id,new Effect(r,optional(w.fighter,r,tick)));
        return results;
    }
    private static boolean sameWave(Map<UUID,Effect> a,Map<UUID,Effect> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var entry:a.entrySet()){
            var x=entry.getValue();var y=b.get(entry.getKey());
            if(!sameRival(x.target,y.target))return false;
            var p=x.allowedPush;var q=y.allowedPush;
            if(p==null||q==null){if(p!=q)return false;}
            else if(!p.equals(q)||p.revision!=q.revision||p.actor!=q.actor)return false;
        }
        return true;
    }
    private static Result none(Status s){return new Result(s,0,0);}
    Result cast(long serial,int tick,Phase phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return none(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||phase==null)return none(Status.INVALID);
        if(serial<0||serial<=sequence)return none(Status.REPLAY);
        sequence=serial;lastTick=tick;
        if(started!=null&&tick>due)started=null;
        if(phase==Phase.START&&(started!=null||tick<ready))return none(Status.NOT_READY);
        if(phase==Phase.FINISH&&(started==null||tick!=due))return none(Status.NOT_READY);
        var initial=started;
        if(phase==Phase.FINISH)started=null;
        busy=true;
        try{
            var a=host.read(owner,tick,phase);
            if(a==null||!valid(a.fighter,tick)||(initial!=null&&(!scope(initial,a.fighter)||!initial.feet.equals(a.fighter.feet)
                ||initial.forwardX!=a.fighter.forwardX||initial.forwardZ!=a.fighter.forwardZ)))return none(Status.STALE);
            var first=phase==Phase.FINISH?scan(a,tick):null;
            var b=host.read(owner,tick,phase);
            if(b==null||!valid(b.fighter,tick)||!same(a.fighter,b.fighter))return none(Status.STALE);
            if(stopped)return none(Status.OFF);
            if(phase==Phase.START){started=b.fighter;due=tick+WINDUP;return none(Status.WINDUP);}
            var second=scan(b,tick);
            if(!sameWave(first,second))return none(Status.STALE);
            if(stopped)return none(Status.OFF);
            if(second.isEmpty())return none(Status.EMPTY);
            var p=new Plan(owner,tick,serial,List.copyOf(second.values()));
            try{
                var c=host.settleChallengeOnce(b,p);
                if(c==Commit.REFUSED)return none(Status.REFUSED);
                if(c==Commit.APPLIED){
                    ready=tick+COOLDOWN;
                    return new Result(Status.SETTLED,p.targets.size(),(int)p.targets.stream().filter(e->e.allowedPush!=null).count());
                }
            }catch(RuntimeException ambiguous){/* no retry when a multi-target resolution may have committed */}
            stopped=true;
            return none(Status.UNKNOWN);
        }catch(RuntimeException unavailable){return none(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){started=null;stopped=true;}}
}
