package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF Zapdos F054 alternating cuts and exact Carve Arc. No native damage/animation/gear registration. */
final class ScytherCarveArc {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String SICKLES="origins_signature:f054/mantid_sickles";
    static final int PAIR=80,LIFE=160,CAST=10,COOLDOWN=280;
    enum Step { IMPACT, AIM, CARVE }
    enum Skill { CROSS_CUT, COUNTER_CUT, CARVE_ARC, QUICK_ATTACK, FALSE_SWIPE, OTHER }
    enum Affinity { BUG, FLYING, OTHER }
    enum Shape { FRONT(4,47.5), LEFT(4,40), RIGHT(4,40);
        final double range,edge;
        Shape(double range,double halfAngle){this.range=range;edge=Math.cos(Math.toRadians(halfAngle));}
    }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, PROGRESS, EDGE, CONSUMED, WINDUP, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object handle,boolean verified) {}
    record Rogue(Read root,PlayerClass role,Affinity affinity,UUID scyther,Object bond,Object profile,Object life,Object room,
                   V eye,double fx,double fz,boolean alive,boolean slotKnown,Weapon weapon) {}
    record Rival(UUID id,Object actor,Object room,V contact,boolean realHostile,boolean alive,boolean visible,boolean loaded) {}
    record Hit(UUID cast,Skill skill,Object evaluator,Object actor,Rival victim,int tick,
               boolean realEffective,boolean directManualBond,boolean procOrTraining) {}
    record Frame(Rogue rogue,Hit earned,Shape requested,boolean complete,List<Rival> enemies) {}
    record Plan(UUID owner,long cast,Shape shape,int reservedEdges,List<Rival> targets) {}
    record Result(State state,int edges,int consumed,Shape shape,int targets) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        /** Atomic settlement of a confirmed Carve window including valid miss: one effect per exact target. */
        Commit carveOnce(Frame exact,Plan bounded);
    }
    private record Pending(Rogue caster,Shape shape,long cast,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> hitIds=new HashSet<>();
    private Pending pending;
    private Rogue lastOwner;
    private Skill previous;
    private int previousTick,count,edgeUntil,lastTick=-1,ready;
    private long serial=-1;
    private boolean stopped,busy;
    private ScytherCarveArc(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static ScytherCarveArc candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                          Path catalog)throws IOException{
        if(!on)return new ScytherCarveArc(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F054 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F054");
        return new ScytherCarveArc(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean activeRoot(Rogue w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.ROGUE
            ||(w.affinity!=Affinity.BUG&&w.affinity!=Affinity.FLYING)||!id(w.scyther)||w.bond==null||w.profile==null||w.life==null||w.room==null||!w.alive
            ||!"cobblemon:scyther".equals(w.root.species()))return false;
        var d=roots.assess(w.role,tick,w.scyther,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F054".equals(d.family());
    }
    private Shape shape(Rogue w,int tick,Shape request){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.ROGUE
            ||(w.affinity!=Affinity.BUG&&w.affinity!=Affinity.FLYING)||!id(w.scyther)||w.bond==null||w.profile==null||w.life==null||w.room==null||w.eye==null||!w.eye.valid()
            ||!w.alive||!w.slotKnown||!"cobblemon:scyther".equals(w.root.species()))return null;
        var f=Math.hypot(w.fx,w.fz);
        if(!Double.isFinite(f)||Math.abs(f-1)>1e-6)return null;
        var d=roots.assess(w.role,tick,w.scyther,w.root,w.root);
        if(d.reason()!=Reason.BASE_ELIGIBLE||!"F054".equals(d.family()))return null;
        var v=w.weapon;
        if(v!=null&&SICKLES.equals(v.key)&&(!v.verified||!id(v.instance)||!id(v.generation)
            ||!owner.equals(v.owner)||v.handle==null))return null;
        if(request==null||request==Shape.FRONT)return Shape.FRONT;
        return v!=null&&SICKLES.equals(v.key)&&count==2?request:null;
    }
    private static boolean scope(Rogue a,Rogue b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.scyther.equals(b.scyther)&&a.bond==b.bond
            &&a.profile==b.profile&&a.life==b.life&&a.room==b.room&&a.affinity==b.affinity;
    }
    private static boolean sameGear(Weapon a,Weapon b){return a==null||b==null?a==b:a.equals(b)&&a.handle==b.handle;}
    private static boolean exact(Rogue a,Rogue b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.fx==b.fx&&a.fz==b.fz&&sameGear(a.weapon,b.weapon);
    }
    private boolean hostile(Rival x,Rogue w){
        return x!=null&&id(x.id)&&x.actor!=null&&x.actor!=w.root.player()&&x.actor!=w.root.pokemon()&&!owner.equals(x.id)
            &&!w.scyther.equals(x.id)&&x.room==w.room&&x.contact!=null&&x.contact.valid()
            &&x.realHostile&&x.alive&&x.visible&&x.loaded;
    }
    private static boolean sameTarget(Rival a,Rival b){return a.equals(b)&&a.actor==b.actor&&a.room==b.room;}
    private boolean hit(Hit h,Rogue w,int tick){
        return h!=null&&id(h.cast)&&(h.skill==Skill.CROSS_CUT||h.skill==Skill.COUNTER_CUT)
            &&h.evaluator!=null&&h.actor==w.root.player()&&h.tick==tick&&h.realEffective&&h.directManualBond
            &&!h.procOrTraining&&hostile(h.victim,w);
    }
    private static boolean sameHit(Hit a,Hit b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&sameTarget(a.victim,b.victim);
    }
    private Map<UUID,Rival> scan(Frame f,Shape s){
        if(!f.complete||f.enemies==null)return null;
        var targets=new TreeMap<UUID,Rival>();var objects=new IdentityHashMap<Object,UUID>();
        var w=f.rogue;
        double fx=s==Shape.FRONT?w.fx:s==Shape.LEFT?-w.fz:w.fz;
        double fz=s==Shape.FRONT?w.fz:s==Shape.LEFT?w.fx:-w.fx;
        for(var x:new ArrayList<>(f.enemies)){
            if(!hostile(x,w)||w.eye.distance2(x.contact)>s.range*s.range)continue;
            double dx=x.contact.x()-w.eye.x(),dz=x.contact.z()-w.eye.z(),distance=Math.hypot(dx,dz);
            if(distance<1e-6||dx*fx+dz*fz<s.edge*distance)continue;
            var old=targets.putIfAbsent(x.id,x);var actor=objects.putIfAbsent(x.actor,x.id);
            if((old!=null&&!sameTarget(old,x))||(actor!=null&&!actor.equals(x.id)))return null;
        }
        return targets;
    }
    private static boolean sameScan(Map<UUID,Rival> a,Map<UUID,Rival> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var x:a.entrySet())if(!sameTarget(x.getValue(),b.get(x.getKey())))return false;
        return true;
    }
    private void clear(){pending=null;previous=null;lastOwner=null;count=0;edgeUntil=0;}
    private void purge(int tick){
        if(count>0&&tick>=edgeUntil)count=0;
        if(previous!=null&&tick>=previousTick+PAIR)previous=null;
    }
    private Result out(State s){return new Result(s,count,0,null,0);}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,0,null,0);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;purge(tick);
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        var saved=pending;
        if(step==Step.CARVE&&(saved==null||saved.due!=tick))return out(State.NOT_READY);
        if(step==Step.CARVE)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            var s=a==null?null:shape(a.rogue,tick,step==Step.IMPACT?Shape.FRONT:a.requested);
            if(s==null){
                if(a==null||!activeRoot(a.rogue,tick)||(lastOwner!=null&&!scope(lastOwner,a.rogue)))clear();
                return out(State.STALE);
            }
            if(lastOwner!=null&&!scope(lastOwner,a.rogue))clear();
            lastOwner=a.rogue;
            if(step==Step.CARVE&&(s!=saved.shape||saved.caster.fx!=a.rogue.fx||saved.caster.fz!=a.rogue.fz||!sameGear(saved.caster.weapon,a.rogue.weapon)||!scope(saved.caster,a.rogue)))
                return out(State.STALE);
            var first=step==Step.CARVE?scan(a,s):null;
            var b=host.current(owner,tick,step);
            if(b==null||shape(b.rogue,tick,step==Step.IMPACT?Shape.FRONT:b.requested)!=s||!exact(a.rogue,b.rogue)){clear();return out(State.STALE);}
            if(stopped)return out(State.OFF);
            if(step==Step.IMPACT){
                if(!hit(a.earned,a.rogue,tick)||!hit(b.earned,b.rogue,tick)||!sameHit(a.earned,b.earned))return out(State.INVALID);
                if(hitIds.contains(b.earned.cast))return out(State.REPLAY);
                if(hitIds.size()>=65536){clear();stopped=true;return out(State.OFF);}
                hitIds.add(b.earned.cast);
                Skill gained=b.earned.skill;
                boolean alternate=previous!=null&&previous!=gained;
                previous=gained;previousTick=tick;
                if(alternate&&count<2){
                    if(count==0)edgeUntil=tick+LIFE;
                    count++;
                    return out(State.EDGE);
                }
                return out(State.PROGRESS);
            }
            if(step==Step.AIM){pending=new Pending(b.rogue,s,id,tick+CAST);return new Result(State.WINDUP,count,0,s,0);}
            var last=scan(b,s);
            if(!sameScan(first,last))return out(State.STALE);
            int consumed=count;
            var plan=new Plan(owner,saved.cast,s,consumed,List.copyOf(last.values()));
            try{
                var status=host.carveOnce(b,plan);
                if(status==Commit.REFUSED)return out(State.STALE);
                if(status==Commit.APPLIED){
                    count=0;edgeUntil=0;ready=tick+COOLDOWN;
                    return new Result(State.CONSUMED,0,consumed,s,last.size());
                }
            }catch(RuntimeException ambiguous){/* committed miss/hit could already have consumed the entire window */}
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
