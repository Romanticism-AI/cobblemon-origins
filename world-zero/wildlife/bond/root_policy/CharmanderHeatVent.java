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

/** OFF Moltres F065 Blaze and Heat Vent. No native damage/animation/gear registration. */
final class CharmanderHeatVent {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String FOCUS="origins_signature:f065/cinderrail_focus";
    static final int DECAY=160,CAST=4,COOLDOWN=180;
    enum Step { IMPACT, AIM, VENT }
    enum Skill { EMBER, FIRELINE, HEAT_VENT, SMOKE_STEP, TAILFLARE, OTHER }
    enum Shape { BASE(4,35), COLLAR(5,0);
        final double range,edge;
        Shape(double range,double halfAngle){this.range=range;edge=Math.cos(Math.toRadians(halfAngle));}
    }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, HEATED, CONSUMED, WINDUP, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object handle,boolean verified) {}
    record Mage(Read root,PlayerClass role,boolean fire,UUID charmander,Object bond,Object profile,Object life,Object room,
                   V eye,double fx,double fz,boolean alive,boolean inCombat,boolean slotKnown,Weapon weapon) {}
    record Rival(UUID id,Object actor,Object room,V contact,boolean realHostile,boolean alive,boolean visible,boolean loaded) {}
    record Hit(UUID cast,Skill skill,Object evaluator,Object actor,Rival victim,int tick,
               boolean realEffective,boolean directManualBond,boolean procOrTraining) {}
    record Frame(Mage mage,Hit earned,boolean complete,List<Rival> enemies) {}
    record Plan(UUID owner,long cast,Shape shape,int reservedHeat,List<Rival> targets) {}
    record Result(State state,int heat,int consumed,Shape shape,int targets) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        /** Atomic settlement of a confirmed Vent window including valid miss: one effect per exact target. */
        Commit ventOnce(Frame exact,Plan bounded);
    }
    private record Pending(Mage caster,Shape shape,long cast,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> hitIds=new HashSet<>();
    private Pending pending;
    private Mage lastOwner;
    private int lastFire=-1,count,lastTick=-1,ready;
    private long serial=-1;
    private boolean stopped,busy;
    private CharmanderHeatVent(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static CharmanderHeatVent candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                          Path catalog)throws IOException{
        if(!on)return new CharmanderHeatVent(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F065 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F065");
        return new CharmanderHeatVent(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean activeRoot(Mage w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.MAGE
            ||!w.fire||!id(w.charmander)||w.bond==null||w.profile==null||w.life==null||w.room==null||!w.alive||!w.inCombat
            ||!"cobblemon:charmander".equals(w.root.species()))return false;
        var d=roots.assess(w.role,tick,w.charmander,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F065".equals(d.family());
    }
    private Shape shape(Mage w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.MAGE
            ||!w.fire||!id(w.charmander)||w.bond==null||w.profile==null||w.life==null||w.room==null||w.eye==null||!w.eye.valid()
            ||!w.alive||!w.inCombat||!w.slotKnown||!"cobblemon:charmander".equals(w.root.species()))return null;
        var f=Math.hypot(w.fx,w.fz);
        if(!Double.isFinite(f)||Math.abs(f-1)>1e-6)return null;
        var d=roots.assess(w.role,tick,w.charmander,w.root,w.root);
        if(d.reason()!=Reason.BASE_ELIGIBLE||!"F065".equals(d.family()))return null;
        var v=w.weapon;
        if(v==null||!FOCUS.equals(v.key))return Shape.BASE;
        return v.verified&&id(v.instance)&&id(v.generation)&&owner.equals(v.owner)&&v.handle!=null?Shape.COLLAR:null;
    }
    private static boolean scope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.charmander.equals(b.charmander)&&a.bond==b.bond
            &&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean sameGear(Weapon a,Weapon b){return a==null||b==null?a==b:a.equals(b)&&a.handle==b.handle;}
    private static boolean exact(Mage a,Mage b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.fx==b.fx&&a.fz==b.fz&&sameGear(a.weapon,b.weapon);
    }
    private boolean hostile(Rival x,Mage w){
        return x!=null&&id(x.id)&&x.actor!=null&&x.actor!=w.root.player()&&x.actor!=w.root.pokemon()&&!owner.equals(x.id)
            &&!w.charmander.equals(x.id)&&x.room==w.room&&x.contact!=null&&x.contact.valid()
            &&x.realHostile&&x.alive&&x.visible&&x.loaded;
    }
    private static boolean sameTarget(Rival a,Rival b){return a.equals(b)&&a.actor==b.actor&&a.room==b.room;}
    private boolean hit(Hit h,Mage w,int tick){
        return h!=null&&id(h.cast)&&(h.skill==Skill.EMBER||h.skill==Skill.FIRELINE)
            &&h.evaluator!=null&&h.actor==w.root.player()&&h.tick==tick&&h.realEffective&&h.directManualBond
            &&!h.procOrTraining&&hostile(h.victim,w);
    }
    private static boolean sameHit(Hit a,Hit b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&sameTarget(a.victim,b.victim);
    }
    private Map<UUID,Rival> scan(Frame f,Shape s){
        if(!f.complete||f.enemies==null)return null;
        var targets=new TreeMap<UUID,Rival>();var objects=new IdentityHashMap<Object,UUID>();
        var w=f.mage;
        for(var x:new ArrayList<>(f.enemies)){
            if(!hostile(x,w))continue;
            double dx=x.contact.x()-w.eye.x(),dz=x.contact.z()-w.eye.z(),distance=Math.hypot(dx,dz);
            double projected=dx*w.fx+dz*w.fz,lateral=dx*w.fz-dz*w.fx,vertical=x.contact.y()-w.eye.y();
            if(s==Shape.BASE){
                if(w.eye.distance2(x.contact)>s.range*s.range||distance<1e-6||projected<s.edge*distance)continue;
            }else{
                if(projected<0||projected>s.range||lateral*lateral+vertical*vertical>.64+1e-12)continue;
            }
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
    private void clear(){pending=null;lastOwner=null;count=0;lastFire=-1;}
    private void purge(int tick){if(lastFire>=0&&tick-lastFire>=DECAY){count=0;lastFire=-1;}}
    private Result out(State s){return new Result(s,count,0,null,0);}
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
            var s=a==null?null:shape(a.mage,tick);
            if(s==null){
                if(a==null||!activeRoot(a.mage,tick)||(lastOwner!=null&&!scope(lastOwner,a.mage)))clear();
                return out(State.STALE);
            }
            if(lastOwner!=null&&!scope(lastOwner,a.mage))clear();
            lastOwner=a.mage;
            if(step==Step.VENT&&(s!=saved.shape||saved.caster.fx!=a.mage.fx||saved.caster.fz!=a.mage.fz
                ||!sameGear(saved.caster.weapon,a.mage.weapon)||!scope(saved.caster,a.mage)))
                return out(State.STALE);
            var first=step==Step.VENT?scan(a,s):null;
            var b=host.current(owner,tick,step);
            if(b==null||shape(b.mage,tick)!=s||!exact(a.mage,b.mage)){clear();return out(State.STALE);}
            if(stopped)return out(State.OFF);
            if(step==Step.IMPACT){
                if(!hit(a.earned,a.mage,tick)||!hit(b.earned,b.mage,tick)||!sameHit(a.earned,b.earned))return out(State.INVALID);
                if(hitIds.contains(b.earned.cast))return out(State.REPLAY);
                if(hitIds.size()>=65536){clear();stopped=true;return out(State.OFF);}
                hitIds.add(b.earned.cast);
                lastFire=tick;count=Math.min(3,count+1);
                return out(State.HEATED);
            }
            if(step==Step.AIM){pending=new Pending(b.mage,s,id,tick+CAST);return new Result(State.WINDUP,count,0,s,0);}
            var last=scan(b,s);
            if(!sameScan(first,last))return out(State.STALE);
            int consumed=count;
            var plan=new Plan(owner,saved.cast,s,consumed,List.copyOf(last.values()));
            try{
                var status=host.ventOnce(b,plan);
                if(status==Commit.REFUSED)return out(State.STALE);
                if(status==Commit.APPLIED){
                    count=0;lastFire=-1;ready=tick+COOLDOWN;
                    return new Result(State.CONSUMED,0,consumed,s,last.size());
                }
            }catch(RuntimeException ambiguous){/* committed miss/hit could already have consumed the entire window */}
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
