package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF-only F009 Tide Striker pursuit through a safe wading corridor, not a renamed approved move. */
final class BuizelTidePursuit {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Outcome { OFF, INVALID, REPLAY, NOT_READY, REFUSED, STALE, BLOCKED, MOVED, UNKNOWN }
    enum Commit { MOVED, REFUSED }
    enum Surface { WADING_WATER, DRY, OTHER }
    /** Private study geometry/timing; the pinned notes contain no final distances, sprint or item proc. */
    record Rules(double minTravel,double maxTravel,double maxTarget,double stopGap,int cooldown) {
        boolean valid(){
            return finite(minTravel)&&finite(maxTravel)&&finite(maxTarget)&&finite(stopGap)&&minTravel>=.25
                &&minTravel<=maxTravel&&maxTravel<=8&&maxTarget>=maxTravel&&maxTarget<=16
                &&stopGap>=.25&&stopGap<=3&&cooldown>=1&&cooldown<=400;
        }
    }
    record Target(UUID id,Object actor,Object room,V feet,double halfWidth,boolean controlledHostile,boolean living,boolean visible) {}
    /** All physical dimensions/auth state from one private native witness, not predicted client coordinates. */
    record Frame(Read root,PlayerClass role,boolean waterAffinity,UUID buizel,Object bond,Object room,Object profile,
                 V feet,double halfWidth,double height,boolean canMove,boolean groundedWading,Target target) {}
    record Segment(V from,V to) {}
    record Sample(Object geometryRevision,Surface surface,boolean loaded,boolean worldBorder,
                  boolean roomAndLeash,boolean supported,boolean sweptClear,boolean unoccupied,boolean safe) {
        boolean valid(){
            return geometryRevision!=null&&surface!=null&&surface!=Surface.OTHER&&loaded&&worldBorder&&roomAndLeash
                &&supported&&sweptClear&&unoccupied&&safe;
        }
    }
    record Trace(List<Segment> segments,List<Sample> samples,V destination) {}
    interface Host {
        Frame current(UUID owner,int tick);
        /** Whole capsule/box sweep incl. endpoints; no endpoint-only check, chunk loads or unsourced geometry. */
        Sample sweptAttestation(Frame exact,Segment segment);
        /** Atomic compare native identities, target position, exact traces and move once only.
         * REFUSED means no move, no settlement, no input consumption. Neither invulnerability nor hit damage belongs here.
         */
        Commit stepOnce(Frame now,Trace trace);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private int lastTick=-1,ready;
    private long prior=-1;
    private boolean busy,stopped;

    private BuizelTidePursuit(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static BuizelTidePursuit candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Rules rules,
                                         Host host,Path catalog)throws IOException{
        if(!on)return new BuizelTidePursuit(null,null,null,null,null);
        if(roots==null||server==null||!id(owner)||rules==null||!rules.valid()||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F009 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F009");
        return new BuizelTidePursuit(roots,server,owner,rules,host);
    }
    private static boolean finite(double x){return Double.isFinite(x);}
    private static boolean id(UUID v){return v!=null&&!v.equals(new UUID(0,0));}
    private static boolean width(double d){return finite(d)&&d>=.1&&d<=2;}
    private boolean eligible(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())||f.role!=PlayerClass.WARRIOR
            ||!f.waterAffinity||!id(f.buizel)||f.bond==null||f.room==null||f.profile==null||!f.canMove
            ||!f.groundedWading||f.feet==null||!f.feet.valid()||!width(f.halfWidth)||!finite(f.height)
            ||f.height<.9||f.height>2.5||!"cobblemon:buizel".equals(f.root.species()))return false;
        var t=f.target;
        if(t==null||!id(t.id)||t.actor==null||t.actor==f.root.player()||t.actor==f.root.pokemon()
            ||t.id.equals(owner)||t.id.equals(f.buizel)||t.room!=f.room||t.feet==null||!t.feet.valid()
            ||!width(t.halfWidth)||!t.controlledHostile||!t.living||!t.visible
            ||Math.abs(t.feet.y()-f.feet.y())>.5||f.feet.distance2(t.feet)>rules.maxTarget*rules.maxTarget)return false;
        var decision=roots.assess(f.role,tick,f.buizel,f.root,f.root);
        return decision.reason()==Reason.BASE_ELIGIBLE&&"F009".equals(decision.family());
    }
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.role==b.role&&a.buizel.equals(b.buizel)&&a.bond==b.bond&&a.room==b.room
            &&a.profile==b.profile&&a.feet.equals(b.feet)&&a.halfWidth==b.halfWidth&&a.height==b.height
            &&a.target.equals(b.target)&&a.target.actor==b.target.actor&&a.target.room==b.target.room;
    }
    private Trace corridor(Frame f){
        var start=f.feet;
        double dx=f.target.feet.x()-start.x(),dz=f.target.feet.z()-start.z();
        double distance=Math.hypot(dx,dz);
        // Two native center-to-corner radii, not thinner half-widths along a diagonal.
        double travel=Math.min(rules.maxTravel,distance-Math.sqrt(2)*(f.halfWidth+f.target.halfWidth)-rules.stopGap);
        if(travel<rules.minTravel)return null;
        int count=(int)Math.ceil(travel/.25);
        var segments=new ArrayList<Segment>(count);
        var observations=new ArrayList<Sample>(count);
        V previous=start;
        boolean dry=false;
        for(int i=1;i<=count;i++){
            double t=(travel*i/count)/distance;
            var next=new V(start.x()+t*dx,start.y(),start.z()+t*dz);
            if(!next.valid())return null;
            var step=new Segment(previous,next);
            var observed=host.sweptAttestation(f,step);
            if(observed==null||!observed.valid()||(i==1&&observed.surface!=Surface.WADING_WATER)
                ||(dry&&observed.surface==Surface.WADING_WATER))return null;
            dry|=observed.surface==Surface.DRY;
            observations.add(observed);segments.add(step);previous=next;
        }
        return new Trace(List.copyOf(segments),List.copyOf(observations),previous);
    }
    private static boolean sameTrace(Trace a,Trace b){
        if(b==null||!a.equals(b))return false;
        for(int i=0;i<a.samples.size();i++)
            if(a.samples.get(i).geometryRevision!=b.samples.get(i).geometryRevision)return false;
        return true;
    }
    Outcome cast(long sequence,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return Outcome.OFF;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-rules.cooldown)return Outcome.INVALID;
        if(sequence<0||sequence<=prior)return Outcome.REPLAY;
        prior=sequence;lastTick=tick;busy=true;
        try{
            var a=host.current(owner,tick);
            if(!eligible(a,tick))return Outcome.REFUSED;
            if(tick<ready)return Outcome.NOT_READY;
            var route=corridor(a);
            if(route==null)return Outcome.BLOCKED;
            var b=host.current(owner,tick);
            if(!eligible(b,tick)||!same(a,b))return Outcome.STALE;
            if(!sameTrace(route,corridor(b)))return Outcome.STALE;
            var c=host.current(owner,tick);
            if(!eligible(c,tick)||!same(b,c))return Outcome.STALE;
            if(stopped)return Outcome.OFF;
            try{
                var settled=host.stepOnce(c,route);
                if(settled==Commit.MOVED){ready=tick+rules.cooldown;return Outcome.MOVED;}
                if(settled==Commit.REFUSED)return Outcome.BLOCKED;
            }catch(RuntimeException ambiguous){/* Cannot retry a possibly applied move or spend its cooldown. */}
            stopped=true;
            return Outcome.UNKNOWN;
        }catch(RuntimeException unavailable){return Outcome.STALE;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
