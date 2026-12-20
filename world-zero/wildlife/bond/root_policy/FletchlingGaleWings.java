package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF Zapdos F042 real ground movement and two skills; no flight, teleport, permanent initiative, or native writer. */
final class FletchlingGaleWings {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String ANKLETS="origins_signature:f042/crosswind_anklets";
    static final int GALE_CD=160,PASS_LIFE=80;
    enum Skill { PECK(4,100,11), PASS(8,300,12);
        final int cast,cd,range;Skill(int t,int d,int r){cast=t;cd=d;range=r;}
    }
    enum Affinity { NORMAL, FLYING, OTHER }
    enum Step { AIM, FIRE }
    enum Tier { BASE, GALE_PECK, MATCHED_PASS }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, WINDUP, HIT, MISS, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    record Feet(String key,UUID instance,UUID generation,UUID owner,Object equipped,boolean verified) {}
    record Hunter(Read root,PlayerClass role,Affinity affinity,UUID fletchling,Object bond,Object profile,Object life,
                  Object room,V eye,boolean alive,boolean slotKnown,Feet feet) {}
    record Victim(UUID id,Object actor,Object room,V hit,boolean admittedHostile,boolean alive) {}
    record Frame(Hunter hunter,Victim target) {}
    record Route(Object evaluator,Object actor,Object life,Object room,int began,int end,int sampled,
                 double voluntaryDistance,boolean continuous,boolean allGround,boolean disqualifiedMovement) {}
    record Ray(Object evaluator,Object observer,Object room,Object target,V eye,V point,int tick,boolean loaded,
               boolean visible,boolean first) {}
    record Plan(UUID owner,long cast,Skill skill,Frame exact,Tier tier) {}
    record Result(State state,int due,Tier tier) {}
    interface Host {
        Frame current(UUID owner,int tick,Step p,Skill skill);
        Ray inspect(Frame f,int tick);
        Route voluntaryNativeRoute(Frame f,int earliest,int tick);
        /** One exact first native hit/miss; tier cannot cause a second projectile or passive. */
        Commit attackOnce(Plan exact);
    }
    private record Pending(Frame aim,long cast,Skill s,int due) {}
    private record Peck(Frame owner,int tick) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private Peck lastPeck;
    private long serial=-1;
    private int lastTick=-1,peckReady,passReady,galeReady;
    private boolean busy,stopped;
    private FletchlingGaleWings(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static FletchlingGaleWings candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                           Path catalog)throws IOException{
        if(!on)return new FletchlingGaleWings(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F042 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F042");
        return new FletchlingGaleWings(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick,Skill s){
        if(f==null||f.hunter==null||f.hunter.root==null||f.hunter.root.server()!=server||!owner.equals(f.hunter.root.account()))return false;
        var h=f.hunter;var t=f.target;
        if(h.role!=PlayerClass.HUNTER||(h.affinity!=Affinity.NORMAL&&h.affinity!=Affinity.FLYING)||!id(h.fletchling)
            ||h.bond==null||h.life==null||h.profile==null||h.room==null||h.eye==null||!h.eye.valid()||!h.alive||!h.slotKnown
            ||!"cobblemon:fletchling".equals(h.root.species())||t==null||!id(t.id)||t.actor==null||t.room!=h.room
            ||t.actor==h.root.player()||t.actor==h.root.pokemon()||owner.equals(t.id)||h.fletchling.equals(t.id)
            ||t.hit==null||!t.hit.valid()||!t.admittedHostile||!t.alive||h.eye.distance2(t.hit)>s.range*s.range)return false;
        var d=roots.assess(h.role,tick,h.fletchling,h.root,h.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F042".equals(d.family());
    }
    private boolean gear(Feet g){
        return g!=null&&ANKLETS.equals(g.key)&&id(g.instance)&&id(g.generation)&&owner.equals(g.owner)&&g.equipped!=null&&g.verified;
    }
    private static boolean sameGear(Feet a,Feet b){return a==null||b==null?a==b:a.equals(b)&&a.equipped==b.equipped;}
    private static boolean scope(Hunter a,Hunter b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.fletchling.equals(b.fletchling)
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean target(Victim a,Victim b){return a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean exact(Frame a,Frame b){
        return a.hunter.root.same(b.hunter.root)&&scope(a.hunter,b.hunter)&&sameGear(a.hunter.feet,b.hunter.feet)
            &&a.hunter.eye.equals(b.hunter.eye)&&target(a.target,b.target)&&a.target.equals(b.target);
    }
    private static boolean ray(Ray r,Frame f,int tick){
        return r!=null&&r.evaluator!=null&&r.observer==f.hunter.root.player()&&r.room==f.hunter.room&&r.target==f.target.actor
            &&f.hunter.eye.equals(r.eye)&&f.target.hit.equals(r.point)&&tick==r.tick&&r.loaded&&r.visible&&r.first;
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.observer==b.observer&&a.room==b.room&&a.target==b.target;
    }
    private static boolean route(Route r,Hunter h,int earliest,int tick,double min){
        return r!=null&&r.evaluator!=null&&r.actor==h.root.player()&&r.life==h.life&&r.room==h.room
            &&r.began>=Math.max(0,earliest)&&r.began<r.end&&r.end<=tick&&r.sampled==tick&&Double.isFinite(r.voluntaryDistance)
            &&r.voluntaryDistance>=min&&r.continuous&&r.allGround&&!r.disqualifiedMovement;
    }
    private static boolean sameRoute(Route a,Route b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&a.life==b.life&&a.room==b.room;
    }
    private void clear(){pending=null;lastPeck=null;}
    private static Result out(State s){return new Result(s,-1,null);}
    Result cast(long id,int tick,Step step,Skill skill){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return out(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-300||step==null||skill==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;
        if(lastPeck!=null&&tick-lastPeck.tick>=PASS_LIFE)lastPeck=null;
        if(pending!=null&&tick>pending.due)pending=null;
        var saved=pending;
        if(step==Step.AIM&&(pending!=null||tick<(skill==Skill.PECK?peckReady:passReady)))return out(State.NOT_READY);
        if(step==Step.FIRE&&(saved==null||saved.s!=skill||saved.due!=tick))return out(State.NOT_READY);
        if(step==Step.FIRE)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step,skill);
            if(!valid(a,tick,skill))return out(State.STALE);
            if(lastPeck!=null&&!scope(lastPeck.owner.hunter,a.hunter))lastPeck=null;
            if(saved!=null&&(!scope(saved.aim.hunter,a.hunter)||!target(saved.aim.target,a.target)))return out(State.STALE);
            var ra=host.inspect(a,tick);
            boolean stocked=step==Step.FIRE&&skill==Skill.PECK&&tick>=galeReady;
            boolean matching=step==Step.FIRE&&skill==Skill.PASS&&lastPeck!=null&&target(lastPeck.owner.target,a.target);
            boolean shortRun=stocked&&gear(a.hunter.feet)&&sameGear(saved.aim.hunter.feet,a.hunter.feet);
            boolean suspectGear=stocked&&a.hunter.feet!=null&&ANKLETS.equals(a.hunter.feet.key)&&!gear(a.hunter.feet);
            int since=matching?lastPeck.tick:tick-(shortRun?30:40);
            var ma=(stocked&&!suspectGear||matching)?host.voluntaryNativeRoute(a,since,tick):null;
            var b=host.current(owner,tick,step,skill);
            if(!valid(b,tick,skill)||!exact(a,b)){clear();return out(State.STALE);}
            var rb=host.inspect(b,tick);
            if(stopped)return out(State.OFF);
            if(!ray(ra,a,tick)||!ray(rb,b,tick)||!sameRay(ra,rb))return out(State.STALE);
            if(step==Step.AIM){pending=new Pending(b,id,skill,tick+skill.cast);return new Result(State.WINDUP,pending.due,null);}
            var mb=(stocked&&!suspectGear||matching)?host.voluntaryNativeRoute(b,since,tick):null;
            if(stopped)return out(State.OFF);
            double min=matching?2:shortRun?2.5:3;
            boolean qualifies=route(ma,a.hunter,since,tick,min)&&route(mb,b.hunter,since,tick,min)
                &&sameRoute(ma,mb)&&mb.evaluator!=rb.evaluator;
            Tier tier=(matching&&qualifies)?Tier.MATCHED_PASS:(stocked&&qualifies)?Tier.GALE_PECK:Tier.BASE;
            try{
                var c=host.attackOnce(new Plan(owner,saved.cast,skill,b,tier));
                if(c==Commit.REFUSED)return out(State.STALE);
                if(c==Commit.HIT||c==Commit.MISS){
                    if(skill==Skill.PECK)peckReady=tick+skill.cd;
                    else passReady=tick+skill.cd;
                    if(c==Commit.MISS)return out(State.MISS);
                    if(skill==Skill.PECK){lastPeck=new Peck(b,tick);if(tier==Tier.GALE_PECK)galeReady=tick+GALE_CD;}
                    else if(tier==Tier.MATCHED_PASS)lastPeck=null;
                    return new Result(State.HIT,-1,tier);
                }
            }catch(RuntimeException ambiguous){/* one potentially applied attack must not be attempted again */}
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
