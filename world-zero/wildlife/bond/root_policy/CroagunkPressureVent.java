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

/** OFF Zapdos F039 Anticipation and Pressure Vent. No native damage/animation/gear registration. */
final class CroagunkPressureVent {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String GAUNTLETS="origins_signature:f039/reedseal_gauntlets";
    static final int PAIR=120,LIFE=100,EXTENDED_LIFE=120,ICD=200,COOLDOWN=300;
    enum Step { IMPACT, AIM, VENT }
    enum Skill { POISON_JAB, LOW_SWEEP, DRAIN_PUNCH, REED_STEP, PRESSURE_VENT, OTHER }
    enum Affinity { POISON, FIGHTING, OTHER }
    enum Shape { BASE(9), SEALED(11);
        final int cast;final double range=3.5,edge=Math.cos(Math.toRadians(45));
        Shape(int cast){this.cast=cast;}
    }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, PROGRESS, PRESSURE, CONSUMED, WINDUP, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object handle,boolean verified) {}
    record Warrior(Read root,PlayerClass role,Affinity affinity,UUID croagunk,Object bond,Object profile,Object life,Object room,
                   V eye,double fx,double fz,boolean alive,boolean slotKnown,Weapon weapon) {}
    record Rival(UUID id,Object actor,Object room,V contact,boolean realHostile,boolean alive,boolean visible,boolean loaded) {}
    record Hit(UUID cast,Skill skill,Object evaluator,Object actor,Rival victim,int tick,
               boolean realEffective,boolean directManualBond,boolean procOrTraining) {}
    record Frame(Warrior warrior,Hit earned,boolean complete,List<Rival> enemies) {}
    record Plan(UUID owner,long cast,Shape shape,int reservedPressure,List<Rival> targets) {}
    record Result(State state,int pressure,int consumed,Shape shape,int targets) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        /** Atomic settlement of a confirmed Vent window including valid miss: one effect per exact target. */
        Commit ventOnce(Frame exact,Plan bounded);
    }
    private record Pending(Warrior caster,Shape shape,long cast,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> hitIds=new HashSet<>();
    private Pending pending;
    private Warrior lastOwner;
    private Skill previous;
    private int previousTick,lastTick=-1,ready,pressureReady,acquired=-1;
    private Weapon pressureGear;
    private long serial=-1;
    private boolean stopped,busy;
    private CroagunkPressureVent(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static CroagunkPressureVent candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                          Path catalog)throws IOException{
        if(!on)return new CroagunkPressureVent(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F039 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F039");
        return new CroagunkPressureVent(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean activeRoot(Warrior w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.WARRIOR
            ||(w.affinity!=Affinity.POISON&&w.affinity!=Affinity.FIGHTING)||!id(w.croagunk)||w.bond==null||w.profile==null||w.life==null||w.room==null||!w.alive
            ||!"cobblemon:croagunk".equals(w.root.species()))return false;
        var d=roots.assess(w.role,tick,w.croagunk,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F039".equals(d.family());
    }
    private Shape shape(Warrior w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.WARRIOR
            ||(w.affinity!=Affinity.POISON&&w.affinity!=Affinity.FIGHTING)||!id(w.croagunk)||w.bond==null||w.profile==null||w.life==null||w.room==null||w.eye==null||!w.eye.valid()
            ||!w.alive||!w.slotKnown||!"cobblemon:croagunk".equals(w.root.species()))return null;
        var f=Math.hypot(w.fx,w.fz);
        if(!Double.isFinite(f)||Math.abs(f-1)>1e-6)return null;
        var d=roots.assess(w.role,tick,w.croagunk,w.root,w.root);
        if(d.reason()!=Reason.BASE_ELIGIBLE||!"F039".equals(d.family()))return null;
        var v=w.weapon;
        if(v==null||!GAUNTLETS.equals(v.key))return Shape.BASE;
        return v.verified&&id(v.instance)&&id(v.generation)&&owner.equals(v.owner)&&v.handle!=null?Shape.SEALED:null;
    }
    private static boolean scope(Warrior a,Warrior b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.croagunk.equals(b.croagunk)&&a.bond==b.bond
            &&a.profile==b.profile&&a.life==b.life&&a.room==b.room&&a.affinity==b.affinity;
    }
    private static boolean sameGear(Weapon a,Weapon b){return a==null||b==null?a==b:a.equals(b)&&a.handle==b.handle;}
    private static boolean exact(Warrior a,Warrior b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.fx==b.fx&&a.fz==b.fz&&sameGear(a.weapon,b.weapon);
    }
    private boolean hostile(Rival x,Warrior w){
        return x!=null&&id(x.id)&&x.actor!=null&&x.actor!=w.root.player()&&x.actor!=w.root.pokemon()&&!owner.equals(x.id)
            &&!w.croagunk.equals(x.id)&&x.room==w.room&&x.contact!=null&&x.contact.valid()
            &&x.realHostile&&x.alive&&x.visible&&x.loaded;
    }
    private static boolean sameTarget(Rival a,Rival b){return a.equals(b)&&a.actor==b.actor&&a.room==b.room;}
    private boolean hit(Hit h,Warrior w,int tick){
        return h!=null&&id(h.cast)&&(h.skill==Skill.POISON_JAB||h.skill==Skill.LOW_SWEEP||h.skill==Skill.DRAIN_PUNCH)
            &&h.evaluator!=null&&h.actor==w.root.player()&&h.tick==tick&&h.realEffective&&h.directManualBond
            &&!h.procOrTraining&&hostile(h.victim,w);
    }
    private static boolean sameHit(Hit a,Hit b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&sameTarget(a.victim,b.victim);
    }
    private Map<UUID,Rival> scan(Frame f,Shape s){
        if(!f.complete||f.enemies==null)return null;
        var targets=new TreeMap<UUID,Rival>();var objects=new IdentityHashMap<Object,UUID>();
        var w=f.warrior;
        for(var x:new ArrayList<>(f.enemies)){
            if(!hostile(x,w)||w.eye.distance2(x.contact)>s.range*s.range)continue;
            double dx=x.contact.x()-w.eye.x(),dz=x.contact.z()-w.eye.z(),distance=Math.hypot(dx,dz);
            if(distance<1e-6||dx*w.fx+dz*w.fz<s.edge*distance)continue;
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
    private void clear(){pending=null;previous=null;lastOwner=null;acquired=-1;pressureGear=null;}
    private void purge(int tick){
        if(acquired>=0&&tick-acquired>=EXTENDED_LIFE){acquired=-1;pressureGear=null;}
        if(previous!=null&&tick-previousTick>PAIR)previous=null;
    }
    private boolean pressure(Warrior w,int tick){
        return acquired>=0&&(tick-acquired<LIFE||(tick-acquired<EXTENDED_LIFE&&pressureGear!=null&&sameGear(pressureGear,w.weapon)));
    }
    private Result out(State s){return new Result(s,lastOwner!=null&&pressure(lastOwner,lastTick)?1:0,0,null,0);}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,0,null,0);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;purge(tick);
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        var saved=pending;
        if(step==Step.VENT&&(saved==null||saved.due!=tick))return out(State.NOT_READY);
        if(step==Step.VENT)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            var s=a==null?null:shape(a.warrior,tick);
            if(s==null){
                if(a==null||!activeRoot(a.warrior,tick)||(lastOwner!=null&&!scope(lastOwner,a.warrior)))clear();
                return out(State.STALE);
            }
            if(lastOwner!=null&&!scope(lastOwner,a.warrior))clear();
            lastOwner=a.warrior;
            if(step==Step.VENT&&(s!=saved.shape||!sameGear(saved.caster.weapon,a.warrior.weapon)||!scope(saved.caster,a.warrior)))
                return out(State.STALE);
            var first=step==Step.VENT?scan(a,s):null;
            var b=host.current(owner,tick,step);
            if(b==null||shape(b.warrior,tick)!=s||!exact(a.warrior,b.warrior)){clear();return out(State.STALE);}
            if(stopped)return out(State.OFF);
            if(step==Step.IMPACT){
                if(!hit(a.earned,a.warrior,tick)||!hit(b.earned,b.warrior,tick)||!sameHit(a.earned,b.earned))return out(State.INVALID);
                if(hitIds.contains(b.earned.cast))return out(State.REPLAY);
                if(hitIds.size()>=65536){clear();stopped=true;return out(State.OFF);}
                hitIds.add(b.earned.cast);
                Skill gained=b.earned.skill;
                if(previous!=null&&previous!=gained){
                    previous=null;
                    if(tick>=pressureReady){
                        acquired=tick;pressureReady=tick+ICD;pressureGear=s==Shape.SEALED?b.warrior.weapon:null;
                        return out(State.PRESSURE);
                    }
                }else{previous=gained;previousTick=tick;}
                return out(State.PROGRESS);
            }
            if(step==Step.AIM){pending=new Pending(b.warrior,s,id,tick+s.cast);return new Result(State.WINDUP,pressure(b.warrior,tick)?1:0,0,s,0);}
            var last=scan(b,s);
            if(!sameScan(first,last))return out(State.STALE);
            int consumed=pressure(b.warrior,tick)?1:0;
            var plan=new Plan(owner,saved.cast,s,consumed,List.copyOf(last.values()));
            try{
                var status=host.ventOnce(b,plan);
                if(status==Commit.REFUSED)return out(State.STALE);
                if(status==Commit.APPLIED){
                    acquired=-1;pressureGear=null;ready=tick+COOLDOWN;
                    return new Result(State.CONSUMED,0,consumed,s,last.size());
                }
            }catch(RuntimeException ambiguous){/* committed miss/hit could already have consumed the entire window */}
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    /** A live native host may refuse an unverified durable Pressure grant without resetting the local ICD. */
    void discardUnverifiedPressure(){if(Thread.currentThread()==worker&&!busy){acquired=-1;pressureGear=null;}}
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
