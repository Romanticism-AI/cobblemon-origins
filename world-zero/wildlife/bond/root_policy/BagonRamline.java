package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F064 personal Cliff Stance and fixed-recovery Ramline. No unvalidated native move, collision or threat writer. */
final class BagonRamline {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String HELM="origins_signature:f064/crag_crest_helm";
    static final int STANCE_CAST=3,STANCE_LIFE=60,STANCE_CD=160,RAM_CAST=9,RAM_CD=200;
    static final int RECOVERY=11,COLLISION_REDUCTION=8,HEAD_LIFE=40,HEAD_CD=180;
    enum Step { STANCE_AIM, STANCE_FINISH, RAM_AIM, RAM_FINISH, TRACK }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, STANCE, TRACKED, HIT, COLLIDED, MISS, UNKNOWN }
    enum End { HIT_FIRST, TERRAIN_BEFORE_TARGET, CLEAR_MISS }
    enum Commit { HIT, TERRAIN_COLLISION, MISS, REFUSED }
    record Helm(String key,UUID instance,UUID generation,UUID owner,Object equipped,boolean verified) {}
    record Warrior(Read root,PlayerClass role,boolean dragon,UUID bagon,Object bond,Object profile,Object life,Object room,
                   V feet,double fx,double fz,boolean alive,boolean grounded,boolean known,Helm helm) {}
    record Target(UUID id,Object actor,Object room,V at,boolean firstControlledHostile,boolean visible,boolean loaded) {}
    /** Independent authoritative native swept trajectory, exact clipped distance/good feet, not an endpoint teleport. */
    record Sweep(Object authority,Object actor,Object world,Object room,V from,V intended,V clipped,int tick,
                 double traveled,End kind,Target first,boolean loaded,boolean controlledSafeRoute,boolean supported) {}
    record Plan(UUID owner,long cast,Warrior exact,Sweep swept,boolean usedStance,boolean collisionHelmEligible) {}
    record Result(State state,int due,int recovery,int mitigation) {}
    interface Host {
        Warrior current(UUID owner,int tick,Step step);
        Sweep sweep3(Warrior warrior,V intended,int tick);
        /** Atomically execute only this native swept path (including committed miss/collision); never a second target. */
        Commit ramOnce(Plan p);
    }
    private record Pending(Warrior start,Step kind,long id,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private Warrior scoped;
    private V stanceAt;
    private int stanceUntil,stanceReady,ramReady,recovery,headUntil,headReady,lastTick=-1;
    private long serial=-1;
    private boolean stopped,busy;
    private BagonRamline(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static BagonRamline candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException {
        if(!on)return new BagonRamline(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F064 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F064");
        return new BagonRamline(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Warrior w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.WARRIOR
            ||!w.dragon||!id(w.bagon)||w.bond==null||w.profile==null||w.life==null||w.room==null||w.feet==null||!w.feet.valid()
            ||!w.alive||!w.grounded||!w.known||!"cobblemon:bagon".equals(w.root.species()))return false;
        double n=Math.hypot(w.fx,w.fz);
        if(!Double.isFinite(n)||Math.abs(n-1)>1e-6)return false;
        var d=roots.assess(w.role,tick,w.bagon,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F064".equals(d.family());
    }
    private boolean gear(Helm h){
        return h!=null&&HELM.equals(h.key)&&id(h.instance)&&id(h.generation)&&owner.equals(h.owner)&&h.equipped!=null&&h.verified;
    }
    private static boolean sameGear(Helm a,Helm b){return a==null||b==null?a==b:a.equals(b)&&a.equipped==b.equipped;}
    private static boolean scope(Warrior a,Warrior b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bagon.equals(b.bagon)&&a.bond==b.bond
            &&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean exact(Warrior a,Warrior b){
        return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet)&&a.fx==b.fx&&a.fz==b.fz&&sameGear(a.helm,b.helm);
    }
    private boolean legal(Sweep r,Warrior w,V at,int tick){
        if(r==null||r.authority==null||r.actor!=w.root.player()||r.world!=w.root.world()||r.room!=w.room||!w.feet.equals(r.from)
            ||!at.equals(r.intended)||r.clipped==null||!r.clipped.valid()||r.tick!=tick||!r.loaded||!r.controlledSafeRoute
            ||!r.supported||r.kind==null||!Double.isFinite(r.traveled)||r.traveled<0||r.traveled>3+1e-9)return false;
        double dx=r.clipped.x()-r.from.x(),dz=r.clipped.z()-r.from.z();
        if(Math.abs(dx*w.fz-dz*w.fx)>1e-6||dx*w.fx+dz*w.fz<0
            ||Math.sqrt(r.clipped.distance2(r.from))>r.traveled+1e-8)return false;
        var t=r.first;
        if(r.kind!=End.HIT_FIRST)return t==null;
        return t!=null&&id(t.id)&&t.actor!=null&&t.actor!=w.root.player()&&t.actor!=w.root.pokemon()
            &&!owner.equals(t.id)&&!w.bagon.equals(t.id)&&t.room==w.room&&t.at!=null&&t.at.valid()
            &&t.firstControlledHostile&&t.visible&&t.loaded;
    }
    private static boolean sameSweep(Sweep a,Sweep b){
        return a.equals(b)&&a.authority==b.authority&&a.actor==b.actor&&a.world==b.world&&a.room==b.room
            &&(a.first==null||a.first.actor==b.first.actor&&a.first.room==b.first.room);
    }
    private void clear(){pending=null;scoped=null;stanceAt=null;headUntil=0;}
    private Result out(State s,int tick){return new Result(s,pending==null?-1:pending.due,recovery,
        stanceAt!=null&&tick<stanceUntil?15:tick<headUntil?12:0);}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,-1,recovery,0);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-RAM_CD||step==null)return out(State.INVALID,lastTick);
        if(id<0||id<=serial)return out(State.REPLAY,lastTick);
        serial=id;lastTick=tick;
        if(pending!=null&&tick>pending.due)pending=null;
        if(stanceAt!=null&&tick>=stanceUntil)stanceAt=null;
        var p=pending;
        boolean aim=step==Step.STANCE_AIM||step==Step.RAM_AIM;
        boolean stance=step==Step.STANCE_AIM||step==Step.STANCE_FINISH;
        if(aim&&(pending!=null||tick<recovery||tick<(stance?stanceReady:ramReady)))return out(State.NOT_READY,tick);
        if(!aim&&step!=Step.TRACK&&(p==null||tick!=p.due||p.kind!=(stance?Step.STANCE_AIM:Step.RAM_AIM)))return out(State.NOT_READY,tick);
        if(!aim&&step!=Step.TRACK)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(!valid(a,tick)){clear();return out(State.STALE,tick);}
            if(scoped!=null&&!scope(scoped,a))clear();
            scoped=a;
            if(stanceAt!=null&&stanceAt.distance2(a.feet)>1)stanceAt=null;
            if(!aim&&step!=Step.TRACK&&!scope(p.start,a))return out(State.STALE,tick);
            if(step==Step.RAM_FINISH&&(p.start.fx!=a.fx||p.start.fz!=a.fz||!p.start.feet.equals(a.feet)))return out(State.STALE,tick);
            V end=new V(a.feet.x()+3*a.fx,a.feet.y(),a.feet.z()+3*a.fz);
            var first=step==Step.RAM_FINISH&&end.valid()?host.sweep3(a,end,tick):null;
            var b=host.current(owner,tick,step);
            if(!valid(b,tick)||!exact(a,b)){clear();return out(State.STALE,tick);}
            if(stopped)return out(State.OFF,tick);
            if(step==Step.TRACK)return out(State.TRACKED,tick);
            if(aim){pending=new Pending(b,step,id,tick+(stance?STANCE_CAST:RAM_CAST));return out(State.WINDUP,tick);}
            if(stance){stanceAt=b.feet;stanceUntil=tick+STANCE_LIFE;stanceReady=tick+STANCE_CD;return out(State.STANCE,tick);}
            var second=end.valid()?host.sweep3(b,end,tick):null;
            if(stopped)return out(State.OFF,tick);
            if(!legal(first,a,end,tick)||!legal(second,b,end,tick)||!sameSweep(first,second))return out(State.STALE,tick);
            boolean shortCollision=second.kind==End.TERRAIN_BEFORE_TARGET&&gear(b.helm)&&sameGear(p.start.helm,b.helm);
            boolean consumeStance=stanceAt!=null;
            try{
                var c=host.ramOnce(new Plan(owner,p.id,b,second,consumeStance,shortCollision));
                if(c==Commit.REFUSED)return out(State.STALE,tick);
                if(c==Commit.HIT&&second.kind==End.HIT_FIRST||c==Commit.TERRAIN_COLLISION&&second.kind==End.TERRAIN_BEFORE_TARGET
                    ||c==Commit.MISS&&second.kind==End.CLEAR_MISS){
                    stanceAt=null;ramReady=tick+RAM_CD;recovery=tick+(shortCollision?COLLISION_REDUCTION:RECOVERY);
                    if(c==Commit.HIT&&tick>=headReady){headUntil=tick+HEAD_LIFE;headReady=tick+HEAD_CD;}
                    return out(c==Commit.HIT?State.HIT:c==Commit.TERRAIN_COLLISION?State.COLLIDED:State.MISS,tick);
                }
            }catch(RuntimeException ambiguous){/* neither repeat movement nor unlock recovery after uncertain write */}
            clear();stopped=true;return out(State.UNKNOWN,tick);
        }catch(RuntimeException unavailable){clear();return out(State.STALE,tick);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
