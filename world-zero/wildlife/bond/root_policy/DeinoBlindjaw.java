package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F068 Blindjaw timing; no x-ray, auto-lock, aggro, boss CC or native damage callback. */
final class DeinoBlindjaw {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String CESTUS="origins_signature:f068/hewjaw_cestus";
    static final int READ_ICD=200,READ_LIFE=100,SHORTEN=3;
    enum Skill { PROBE(7,80,2.8), CLAMP(11,160,3);
        final int cast,cd;final double range;Skill(int cast,int cd,double range){this.cast=cast;this.cd=cd;this.range=range;} }
    enum Affinity { DARK, DRAGON, OTHER }
    enum Kind { NORMAL, SUSCEPTIBLE_ELITE, BOSS, OTHER }
    enum Step { AIM, FINISH }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, HIT, MISS, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object equipped,boolean verified) {}
    record Warrior(Read root,PlayerClass role,Affinity affinity,UUID deino,Object bond,Object profile,Object life,Object room,
                   V feet,V eye,double fx,double fz,boolean alive,boolean known,Weapon weapon) {}
    record Victim(UUID id,Object actor,Object room,V aim,Kind kind,boolean living,boolean admitted) {}
    record Frame(Warrior warrior,Victim victim) {}
    record Contact(Object authority,Object caster,Object target,Object room,V from,V to,int tick,boolean loaded,
                   boolean visible,boolean first,boolean frontal) {}
    record Still(Object authority,Object caster,Object life,Object room,long cast,int start,int until,
                 boolean continuouslyStationary,boolean movementObserved) {}
    record Plan(UUID owner,long cast,Frame exact,Skill skill,boolean shortened,boolean usedExtension,int slow,int duration) {}
    record Result(State state,int due,boolean accelerated,boolean extension,int slow) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step,Skill skill);
        Contact inspect(Frame f,int tick);
        Still standing(Frame f,long cast,int start,int tick);
        Commit attackOnce(Plan p);
    }
    private record Reading(Victim who,int until) {}
    private record Pending(Frame target,Skill skill,long cast,int start,int due,boolean shortened,boolean readyGear) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashMap<UUID,Integer> recent=new HashMap<>();
    private Pending pending;
    private Reading read;
    private Warrior actor;
    private long serial=-1;
    private int lastTick=-1,probeReady,clampReady;
    private boolean busy,stopped;
    private DeinoBlindjaw(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static DeinoBlindjaw candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new DeinoBlindjaw(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F068 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F068");
        return new DeinoBlindjaw(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick){
        if(f==null||f.warrior==null||f.warrior.root==null||f.warrior.root.server()!=server||!owner.equals(f.warrior.root.account()))
            return false;
        var w=f.warrior;var t=f.victim;
        if(w.role!=PlayerClass.WARRIOR||(w.affinity!=Affinity.DRAGON&&w.affinity!=Affinity.DARK)||!id(w.deino)||w.bond==null
            ||w.profile==null||w.life==null||w.room==null||w.feet==null||!w.feet.valid()||w.eye==null||!w.eye.valid()
            ||!w.alive||!w.known||!"cobblemon:deino".equals(w.root.species())||t==null||!id(t.id)||t.actor==null
            ||t.actor==w.root.player()||t.actor==w.root.pokemon()||owner.equals(t.id)||w.deino.equals(t.id)||t.room!=w.room
            ||t.aim==null||!t.aim.valid()||t.kind==null||!t.living||!t.admitted)return false;
        double n=Math.hypot(w.fx,w.fz);
        if(!Double.isFinite(n)||Math.abs(n-1)>1e-6)return false;
        var d=roots.assess(w.role,tick,w.deino,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F068".equals(d.family());
    }
    private boolean gear(Weapon x){
        return x!=null&&CESTUS.equals(x.key)&&id(x.instance)&&id(x.generation)&&owner.equals(x.owner)&&x.equipped!=null&&x.verified;
    }
    private static boolean sameGear(Weapon a,Weapon b){return a==null||b==null?a==b:a.equals(b)&&a.equipped==b.equipped;}
    private static boolean scope(Warrior a,Warrior b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.deino.equals(b.deino)&&a.affinity==b.affinity
            &&a.bond==b.bond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean sameVictim(Victim a,Victim b){return a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean exact(Frame a,Frame b){
        return a.warrior.root.same(b.warrior.root)&&scope(a.warrior,b.warrior)&&a.warrior.feet.equals(b.warrior.feet)
            &&a.warrior.eye.equals(b.warrior.eye)&&a.warrior.fx==b.warrior.fx&&a.warrior.fz==b.warrior.fz
            &&sameGear(a.warrior.weapon,b.warrior.weapon)&&sameVictim(a.victim,b.victim)&&a.victim.equals(b.victim);
    }
    private static boolean ray(Contact c,Frame f,int tick){
        return c!=null&&c.authority!=null&&c.caster==f.warrior.root.player()&&c.target==f.victim.actor
            &&c.room==f.warrior.room&&f.warrior.eye.equals(c.from)&&f.victim.aim.equals(c.to)&&c.tick==tick
            &&c.loaded&&c.visible&&c.first&&c.frontal;
    }
    private static boolean sameRay(Contact a,Contact b){
        return a.equals(b)&&a.authority==b.authority&&a.caster==b.caster&&a.target==b.target&&a.room==b.room;
    }
    private static boolean frontal(Frame f,Skill s){
        double dx=f.victim.aim.x()-f.warrior.eye.x(),dz=f.victim.aim.z()-f.warrior.eye.z();
        return Math.hypot(dx,dz)>1e-6&&(dx*f.warrior.fx+dz*f.warrior.fz)>=Math.hypot(dx,dz)*(s==Skill.PROBE?Math.cos(Math.toRadians(22.5)):0);
    }
    private static boolean stationary(Still s,Frame f,Pending p,int tick){
        var w=f.warrior;
        return s!=null&&s.authority!=null&&s.caster==w.root.player()&&s.life==w.life&&s.room==w.room
            &&s.cast==p.cast&&s.start==p.start&&s.until==tick&&s.continuouslyStationary&&!s.movementObserved;
    }
    private static boolean sameStill(Still a,Still b){
        return a.equals(b)&&a.authority==b.authority&&a.caster==b.caster&&a.life==b.life&&a.room==b.room;
    }
    private void clear(){pending=null;read=null;actor=null;recent.clear();}
    private static Result out(State s){return new Result(s,-1,false,false,0);}
    Result bite(long serialId,int tick,Step step,Skill skill){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return out(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-READ_ICD||step==null||skill==null)return out(State.INVALID);
        if(serialId<0||serialId<=serial)return out(State.REPLAY);
        serial=serialId;lastTick=tick;
        recent.values().removeIf(t->tick>=t);
        if(read!=null&&tick>=read.until)read=null;
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<(skill==Skill.PROBE?probeReady:clampReady)))return out(State.NOT_READY);
        var saved=pending;
        if(step==Step.FINISH&&(saved==null||saved.skill!=skill||tick!=saved.due))return out(State.NOT_READY);
        if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step,skill);
            if(!valid(a,tick))return out(State.STALE);
            if(actor!=null&&!scope(actor,a.warrior))clear();
            actor=a.warrior;
            if(!frontal(a,skill)||(saved!=null&&(!scope(saved.target.warrior,a.warrior)||!sameVictim(saved.target.victim,a.victim))))
                return out(State.STALE);
            var fa=host.inspect(a,tick);
            var sa=step==Step.FINISH&&saved.readyGear&&a.warrior.eye.distance2(a.victim.aim)>skill.range*skill.range
                ?host.standing(a,saved.cast,saved.start,tick):null;
            var b=host.current(owner,tick,step,skill);
            if(!valid(b,tick)||!exact(a,b)){clear();return out(State.STALE);}
            var fb=host.inspect(b,tick);
            if(stopped)return out(State.OFF);
            if(!ray(fa,a,tick)||!ray(fb,b,tick)||!sameRay(fa,fb))return out(State.STALE);
            double distance=b.warrior.eye.distance2(b.victim.aim);
            if(step==Step.AIM){
                boolean ext=skill==Skill.CLAMP&&gear(b.warrior.weapon);
                double reach=skill.range+(ext?.5:0);
                if(distance>reach*reach)return out(State.STALE);
                boolean fast=read!=null&&sameVictim(read.who,b.victim);
                if(fast)read=null;
                pending=new Pending(b,skill,serialId,tick,tick+(fast?Math.max(4,skill.cast-SHORTEN):skill.cast),fast,ext);
                return new Result(State.WINDUP,pending.due,fast,false,0);
            }
            boolean above=distance>skill.range*skill.range;
            if(above){
                if(skill!=Skill.CLAMP||!saved.readyGear||!gear(b.warrior.weapon)||!sameGear(saved.target.warrior.weapon,b.warrior.weapon)
                    ||distance>3.5*3.5)return out(State.STALE);
                var sb=host.standing(b,saved.cast,saved.start,tick);
                if(stopped)return out(State.OFF);
                if(!stationary(sa,a,saved,tick)||!stationary(sb,b,saved,tick)||!sameStill(sa,sb))return out(State.STALE);
            }
            int slow=skill==Skill.PROBE?0:b.victim.kind==Kind.NORMAL?30:b.victim.kind==Kind.SUSCEPTIBLE_ELITE?15:0;
            int duration=slow==30?40:slow==15?20:0;
            try{
                var s=host.attackOnce(new Plan(owner,saved.cast,b,skill,saved.shortened,above,slow,duration));
                if(s==Commit.REFUSED)return out(State.STALE);
                if(s==Commit.HIT||s==Commit.MISS){
                    if(skill==Skill.PROBE)probeReady=tick+skill.cd;else clampReady=tick+skill.cd;
                    if(s==Commit.MISS)return out(State.MISS);
                    if(!recent.containsKey(b.victim.id)){
                        recent.put(b.victim.id,tick+READ_ICD);
                        read=new Reading(b.victim,tick+READ_LIFE);
                    }
                    return new Result(State.HIT,-1,saved.shortened,above,slow);
                }
            }catch(RuntimeException ambiguous){/* no second attack after uncertain mutation */}
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
