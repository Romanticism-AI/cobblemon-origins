package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF Zapdos F040 Driftline/Return Lane. Inert guide and exact per-guide outbound hit exclusions. */
final class DreepyDriftline {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String BOW="origins_signature:f040/drift_reed_bow";
    static final int CAST=7,LIFE=60,OUT_CD=160,RETURN_CD=220;
    enum Skill { DRIFTLINE, RETURN_LANE }
    enum Phase { AIM, FIRE }
    enum Choice { STRAIGHT(0), LEFT(-12), RIGHT(12);
        final int degrees;Choice(int degrees){this.degrees=degrees;} }
    enum Affinity { DRAGON, GHOST, OTHER }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, MARKED, RETURNED, FALLBACK, UNKNOWN }
    record Bow(String key,UUID instance,UUID generation,UUID owner,Object handle,boolean verified) {}
    record Hunter(Read root,PlayerClass role,Affinity affinity,UUID dreepy,Object bond,Object life,Object profile,Object room,
                  V eye,double fx,double fz,boolean alive,boolean slotKnown,Bow hand) {}
    record Lane(V from,V to,double halfWidth) {}
    record Contact(UUID id,Object actor,Object room,V at,boolean living,boolean controlledHostile,boolean visible,boolean loaded) {}
    record Frame(Hunter hunter,Choice choice,Contact firstFallback) {}
    record Survey(Object evaluator,Object world,Object room,Lane lane,int tick,boolean loaded,boolean unobstructed,
                  boolean complete,List<Contact> candidates) {}
    record Guide(long id,V ending,int expires,Set<UUID> outboundHits) {}
    record Plan(UUID owner,long cast,Skill skill,Lane lane,Guide consumedGuide,List<Contact> targets,boolean fallback) {}
    record Settlement(boolean committed,Set<UUID> actual) {}
    record Result(State state,int candidates,int hits,Guide guide) {}
    interface Host {
        Frame current(UUID owner,int tick,Phase phase,Skill skill);
        /** Independently resolve loaded colliders and complete exact per-ray eligible geometry, one direction only. */
        Survey inspect(Frame exact,Lane lane,int tick);
        /** Atomically settle unique actual PvE contact IDs, no damage against the excluded guide mask. */
        Settlement attackOnce(Frame exact,Plan p);
    }
    private record Active(Hunter owner,Guide guide) {}
    private record Pending(Frame aim,Skill skill,long cast,int due,Lane locked,Guide guide) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Active active;
    private Pending pending;
    private long serial=-1;
    private int lastTick=-1,driftReady,returnReady;
    private boolean busy,stopped;
    private DreepyDriftline(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static DreepyDriftline candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new DreepyDriftline(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F040 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F040");
        return new DreepyDriftline(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Hunter h,int tick){
        if(h==null||h.root==null||h.root.server()!=server||!owner.equals(h.root.account())||h.role!=PlayerClass.HUNTER
            ||(h.affinity!=Affinity.DRAGON&&h.affinity!=Affinity.GHOST)||!id(h.dreepy)||h.bond==null||h.life==null||h.profile==null
            ||h.room==null||h.eye==null||!h.eye.valid()||!h.alive||!h.slotKnown||!"cobblemon:dreepy".equals(h.root.species()))return false;
        double mag=Math.hypot(h.fx,h.fz);
        if(!Double.isFinite(mag)||Math.abs(mag-1)>1e-6)return false;
        var d=roots.assess(h.role,tick,h.dreepy,h.root,h.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F040".equals(d.family());
    }
    private boolean bow(Bow b){
        return b!=null&&BOW.equals(b.key)&&id(b.instance)&&id(b.generation)&&owner.equals(b.owner)&&b.handle!=null&&b.verified;
    }
    private static boolean sameBow(Bow a,Bow b){return a==null||b==null?a==b:a.equals(b)&&a.handle==b.handle;}
    private static boolean scope(Hunter a,Hunter b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.dreepy.equals(b.dreepy)&&a.affinity==b.affinity
            &&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean exact(Hunter a,Hunter b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.fx==b.fx&&a.fz==b.fz&&sameBow(a.hand,b.hand);
    }
    private boolean validTarget(Contact c,Hunter h){
        return c!=null&&id(c.id)&&c.actor!=null&&c.actor!=h.root.player()&&c.actor!=h.root.pokemon()&&!owner.equals(c.id)
            &&!h.dreepy.equals(c.id)&&c.room==h.room&&c.at!=null&&c.at.valid()&&c.living&&c.controlledHostile&&c.visible&&c.loaded;
    }
    private static boolean match(Contact a,Contact b){return a!=null&&b!=null&&a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean exactContact(Contact a,Contact b){return match(a,b)&&a.equals(b);}
    private Lane plan(Frame f,Skill mode,Guide g){
        var h=f.hunter;
        if(mode==Skill.DRIFTLINE){
            if(f.choice==null||(h.hand!=null&&BOW.equals(h.hand.key)&&!bow(h.hand))
                ||(f.choice!=Choice.STRAIGHT&&!bow(h.hand)))return null;
            var rad=Math.toRadians(f.choice.degrees);
            double length=f.choice==Choice.STRAIGHT?12:11;
            double x=h.fx*Math.cos(rad)+h.fz*Math.sin(rad),z=h.fz*Math.cos(rad)-h.fx*Math.sin(rad);
            var to=new V(h.eye.x()+length*x,h.eye.y(),h.eye.z()+length*z);
            return to.valid()?new Lane(h.eye,to,.5):null;
        }
        if(g!=null)return g.ending.distance2(h.eye)>1e-12?new Lane(g.ending,h.eye,.625):null;
        var r=f.firstFallback;
        return validTarget(r,h)&&h.eye.distance2(r.at)<=64&&h.eye.distance2(r.at)>1e-12?
            new Lane(h.eye,r.at,0):null;
    }
    private static boolean inside(Contact x,Lane l){
        double dx=l.to.x()-l.from.x(),dy=l.to.y()-l.from.y(),dz=l.to.z()-l.from.z();
        double t=((x.at.x()-l.from.x())*dx+(x.at.y()-l.from.y())*dy+(x.at.z()-l.from.z())*dz)/(dx*dx+dy*dy+dz*dz);
        if(t<0||t>1)return false;
        double a=x.at.x()-l.from.x()-t*dx,b=x.at.y()-l.from.y()-t*dy,c=x.at.z()-l.from.z()-t*dz;
        return a*a+b*b+c*c<=l.halfWidth*l.halfWidth+1e-12;
    }
    private static boolean proof(Survey s,Hunter h,Lane l,int tick){
        return s!=null&&s.evaluator!=null&&s.world==h.root.world()&&s.room==h.room&&l.equals(s.lane)
            &&s.tick==tick&&s.loaded&&s.unobstructed&&s.complete&&s.candidates!=null;
    }
    private Map<UUID,Contact> contacts(Survey s,Frame f,Lane l,Guide g,boolean fallback){
        var selected=new TreeMap<UUID,Contact>();var seen=new IdentityHashMap<Object,UUID>();
        for(var t:new ArrayList<>(s.candidates)){
            if(!validTarget(t,f.hunter)||!inside(t,l)||(g!=null&&g.outboundHits.contains(t.id)))continue;
            if(fallback&&!exactContact(t,f.firstFallback)){
                if(l.from.distance2(t.at)<=l.from.distance2(f.firstFallback.at))return null;
                continue;
            }
            var old=selected.putIfAbsent(t.id,t);var actor=seen.putIfAbsent(t.actor,t.id);
            if((old!=null&&!exactContact(old,t))||(actor!=null&&!actor.equals(t.id)))return null;
        }
        if(fallback&&selected.size()!=1)return null;
        return selected;
    }
    private static boolean sameScan(Map<UUID,Contact> a,Map<UUID,Contact> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var i:a.entrySet())if(!exactContact(i.getValue(),b.get(i.getKey())))return false;
        return true;
    }
    private static Result no(State s){return new Result(s,0,0,null);}
    private void clear(){active=null;pending=null;}
    Result shoot(long event,int tick,Phase phase,Skill skill){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-RETURN_CD||phase==null||skill==null)return no(State.INVALID);
        if(event<0||event<=serial)return no(State.REPLAY);
        serial=event;lastTick=tick;
        if(active!=null&&tick>=active.guide.expires)active=null;
        if(pending!=null&&tick>pending.due)pending=null;
        boolean outgoing=skill==Skill.DRIFTLINE;
        if(phase==Phase.AIM&&(pending!=null||tick<(outgoing?driftReady:returnReady)))return no(State.NOT_READY);
        var saved=pending;
        if(phase==Phase.FIRE&&(saved==null||saved.skill!=skill||saved.due!=tick))return no(State.NOT_READY);
        if(phase==Phase.FIRE)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,phase,skill);
            if(a==null||!valid(a.hunter,tick)){clear();return no(State.STALE);}
            if(active!=null&&!scope(active.owner,a.hunter))active=null;
            var guide=outgoing||active==null?null:active.guide;
            if(saved!=null&&(!scope(saved.aim.hunter,a.hunter)||saved.guide!=guide))return no(State.STALE);
            var lane=plan(a,skill,guide);
            if(lane==null||(saved!=null&&outgoing&&(!lane.equals(saved.locked)||!sameBow(saved.aim.hunter.hand,a.hunter.hand))))return no(State.STALE);
            boolean fallback=!outgoing&&guide==null;
            if(saved!=null&&fallback&&!match(saved.aim.firstFallback,a.firstFallback))return no(State.STALE);
            var r=host.inspect(a,lane,tick);
            if(!proof(r,a.hunter,lane,tick))return no(State.STALE);
            var first=contacts(r,a,lane,guide,fallback);
            var b=host.current(owner,tick,phase,skill);
            if(b==null||!valid(b.hunter,tick)||!exact(a.hunter,b.hunter)){clear();return no(State.STALE);}
            if(!lane.equals(plan(b,skill,guide))||(fallback&&!exactContact(a.firstFallback,b.firstFallback)))return no(State.STALE);
            var s=host.inspect(b,lane,tick);
            if(stopped)return no(State.OFF);
            if(!proof(s,b.hunter,lane,tick)||r.evaluator!=s.evaluator)return no(State.STALE);
            var second=contacts(s,b,lane,guide,fallback);
            if(!sameScan(first,second))return no(State.STALE);
            if(phase==Phase.AIM){pending=new Pending(b,skill,event,tick+CAST,lane,guide);return no(State.WINDUP);}
            try{
                var value=host.attackOnce(b,new Plan(owner,saved.cast,skill,lane,guide,List.copyOf(second.values()),fallback));
                if(value!=null&&value.actual!=null){
                    var actual=Set.copyOf(value.actual);
                    if(!value.committed&&actual.isEmpty())return no(State.STALE);
                    if(value.committed&&second.keySet().containsAll(actual)){
                        if(outgoing){
                            driftReady=tick+OUT_CD;
                            var mark=new Guide(saved.cast,lane.to,tick+LIFE,actual);
                            active=new Active(b.hunter,mark);
                            return new Result(State.MARKED,second.size(),actual.size(),mark);
                        }
                        returnReady=tick+RETURN_CD;
                        if(guide!=null)active=null;
                        return new Result(fallback?State.FALLBACK:State.RETURNED,second.size(),actual.size(),null);
                    }
                }
            }catch(RuntimeException uncertain){/* a potentially committed trajectory is never replayed */}
            clear();stopped=true;return no(State.UNKNOWN);
        } catch(RuntimeException unavailable){clear();return no(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
