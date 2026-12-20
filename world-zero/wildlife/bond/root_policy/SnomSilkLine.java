package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F023 virtual Silk Line and exact native crossing planner. Never places blocks or changes collision. */
final class SnomSilkLine {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=7,LIFETIME=120,COOLDOWN=160,REARM=80;
    static final double MAX_ANCHOR=9,MAX_LENGTH=5,HALF_WIDTH=.5;
    enum Affinity { ICE, BUG, OTHER }
    enum Kind { NORMAL, SUSCEPTIBLE_ELITE, BOSS, PLAYER, ALLY, OTHER }
    enum Step { AIM, FINISH, CROSS }
    enum Status { OFF, INVALID, REPLAY, STALE, NOT_READY, AIMING, LAID, NO_EFFECT, SLOWED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Pair(V a,V b) {}
    record Mage(Read root,PlayerClass role,Affinity affinity,UUID snom,Object bond,Object profile,Object life,Object room,
                V eye,boolean alive) {}
    record Motion(UUID id,Object action,UUID creature,Object entity,Object room,Kind kind,V from,V to,float radius,
                  float height,int tick,boolean admittedHostile,boolean continuousNativeSweep) {}
    record Frame(Mage mage,Pair chosen,Motion motion) {}
    /** Both anchors and full width must come from the current loaded authoritative world. */
    record Geometry(Object evaluator,Object world,Object room,Pair line,int tick,boolean loaded,boolean legal,
                    boolean unobstructedEnds,boolean wholeLaneClear) {}
    record Line(long generation,Pair ends,int expires) {}
    record Plan(UUID owner,Line line,Motion target,int slowPercent,int duration) {}
    record Result(Status status,Line line,int slowPercent,int duration) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Geometry validateGeometry(Mage mage,Pair ends,int tick);
        /** Atomic, same crossing and target, applies only specified eligible slow without stacking Silk Line/Rime Stitch. */
        Commit slowOnce(Frame exact,Plan plan);
    }
    private record Pending(Mage scope,Pair endpoints,int due) {}
    private record Active(Mage scope,Line line) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashMap<UUID,Integer> rearms=new HashMap<>();
    private final HashSet<UUID> crossings=new HashSet<>();
    private Pending pending;
    private Active active;
    private long serial=-1;
    private int lastTick=-1,ready;
    private boolean busy,stopped;

    private SnomSilkLine(RootBondPolicy roots,Object server,UUID owner,Host host) {
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static SnomSilkLine candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                    Path source)throws IOException {
        if(!on)return new SnomSilkLine(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||source==null)
            throw new IllegalArgumentException("missing private F023 scope");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F023");
        return new SnomSilkLine(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Mage m,int tick){
        if(m==null||m.root==null||m.root.server()!=server||!owner.equals(m.root.account())||m.role!=PlayerClass.MAGE
            ||(m.affinity!=Affinity.ICE&&m.affinity!=Affinity.BUG)||!id(m.snom)||m.bond==null||m.profile==null||m.life==null
            ||m.room==null||m.eye==null||!m.eye.valid()||!m.alive||!"cobblemon:snom".equals(m.root.species()))return false;
        var d=roots.assess(m.role,tick,m.snom,m.root,m.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F023".equals(d.family());
    }
    private static boolean scope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.snom.equals(b.snom)
            &&a.role==b.role&&a.affinity==b.affinity&&a.bond==b.bond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Mage a,Mage b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private static boolean pair(Pair p){
        return p!=null&&p.a!=null&&p.b!=null&&p.a.valid()&&p.b.valid()&&p.a.y()==p.b.y()
            &&p.a.distance2(p.b)>1e-12&&p.a.distance2(p.b)<=MAX_LENGTH*MAX_LENGTH;
    }
    private static boolean reach(Mage m,Pair p){
        return pair(p)&&m.eye.distance2(p.a)<=MAX_ANCHOR*MAX_ANCHOR&&m.eye.distance2(p.b)<=MAX_ANCHOR*MAX_ANCHOR;
    }
    private static boolean geometry(Geometry g,Mage m,Pair p,int tick,boolean aiming){
        return g!=null&&g.evaluator!=null&&g.world==m.root.world()&&g.room==m.room&&p.equals(g.line)&&g.tick==tick
            &&g.loaded&&g.legal&&g.wholeLaneClear&&(!aiming||g.unobstructedEnds);
    }
    private static boolean sameGeometry(Geometry a,Geometry b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room;
    }
    private boolean validMotion(Motion v,Mage m,int tick){
        return v!=null&&id(v.id)&&v.action!=null&&id(v.creature)&&v.entity!=null&&v.entity!=m.root.player()
            &&v.entity!=m.root.pokemon()&&!owner.equals(v.creature)&&!m.snom.equals(v.creature)&&v.room==m.room
            &&(v.kind==Kind.NORMAL||v.kind==Kind.SUSCEPTIBLE_ELITE)&&v.from!=null&&v.to!=null&&v.from.valid()&&v.to.valid()
            &&Float.isFinite(v.radius)&&v.radius>0&&v.radius<=2&&Float.isFinite(v.height)&&v.height>0&&v.height<=4
            &&v.from.distance2(v.to)>0&&v.tick==tick&&v.admittedHostile&&v.continuousNativeSweep;
    }
    private static boolean exactMotion(Motion a,Motion b){
        return a.equals(b)&&a.action==b.action&&a.entity==b.entity&&a.room==b.room;
    }
    private static double point(V point,V a,V b){
        double dx=b.x()-a.x(),dz=b.z()-a.z(),l=dx*dx+dz*dz;
        double t=l==0?0:Math.max(0,Math.min(1,((point.x()-a.x())*dx+(point.z()-a.z())*dz)/l));
        double x=point.x()-a.x()-t*dx,z=point.z()-a.z()-t*dz;
        return x*x+z*z;
    }
    private static double between(V a,V b,V c,V d){
        double ux=b.x()-a.x(),uz=b.z()-a.z(),vx=d.x()-c.x(),vz=d.z()-c.z(),wx=c.x()-a.x(),wz=c.z()-a.z();
        double divisor=ux*vz-uz*vx;
        if(divisor!=0){
            double t=(wx*vz-wz*vx)/divisor,q=(wx*uz-wz*ux)/divisor;
            if(t>=0&&t<=1&&q>=0&&q<=1)return 0;
        }
        return Math.min(Math.min(point(a,c,d),point(b,c,d)),Math.min(point(c,a,b),point(d,a,b)));
    }
    private static V along(V a,V b,double t){
        return new V(a.x()+(b.x()-a.x())*t,a.y()+(b.y()-a.y())*t,a.z()+(b.z()-a.z())*t);
    }
    private static boolean enters(Pair p,Motion v){
        double radius=HALF_WIDTH+v.radius,height=p.a.y(),dy=v.to.y()-v.from.y();
        boolean initiallyAtHeight=v.from.y()<=height&&v.from.y()+v.height>=height;
        if(initiallyAtHeight&&point(v.from,p.a,p.b)<=radius*radius)return false;
        double t0=0,t1=1;
        if(dy==0){if(!initiallyAtHeight)return false;}
        else {
            double a=(height-v.from.y())/dy,b=(height-v.height-v.from.y())/dy;
            t0=Math.max(0,Math.min(a,b));t1=Math.min(1,Math.max(a,b));
            if(t0>t1)return false;
        }
        return between(along(v.from,v.to,t0),along(v.from,v.to,t1),p.a,p.b)<=radius*radius;
    }
    private static Result no(Status s){return new Result(s,null,0,0);}
    Result dispatch(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return no(Status.INVALID);
        if(id<0||id<=serial)return no(Status.REPLAY);
        serial=id;lastTick=tick;
        if(pending!=null&&tick>pending.due)pending=null;
        if(active!=null&&tick>=active.line.expires)active=null;
        if(step==Step.CROSS&&active==null)return no(Status.NO_EFFECT);
        if(step==Step.AIM&&(pending!=null||tick<ready))return no(Status.NOT_READY);
        if(step==Step.FINISH&&(pending==null||tick!=pending.due))return no(Status.NOT_READY);
        var saved=pending;if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.mage,tick)){active=null;pending=null;return no(Status.STALE);}
            if(active!=null&&!scope(active.scope,a.mage))active=null;
            if(saved!=null&&!scope(saved.scope,a.mage))return no(Status.STALE);
            if(step==Step.CROSS&&active==null)return no(Status.NO_EFFECT);
            Pair p=step==Step.AIM?a.chosen:step==Step.FINISH?saved.endpoints:active.line.ends;
            boolean placing=step!=Step.CROSS;
            if(!pair(p)||(placing&&!reach(a.mage,p)))return no(Status.INVALID);
            if(!placing&&!validMotion(a.motion,a.mage,tick))return no(Status.NO_EFFECT);
            if(!placing){
                if(crossings.contains(a.motion.id))return no(Status.REPLAY);
                if(crossings.size()>=65536){stopped=true;return no(Status.OFF);}
                crossings.add(a.motion.id);
                if(tick<rearms.getOrDefault(a.motion.creature,0)||!enters(p,a.motion))return no(Status.NO_EFFECT);
            }
            var ga=host.validateGeometry(a.mage,p,tick);
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.mage,tick)||!same(a.mage,b.mage)){active=null;return no(Status.STALE);}
            var gb=host.validateGeometry(b.mage,p,tick);
            if(stopped)return no(Status.OFF);
            if(!geometry(ga,a.mage,p,tick,placing)||!geometry(gb,b.mage,p,tick,placing)||!sameGeometry(ga,gb)){
                if(!placing)active=null;
                return no(Status.STALE);
            }
            if(step==Step.AIM){
                if(!p.equals(b.chosen))return no(Status.STALE);
                pending=new Pending(b.mage,p,tick+CAST);return no(Status.AIMING);
            }
            if(step==Step.FINISH){
                var line=new Line(id,p,tick+LIFETIME);active=new Active(b.mage,line);ready=tick+COOLDOWN;
                return new Result(Status.LAID,line,0,0);
            }
            if(!validMotion(b.motion,b.mage,tick)||!exactMotion(a.motion,b.motion))return no(Status.STALE);
            var line=active.line;
            var plan=new Plan(owner,line,b.motion,b.motion.kind==Kind.NORMAL?15:8,b.motion.kind==Kind.NORMAL?40:20);
            try{
                var out=host.slowOnce(b,plan);
                if(out==Commit.REFUSED)return no(Status.NO_EFFECT);
                if(out==Commit.APPLIED){
                    rearms.put(b.motion.creature,tick+REARM);
                    return new Result(Status.SLOWED,line,plan.slowPercent,plan.duration);
                }
            }catch(RuntimeException ambiguous){/* No repeat or lingering line after an uncertain write. */}
            active=null;pending=null;stopped=true;
            return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){active=null;pending=null;return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){active=null;pending=null;stopped=true;}}
}
