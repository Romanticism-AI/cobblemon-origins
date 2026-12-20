package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F047 owned unsolid Polar Pin plus Magnet Pull trace classification, not magnetism or a world writer. */
final class MagnemitePolarTrace {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=5,CD=80,LIFE=240,MAGNET_CD=140;
    private static final double POINT_EPS2=1e-12;
    enum Affinity { ELECTRIC, STEEL, OTHER }
    enum Phase { AIM, PIN, TRACE }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, WINDUP, PLACED, BASE, QUALIFIED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Mage(Read root,PlayerClass role,Affinity affinity,UUID magnemite,Object bond,Object life,Object profile,
                Object room,V eye,boolean alive) {}
    record Spell(UUID id,Object action,Object caster,Object target,UUID targetId,Object room,int tick,V contact,
                 boolean authorizedDirect,boolean pending,boolean firstControlledHostile) {}
    record Frame(Mage mage,V heading,Spell direct) {}
    record Place(Object evaluator,Object world,Object room,V exact,int tick,boolean loaded,boolean placeable,boolean visible) {}
    record PathSample(Object evaluator,Object world,Object room,Object action,int tick,List<V> points,
                      boolean everyLegLoadedClear,boolean completeActualTrajectory) {}
    record Pole(long id,V at,int expires) {}
    record Plan(UUID owner,Frame exact,PathSample actual,List<Pole> poles) {}
    record Result(State state,List<Pole> current) {}
    interface Host {
        Frame current(UUID owner,int tick,Phase phase);
        /** Probe with loaded terrain; stillValid for an existing non-solid marker, visible only required for placement. */
        Place point(Mage exact,V at,int tick);
        /** Independent authoritative actual attack trajectory; not custom client provided waypoint data. */
        PathSample trace(Frame exact,int tick);
        Commit settleMagnetPullOnce(Plan exact);
    }
    private record Pending(Mage caster,V at,int due,long issue) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final ArrayList<Pole> poles=new ArrayList<>(2);
    private final HashSet<UUID> traceIds=new HashSet<>();
    private Mage previous;
    private Pending pending;
    private long sequence=-1;
    private int lastTick=-1,pinReady,magnetReady;
    private boolean busy,stopped;
    private MagnemitePolarTrace(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static MagnemitePolarTrace candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                           Path catalog)throws IOException{
        if(!on)return new MagnemitePolarTrace(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F047 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F047");
        return new MagnemitePolarTrace(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Mage m,int tick){
        if(m==null||m.root==null||m.root.server()!=server||!owner.equals(m.root.account())||m.role!=PlayerClass.MAGE
            ||(m.affinity!=Affinity.ELECTRIC&&m.affinity!=Affinity.STEEL)||!id(m.magnemite)||m.bond==null||m.life==null
            ||m.profile==null||m.room==null||m.eye==null||!m.eye.valid()||!m.alive||!"cobblemon:magnemite".equals(m.root.species()))
            return false;
        var d=roots.assess(m.role,tick,m.magnemite,m.root,m.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F047".equals(d.family());
    }
    private static boolean scope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.magnemite.equals(b.magnemite)
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean exact(Mage a,Mage b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private static boolean point(Place p,Mage m,V at,int tick,boolean aim){
        return p!=null&&p.evaluator!=null&&p.world==m.root.world()&&p.room==m.room&&at.equals(p.exact)&&p.tick==tick
            &&p.loaded&&p.placeable&&(!aim||p.visible);
    }
    private static boolean samePoint(Place a,Place b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room;
    }
    private boolean direct(Frame f,int tick){
        var h=f.direct;var m=f.mage;
        return h!=null&&id(h.id)&&h.action!=null&&h.caster==m.root.player()&&h.target!=null&&h.target!=h.caster
            &&h.target!=m.root.pokemon()&&id(h.targetId)&&!h.targetId.equals(owner)&&!h.targetId.equals(m.magnemite)
            &&h.room==m.room&&h.contact!=null&&h.contact.valid()&&h.tick==tick&&h.authorizedDirect&&h.pending&&h.firstControlledHostile;
    }
    private static boolean sameSpell(Spell a,Spell b){
        return a.equals(b)&&a.action==b.action&&a.caster==b.caster&&a.target==b.target&&a.room==b.room;
    }
    private static PathSample normalized(PathSample p,Frame f,int tick){
        var s=f.direct;
        if(p==null||p.evaluator==null||p.evaluator==s.action||p.world!=f.mage.root.world()||p.room!=s.room
            ||p.action!=s.action||p.tick!=tick||!p.everyLegLoadedClear||!p.completeActualTrajectory
            ||p.points==null||p.points.size()<2||p.points.size()>64)return null;
        var points=List.copyOf(p.points);
        if(!f.mage.eye.equals(points.getFirst())||!s.contact.equals(points.getLast()))return null;
        for(var x:points)if(!x.valid())return null;
        return new PathSample(p.evaluator,p.world,p.room,p.action,p.tick,points,p.everyLegLoadedClear,p.completeActualTrajectory);
    }
    private static boolean samePath(PathSample a,PathSample b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room&&a.action==b.action;
    }
    private static boolean crosses(List<V> path,V p){
        for(int i=1;i<path.size();i++){
            var a=path.get(i-1);var b=path.get(i);
            double dx=b.x()-a.x(),dy=b.y()-a.y(),dz=b.z()-a.z(),length=dx*dx+dy*dy+dz*dz;
            if(length==0)continue;
            double t=((p.x()-a.x())*dx+(p.y()-a.y())*dy+(p.z()-a.z())*dz)/length;
            if(t<0||t>1)continue;
            double u=p.x()-a.x()-t*dx,v=p.y()-a.y()-t*dy,w=p.z()-a.z()-t*dz;
            if(u*u+v*v+w*w<=POINT_EPS2)return true;
        }
        return false;
    }
    private void clear(){pending=null;poles.clear();previous=null;}
    private Result out(State s){return new Result(s,List.copyOf(poles));}
    Result update(long id,int tick,Phase phase){
        if(roots==null||busy||stopped||Thread.currentThread()!=worker)return new Result(State.OFF,List.of());
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-LIFE||phase==null)return out(State.INVALID);
        if(id<0||id<=sequence)return out(State.REPLAY);
        sequence=id;lastTick=tick;poles.removeIf(p->tick>=p.expires);
        if(pending!=null&&tick>pending.due)pending=null;
        var saved=pending;
        if(phase==Phase.AIM&&(pending!=null||tick<pinReady))return out(State.NOT_READY);
        if(phase==Phase.PIN&&(saved==null||tick!=saved.due))return out(State.NOT_READY);
        if(phase==Phase.PIN)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(a==null||!valid(a.mage,tick)){clear();return out(State.STALE);}
            if(previous!=null&&!scope(previous,a.mage))clear();
            previous=a.mage;
            if(phase==Phase.PIN&&!scope(saved.caster,a.mage))return out(State.STALE);
            if(phase==Phase.TRACE)return resolveTrace(a,tick);
            V at=phase==Phase.AIM?a.heading:saved.at;
            if(at==null||!at.valid()||a.mage.eye.distance2(at)>121)return out(State.INVALID);
            var ra=host.point(a.mage,at,tick);
            var b=host.current(owner,tick,phase);
            if(b==null||!valid(b.mage,tick)||!exact(a.mage,b.mage)){clear();return out(State.STALE);}
            var rb=host.point(b.mage,at,tick);
            if(stopped)return out(State.OFF);
            if(!point(ra,a.mage,at,tick,true)||!point(rb,b.mage,at,tick,true)||!samePoint(ra,rb))return out(State.STALE);
            if(!poles.isEmpty()){
                var end=poles.getLast().at;
                double separation=end.distance2(at);
                if(separation<4||separation>64)return out(State.INVALID);
            }
            if(phase==Phase.AIM){
                if(!at.equals(b.heading))return out(State.STALE);
                pending=new Pending(b.mage,at,tick+CAST,id);return out(State.WINDUP);
            }
            if(poles.size()==2)poles.removeFirst();
            poles.add(new Pole(saved.issue,at,tick+LIFE));pinReady=tick+CD;
            return out(State.PLACED);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    private Result resolveTrace(Frame a,int tick){
        if(!direct(a,tick))return out(State.INVALID);
        if(traceIds.contains(a.direct.id))return out(State.REPLAY);
        if(traceIds.size()>=65536){clear();stopped=true;return out(State.OFF);}
        traceIds.add(a.direct.id);
        if(poles.size()!=2||tick<magnetReady)return out(State.BASE);
        var snapshot=List.copyOf(poles);
        var sites=new ArrayList<Place>(2);
        for(var p:snapshot){
            var info=host.point(a.mage,p.at,tick);
            if(!point(info,a.mage,p.at,tick,false)){poles.remove(p);return out(State.STALE);}
            sites.add(info);
        }
        var route=normalized(host.trace(a,tick),a,tick);
        var b=host.current(owner,tick,Phase.TRACE);
        if(b==null||!valid(b.mage,tick)||!exact(a.mage,b.mage)){clear();return out(State.STALE);}
        if(!direct(b,tick)||!sameSpell(a.direct,b.direct))return out(State.STALE);
        for(int i=0;i<2;i++){
            var p=snapshot.get(i);var confirmation=host.point(b.mage,p.at,tick);
            if(!point(confirmation,b.mage,p.at,tick,false)||!samePoint(sites.get(i),confirmation)){
                poles.remove(p);return out(State.STALE);
            }
        }
        var again=normalized(host.trace(b,tick),b,tick);
        if(stopped)return out(State.OFF);
        if(route==null||again==null||!samePath(route,again))return out(State.STALE);
        if(!crosses(again.points,snapshot.getFirst().at)||!crosses(again.points,snapshot.getLast().at))return out(State.BASE);
        try{
            var commit=host.settleMagnetPullOnce(new Plan(owner,b,again,snapshot));
            if(commit==Commit.REFUSED)return out(State.BASE);
            if(commit==Commit.APPLIED){magnetReady=tick+MAGNET_CD;return out(State.QUALIFIED);}
        }catch(RuntimeException ambiguous){/* cannot retry a possibly enhanced hit */}
        clear();stopped=true;return out(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){stopped=true;clear();}}
}
