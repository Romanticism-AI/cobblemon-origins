package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F032: a strictly visible, same-target Supersonic return and single-use Echo Lock. */
final class ZubatSupersonic {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String FLETCH="origins_signature:f032/sounding_fletch";
    static final int SEND_CAST=4,SEND_CD=140,ECHO_LIFE=80,LOCK_CAST=8,LOCK_CD=260;
    enum Affinity { POISON, FLYING, OTHER }
    enum Phase { SEND_AIM, SEND, RETURN, LOCK_AIM, LOCK }
    enum Status { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, SENT, ECHO, LOCKED, MISS, EMPTY, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    record Gear(String key,UUID instance,UUID generation,UUID owner,Object equipped,boolean verified) {}
    record Target(UUID id,Object entity,Object room,V at,boolean alive,boolean controlledHostile) {}
    record Hunter(Read root,PlayerClass role,Affinity affinity,UUID zubat,Object bond,Object life,Object profile,Object room,
                  V eye,boolean slotKnown,Gear relic,Target target) {}
    record Ray(Object authority,Object observer,Object target,Object room,V eye,V at,int tick,boolean loaded,
               boolean visible,boolean firstHostile) {}
    record Echo(long source,UUID target,int expires) {}
    record Plan(UUID owner,Phase spell,Hunter frame,long cast,boolean consumeEcho) {}
    record Result(Status status,int due,Echo echo,boolean empowered) {}
    interface Host {
        Hunter current(UUID owner,int tick,Phase phase);
        Ray realRay(Hunter h,int tick);
        /** Atomic exact spell target resolution; never create reveal/glow or any tier as a second damage event. */
        Commit resolveOnce(Plan p);
    }
    private record Cast(Hunter aim,long id,int due,Phase phase) {}
    private record Return(Hunter launch,long id,int due) {}
    private record Active(Hunter scope,Echo echo) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<Long> resolved=new HashSet<>();
    private Cast windup;
    private Return returning;
    private Active active;
    private int sendReady,lockReady,lastTick=-1;
    private long serial=-1;
    private boolean stopped,busy;
    private ZubatSupersonic(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static ZubatSupersonic candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new ZubatSupersonic(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F032 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F032");
        return new ZubatSupersonic(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Hunter h,int tick){
        if(h==null||h.root==null||h.root.server()!=server||!owner.equals(h.root.account())||h.role!=PlayerClass.HUNTER
            ||(h.affinity!=Affinity.POISON&&h.affinity!=Affinity.FLYING)||!id(h.zubat)||h.bond==null||h.life==null||h.profile==null
            ||h.room==null||h.eye==null||!h.eye.valid()||!h.slotKnown||!"cobblemon:zubat".equals(h.root.species()))return false;
        var t=h.target;
        if(t==null||!id(t.id)||t.entity==null||t.entity==h.root.player()||t.entity==h.root.pokemon()||owner.equals(t.id)
            ||h.zubat.equals(t.id)||t.room!=h.room||t.at==null||!t.at.valid()||!t.alive||!t.controlledHostile)return false;
        var r=roots.assess(h.role,tick,h.zubat,h.root,h.root);
        return r.reason()==Reason.BASE_ELIGIBLE&&"F032".equals(r.family());
    }
    private boolean goodGear(Gear g){
        return g==null||!FLETCH.equals(g.key)||(g.verified&&id(g.instance)&&id(g.generation)&&owner.equals(g.owner)&&g.equipped!=null);
    }
    private static boolean narrow(Gear g){return g!=null&&FLETCH.equals(g.key);}
    private static boolean sameGear(Gear a,Gear b){return a==null||b==null?a==b:a.equals(b)&&a.equipped==b.equipped;}
    private static boolean scope(Hunter a,Hunter b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.zubat.equals(b.zubat)
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean sameTarget(Hunter a,Hunter b){
        return a.target.id.equals(b.target.id)&&a.target.entity==b.target.entity&&a.target.room==b.target.room;
    }
    private static boolean exact(Hunter a,Hunter b){
        return a.root.same(b.root)&&scope(a,b)&&sameTarget(a,b)&&a.target.equals(b.target)&&a.eye.equals(b.eye)&&sameGear(a.relic,b.relic);
    }
    private static boolean ray(Ray r,Hunter h,int tick,boolean first){
        return r!=null&&r.authority!=null&&r.observer==h.root.player()&&r.target==h.target.entity&&r.room==h.room
            &&h.eye.equals(r.eye)&&h.target.at.equals(r.at)&&tick==r.tick&&r.loaded&&r.visible&&(!first||r.firstHostile);
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.authority==b.authority&&a.observer==b.observer&&a.target==b.target&&a.room==b.room;
    }
    private void clear(){windup=null;returning=null;active=null;}
    private static Result no(Status s){return new Result(s,-1,null,false);}
    Result tick(long id,int tick,Phase phase){
        if(roots==null||busy||stopped||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-LOCK_CD||phase==null)return no(Status.INVALID);
        if(id<0||id<=serial)return no(Status.REPLAY);
        serial=id;lastTick=tick;
        if(windup!=null&&tick>windup.due)windup=null;
        if(returning!=null&&tick>returning.due)returning=null;
        if(active!=null&&tick>=active.echo.expires)active=null;
        boolean aim=phase==Phase.SEND_AIM||phase==Phase.LOCK_AIM;
        boolean send=phase==Phase.SEND_AIM||phase==Phase.SEND;
        var saved=windup;var flight=returning;
        if(aim&&(windup!=null||tick<(send?sendReady:lockReady)))return no(Status.NOT_READY);
        if(phase==Phase.RETURN){
            if(flight==null||tick!=flight.due)return no(Status.EMPTY);
            returning=null;
        }else if(!aim){
            if(saved==null||saved.due!=tick||saved.phase!=(send?Phase.SEND_AIM:Phase.LOCK_AIM))return no(Status.NOT_READY);
            windup=null;
        }
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(!valid(a,tick)){if(phase!=Phase.RETURN)clear();return no(Status.STALE);}
            if(active!=null&&!scope(active.scope,a))active=null;
            if(!aim&&phase!=Phase.RETURN&&(!scope(saved.aim,a)||!sameTarget(saved.aim,a)
                ||(send&&!sameGear(saved.aim.relic,a.relic))))return no(Status.STALE);
            if(phase==Phase.RETURN&&(!scope(flight.launch,a)||!sameTarget(flight.launch,a)))return no(Status.STALE);
            if(send&&!goodGear(a.relic))return no(Status.STALE);
            double range=phase==Phase.RETURN?13:send?(narrow(a.relic)?11:13):15;
            if(a.eye.distance2(a.target.at)>range*range)return no(Status.STALE);
            var ra=host.realRay(a,tick);var b=host.current(owner,tick,phase);
            if(!valid(b,tick)||!exact(a,b)){if(phase!=Phase.RETURN)clear();return no(Status.STALE);}
            var rb=host.realRay(b,tick);
            if(stopped)return no(Status.OFF);
            if(!ray(ra,a,tick,phase!=Phase.RETURN)||!ray(rb,b,tick,phase!=Phase.RETURN)||!sameRay(ra,rb))return no(Status.STALE);
            if(aim){windup=new Cast(b,id,tick+(send?SEND_CAST:LOCK_CAST),phase);return new Result(Status.WINDUP,windup.due,null,false);}
            if(phase==Phase.RETURN){
                var echo=new Echo(flight.id,b.target.id,tick+ECHO_LIFE);active=new Active(b,echo);
                return new Result(Status.ECHO,-1,echo,false);
            }
            if(resolved.size()>=65536){stopped=true;clear();return no(Status.OFF);}
            if(!resolved.add(saved.id))return no(Status.REPLAY);
            boolean use=!send&&active!=null&&sameTarget(active.scope,b);
            try{
                var c=host.resolveOnce(new Plan(owner,phase,b,saved.id,use));
                if(c==Commit.REFUSED)return no(Status.STALE);
                if(c==Commit.HIT||c==Commit.MISS){
                    if(send)sendReady=tick+SEND_CD;
                    else lockReady=tick+LOCK_CD;
                    if(c==Commit.MISS)return no(Status.MISS);
                    if(send){
                        returning=new Return(b,saved.id,tick+(narrow(b.relic)?5:13));
                        return new Result(Status.SENT,returning.due,null,false);
                    }
                    if(use)active=null;
                    return new Result(Status.LOCKED,-1,null,use);
                }
            }catch(RuntimeException ambiguous){/* never issue a second spell for uncertain commit */}
            stopped=true;clear();return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){if(phase!=Phase.RETURN)clear();return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
