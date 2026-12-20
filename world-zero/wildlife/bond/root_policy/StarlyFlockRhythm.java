package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F027 fixed-ground Flock Rhythm. No automatic fire, movement lock, generated flock or damage writer. */
final class StarlyFlockRhythm {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int WINDUP=7,LIFE=100,COOLDOWN=240;
    enum Affinity { NORMAL, FLYING, OTHER }
    enum Step { START, FINISH, TRACK, GUST }
    enum Status { OFF, INVALID, STALE, REPLAY, NO_STANCE, NOT_READY, WINDUP, ARMED, CURRENT, BASE, QUALIFIED, MISS, UNKNOWN }
    enum Commit { APPLIED_ON_SHOT, MISS, REFUSED }
    record Ranger(Read root,PlayerClass role,Affinity affinity,UUID starly,Object activeBond,Object life,Object profile,
                  Object room,V feet,V eye,boolean grounded,boolean alive) {}
    record Gust(UUID id,Object action,Object shooter,Object target,UUID targetId,Object room,int tick,V impact,
                boolean manual,boolean exactPendingDirectGust,boolean controlledPve) {}
    record Ray(Object evaluator,Object action,Object from,Object to,Object room,V eye,V contact,int tick,
               boolean loaded,boolean visible,boolean firstHostile) {}
    record Frame(Ranger actor,Gust gust) {}
    record Stance(long generation,V anchor,int expires) {}
    record Plan(UUID owner,Stance stance,Frame exact,Ray trace) {}
    record Result(Status status,Stance stance) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Ray firstContact(Frame exact,int tick);
        /** Single %tier on the exact manual shot; MISS implies released and expends stance, REFUSED implies no release. */
        Commit commitRhythmOnce(Plan exact);
    }
    private record Windup(Ranger actor,V anchor,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> events=new HashSet<>();
    private Windup waiting;
    private Ranger castOwner;
    private Stance stance;
    private int lastTick=-1,ready;
    private long sequence=-1;
    private boolean stopped,busy;
    private StarlyFlockRhythm(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static StarlyFlockRhythm candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                         Path catalog)throws IOException{
        if(!on)return new StarlyFlockRhythm(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("private F027 scope required");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F027");
        return new StarlyFlockRhythm(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Ranger x,int tick){
        if(x==null||x.root==null||x.root.server()!=server||!owner.equals(x.root.account())||x.role!=PlayerClass.HUNTER
            ||(x.affinity!=Affinity.NORMAL&&x.affinity!=Affinity.FLYING)||!id(x.starly)||x.activeBond==null
            ||x.life==null||x.profile==null||x.room==null||x.feet==null||!x.feet.valid()||x.eye==null||!x.eye.valid()
            ||!x.grounded||!x.alive||x.feet.distance2(x.eye)>9||!"cobblemon:starly".equals(x.root.species()))return false;
        var d=roots.assess(x.role,tick,x.starly,x.root,x.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F027".equals(d.family());
    }
    private static boolean scope(Ranger a,Ranger b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.starly.equals(b.starly)
            &&a.activeBond==b.activeBond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room&&a.affinity==b.affinity;
    }
    private static boolean same(Ranger a,Ranger b){
        return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet)&&a.eye.equals(b.eye);
    }
    private boolean shoot(Frame f,int tick){
        var x=f.actor;var g=f.gust;
        if(g==null||!id(g.id)||g.action==null||g.shooter!=x.root.player()||g.target==null||!id(g.targetId)
            ||g.target==g.shooter||g.target==x.root.pokemon()||owner.equals(g.targetId)||x.starly.equals(g.targetId)
            ||g.room!=x.room||g.impact==null||!g.impact.valid()||g.tick!=tick
            ||!g.manual||!g.exactPendingDirectGust||!g.controlledPve)return false;
        return x.eye.distance2(g.impact)<=196;
    }
    private static boolean sameGust(Gust a,Gust b){
        return a.equals(b)&&a.action==b.action&&a.shooter==b.shooter&&a.target==b.target&&a.room==b.room;
    }
    private static boolean ray(Ray r,Frame f,int tick){
        var g=f.gust;
        return r!=null&&r.evaluator!=null&&r.evaluator!=g.action&&r.action==g.action&&r.from==g.shooter&&r.to==g.target
            &&r.room==g.room&&f.actor.eye.equals(r.eye)&&g.impact.equals(r.contact)&&r.tick==tick&&r.loaded&&r.visible&&r.firstHostile;
    }
    private static boolean exactRay(Ray a,Ray b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.action==b.action&&a.from==b.from&&a.to==b.to&&a.room==b.room;
    }
    private void clear(){stance=null;castOwner=null;}
    private static Result no(Status s){return new Result(s,null);}
    Result check(long event,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return no(Status.INVALID);
        if(event<0||event<=sequence)return no(Status.REPLAY);
        sequence=event;lastTick=tick;
        if(waiting!=null&&tick>waiting.due)waiting=null;
        if(stance!=null&&tick>=stance.expires)clear();
        if(step==Step.START&&(waiting!=null||tick<ready))return no(Status.NOT_READY);
        if(step==Step.FINISH&&(waiting==null||tick!=waiting.due))return no(Status.NOT_READY);
        if((step==Step.TRACK||step==Step.GUST)&&stance==null)return no(Status.NO_STANCE);
        var pending=waiting;
        if(step==Step.FINISH)waiting=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.actor,tick)){waiting=null;clear();return no(Status.STALE);}
            if(stance!=null&&(!scope(castOwner,a.actor)||stance.anchor.distance2(a.actor.feet)>2.25))clear();
            if(step==Step.FINISH&&(!scope(pending.actor,a.actor)||pending.anchor.distance2(a.actor.feet)>2.25))
                return no(Status.STALE);
            if(step==Step.GUST){
                if(stance==null)return no(Status.NO_STANCE);
                if(!shoot(a,tick))return no(Status.BASE);
                if(events.contains(a.gust.id))return no(Status.REPLAY);
                if(events.size()>=65536){clear();stopped=true;return no(Status.OFF);}
                events.add(a.gust.id);
                if(a.actor.eye.distance2(a.gust.impact)<64)return no(Status.BASE);
            }
            var r=step==Step.GUST?host.firstContact(a,tick):null;
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.actor,tick)||!same(a.actor,b.actor)){clear();return no(Status.STALE);}
            if(stopped)return no(Status.OFF);
            if(step==Step.START){
                if(a.gust!=null||b.gust!=null)return no(Status.INVALID);
                waiting=new Windup(b.actor,b.actor.feet,tick+WINDUP);return no(Status.WINDUP);
            }
            if(step==Step.FINISH){
                if(a.gust!=null||b.gust!=null)return no(Status.INVALID);
                castOwner=b.actor;stance=new Stance(event,pending.anchor,tick+LIFE);ready=tick+COOLDOWN;
                return new Result(Status.ARMED,stance);
            }
            if(step==Step.TRACK)return stance==null?no(Status.NO_STANCE):new Result(Status.CURRENT,stance);
            if(!shoot(b,tick)||!sameGust(a.gust,b.gust))return no(Status.STALE);
            var q=host.firstContact(b,tick);
            if(stopped)return no(Status.OFF);
            if(!ray(r,a,tick)||!ray(q,b,tick)||!exactRay(r,q))return no(Status.STALE);
            try{
                var st=stance;var c=host.commitRhythmOnce(new Plan(owner,st,b,q));
                if(c==Commit.APPLIED_ON_SHOT){clear();return new Result(Status.QUALIFIED,st);}
                if(c==Commit.MISS){clear();return no(Status.MISS);}
                if(c==Commit.REFUSED)return no(Status.STALE);
            }catch(RuntimeException ambiguous){/* cannot replay or preserve uncertain stance */}
            clear();stopped=true;
            return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){clear();waiting=null;return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();waiting=null;stopped=true;}}
}
