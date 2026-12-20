package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F031 False Trail/On the Wrong Side: inert visual point and witnessed legal movement. */
final class ZoruaFalseTrail {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int PLACE_CAST=6,PLACE_CD=180,IMAGE_LIFE=100,MOVE_CAST=4,MOVE_CD=260;
    enum Step { PLACE_AIM, PLACE_FINISH, MOVE_AIM, MOVE_FINISH, TRACK }
    enum Status { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, PLACED, CURRENT, EMPTY, MOVED, BLOCKED, UNKNOWN }
    enum Commit { MOVED, REFUSED }
    record Rogue(Read root,PlayerClass role,boolean dark,UUID zorua,Object bond,Object profile,Object life,Object room,
                 V feet,V eye,boolean alive,boolean allowed,boolean rooted) {}
    record Frame(Rogue rogue,V aimed) {}
    record Site(Object liveRevision,Object observer,Object world,Object room,V point,int tick,
                boolean loaded,boolean legal,boolean unobstructed) {}
    /** Exact 3D sweep proof (not an endpoint check); height delta is maximum variation along the full swept route. */
    record Sweep(Object revision,Object actor,Object room,V start,V destination,int tick,double maxHeightDelta,
                 double distanceAlongPath,boolean loaded,boolean sweptClear,boolean supported,boolean unoccupied,
                 boolean legal,boolean rooted) {}
    record Image(long id,V point,int expires) {}
    record Result(Status state,Image active) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Site sight(Rogue rogue,V point,int tick);
        Sweep safeSweep(Rogue rogue,V proposedEnd,int tick);
        /** Atomically recheck root/obstruction/bounds/entire corridor and move without resets or immunity. */
        Commit moveExactlyOnce(Frame current,Image used,Sweep path);
    }
    private record Pending(Rogue scope,Step phase,V target,long image,int due) {}
    private record Active(Rogue owner,Image image) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private Active active;
    private int placeReady,moveReady,lastTick=-1;
    private long sequence=-1;
    private boolean busy,stopped;
    private ZoruaFalseTrail(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static ZoruaFalseTrail candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new ZoruaFalseTrail(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F031 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F031");
        return new ZoruaFalseTrail(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Rogue r,int tick){
        if(r==null||r.root==null||r.root.server()!=server||!owner.equals(r.root.account())||r.role!=PlayerClass.ROGUE
            ||!r.dark||!id(r.zorua)||r.bond==null||r.profile==null||r.life==null||r.room==null||r.feet==null||!r.feet.valid()
            ||r.eye==null||!r.eye.valid()||!r.alive||!r.allowed||r.feet.distance2(r.eye)>9
            ||!"cobblemon:zorua".equals(r.root.species()))return false;
        var d=roots.assess(r.role,tick,r.zorua,r.root,r.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F031".equals(d.family());
    }
    private static boolean scope(Rogue a,Rogue b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.zorua.equals(b.zorua)&&a.bond==b.bond
            &&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean exact(Rogue a,Rogue b){
        return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet)&&a.eye.equals(b.eye)&&a.rooted==b.rooted;
    }
    private static boolean sight(Site s,Rogue r,V at,int tick){
        return s!=null&&s.liveRevision!=null&&s.observer==r.root.player()&&s.world==r.root.world()
            &&s.room==r.room&&at.equals(s.point)&&s.tick==tick&&s.loaded&&s.legal&&s.unobstructed;
    }
    private static boolean sameSite(Site a,Site b){
        return a.equals(b)&&a.liveRevision==b.liveRevision&&a.observer==b.observer&&a.world==b.world&&a.room==b.room;
    }
    private static V endpoint(Rogue r,V image){
        double distance=Math.sqrt(r.feet.distance2(image));
        if(distance<1e-6||r.feet.distance2(image)>36)return null;
        double ratio=Math.min(1,4.0/distance);
        var next=new V(r.feet.x()+ratio*(image.x()-r.feet.x()),r.feet.y()+ratio*(image.y()-r.feet.y()),
            r.feet.z()+ratio*(image.z()-r.feet.z()));
        return next.valid()&&Math.abs(next.y()-r.feet.y())<=1?next:null;
    }
    private static boolean sweep(Sweep s,Rogue r,V end,int tick){
        return s!=null&&s.revision!=null&&s.actor==r.root.player()&&s.room==r.room&&r.feet.equals(s.start)
            &&end.equals(s.destination)&&s.tick==tick&&Double.isFinite(s.maxHeightDelta)&&s.maxHeightDelta>=0
            &&s.maxHeightDelta<=1&&Double.isFinite(s.distanceAlongPath)
            &&s.distanceAlongPath+1e-9>=Math.sqrt(s.start.distance2(s.destination))&&s.distanceAlongPath<=4.000000001
            &&s.loaded&&s.sweptClear&&s.supported&&s.unoccupied&&s.legal&&!s.rooted&&!r.rooted;
    }
    private static boolean sameSweep(Sweep a,Sweep b){
        return a.equals(b)&&a.revision==b.revision&&a.actor==b.actor&&a.room==b.room;
    }
    private static Result no(Status state){return new Result(state,null);}
    private void clear(){pending=null;active=null;}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-MOVE_CD||step==null)return no(Status.INVALID);
        if(id<0||id<=sequence)return no(Status.REPLAY);
        sequence=id;lastTick=tick;
        if(active!=null&&tick>=active.image.expires)active=null;
        if(pending!=null&&tick>pending.due)pending=null;
        if((step==Step.TRACK||step==Step.MOVE_AIM||step==Step.MOVE_FINISH)&&active==null)return no(Status.EMPTY);
        if(step==Step.PLACE_AIM&&(pending!=null||tick<placeReady))return no(Status.NOT_READY);
        if(step==Step.MOVE_AIM&&(pending!=null||tick<moveReady))return no(Status.NOT_READY);
        var start=pending;
        if(step==Step.PLACE_FINISH||step==Step.MOVE_FINISH){
            var phase=step==Step.PLACE_FINISH?Step.PLACE_AIM:Step.MOVE_AIM;
            if(start==null||start.due!=tick||start.phase!=phase)return no(Status.NOT_READY);
            pending=null;
        }
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.rogue,tick)){clear();return no(Status.STALE);}
            if(active!=null&&!scope(active.owner,a.rogue))active=null;
            boolean placement=step==Step.PLACE_AIM||step==Step.PLACE_FINISH;
            if(!placement&&active==null)return no(Status.EMPTY);
            if((step==Step.PLACE_FINISH||step==Step.MOVE_FINISH)&&!scope(start.scope,a.rogue))return no(Status.STALE);
            V at=placement?(step==Step.PLACE_AIM?a.aimed:start.target):active.image.point;
            if(at==null||!at.valid()||(placement&&a.rogue.eye.distance2(at)>36))return no(Status.INVALID);
            if(step==Step.MOVE_FINISH&&start.image!=active.image.id)return no(Status.STALE);
            var sa=host.sight(a.rogue,at,tick);
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.rogue,tick)||!exact(a.rogue,b.rogue)){clear();return no(Status.STALE);}
            var sb=host.sight(b.rogue,at,tick);
            if(stopped)return no(Status.OFF);
            if(!sight(sa,a.rogue,at,tick)||!sight(sb,b.rogue,at,tick)||!sameSite(sa,sb)){
                if(!placement)active=null;
                return no(Status.STALE);
            }
            if(step==Step.TRACK)return new Result(Status.CURRENT,active.image);
            if(step==Step.PLACE_AIM){
                if(!at.equals(b.aimed))return no(Status.STALE);
                pending=new Pending(b.rogue,step,at,-1,tick+PLACE_CAST);return no(Status.WINDUP);
            }
            if(step==Step.PLACE_FINISH){
                var image=new Image(id,at,tick+IMAGE_LIFE);active=new Active(b.rogue,image);placeReady=tick+PLACE_CD;
                return new Result(Status.PLACED,image);
            }
            V end=endpoint(b.rogue,at);
            if(end==null||b.rogue.rooted)return no(Status.BLOCKED);
            var p=host.safeSweep(a.rogue,end,tick);var q=host.safeSweep(b.rogue,end,tick);
            if(stopped)return no(Status.OFF);
            if(!sweep(p,a.rogue,end,tick)||!sweep(q,b.rogue,end,tick)||!sameSweep(p,q))return no(Status.BLOCKED);
            if(step==Step.MOVE_AIM){
                pending=new Pending(b.rogue,step,at,active.image.id,tick+MOVE_CAST);return no(Status.WINDUP);
            }
            try{
                var placed=active.image;var result=host.moveExactlyOnce(b,placed,q);
                if(result==Commit.REFUSED)return no(Status.BLOCKED);
                if(result==Commit.MOVED){active=null;moveReady=tick+MOVE_CD;return no(Status.MOVED);}
            }catch(RuntimeException ambiguous){/* no duplicate shift or stale decoy on ambiguous write */}
            clear();stopped=true;return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
