package origins.partybond.root;

import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.PidgeyKeenEye.Affinity;
import static origins.partybond.root.PidgeyKeenEye.V;

/** Bounded server-thread decision state. Neither callback registration nor damage authority. */
final class HunterHitCorrelation {
    record Scope(Object world,Object actor,Object victim,Object source,Object session,Object connection,Object specimen,
                 Object lease,Object encounter,Object activeBond,UUID pidgey,Affinity affinity,V impact,int tick,long serial,Object primary) {
        boolean valid(){
            return world!=null&&actor!=null&&victim!=null&&actor!=victim&&source!=null&&session!=null
                &&connection!=null&&specimen!=null&&lease!=null&&encounter!=null&&activeBond!=null&&pidgey!=null&&!pidgey.equals(new UUID(0,0))
                &&(affinity==Affinity.FLYING||affinity==Affinity.NORMAL)&&impact!=null&&impact.valid()
                &&tick>=0&&serial>=0&&primary!=null;
        }
        boolean same(Scope s){
            return s!=null&&world==s.world&&actor==s.actor&&victim==s.victim&&source==s.source
                &&session==s.session&&connection==s.connection&&specimen==s.specimen&&lease==s.lease&&encounter==s.encounter&&activeBond==s.activeBond
                &&Objects.equals(pidgey,s.pidgey)&&affinity==s.affinity&&Objects.equals(impact,s.impact)
                &&tick==s.tick&&serial==s.serial&&primary==s.primary;
        }
    }
    private record Before(Scope s,float health) {}
    record Proven(Scope scope,float before,float after) {}

    private final Thread owner=Thread.currentThread();
    private int tick=-1;
    private long lastSerial=-1;
    private boolean used,closed;
    private Before pending;

    private boolean advance(int t){
        if(Thread.currentThread()!=owner||closed||t<0||t<tick)return false;
        if(t>tick){tick=t;pending=null;used=false;}
        return true;
    }
    /** All ALLOW callbacks on the pending victim matter, including indirect events.
     * A nested event is ambiguous. Never attribute another event's loss to this hit.
     */
    void noticeAllow(int t,Object rawVictim,Object source){
        if(!advance(t)||pending==null)return;
        if(pending.s.victim==rawVictim||pending.s.source==source){pending=null;used=true;}
    }
    /** Cancellation/lethal hits can lack an AFTER; at most one pair is admitted per tick. */
    boolean begin(Scope s,float hp,float requested){
        if(s==null||!advance(s.tick)||used||!s.valid()||!positive(hp)||!positive(requested)||s.serial<=lastSerial)
            return false;
        used=true;lastSerial=s.serial;pending=new Before(s,hp);
        return true;
    }
    boolean matches(int t,Object rawVictim,Object source){
        if(!advance(t)||pending==null||pending.s.victim!=rawVictim)return false;
        if(pending.s.source!=source){pending=null;used=true;return false;}
        return true;
    }
    Proven finish(int t,Object rawVictim,Object source,Scope after,float hp,float base,float taken,boolean blocked){
        if(!matches(t,rawVictim,source))return null;
        Before before=pending;
        pending=null; // consume before any rejection or policy delivery
        if(blocked||after==null||!before.s.same(after)||!positive(hp)||!positive(base)||!positive(taken))return null;
        double delta=(double)before.health-hp;
        // Fabric's amount is not the hit-point delta. Require actual nonlethal
        // loss conservatively bounded by reported damage plus float rounding.
        double slack=(double)Math.ulp(before.health)+Math.ulp(hp)+Math.ulp(taken);
        if(delta<=0||delta>(double)taken+slack)return null;
        return new Proven(after,before.health,hp);
    }
    void cancel(int t){if(advance(t)){pending=null;used=true;}}
    void close(){if(Thread.currentThread()==owner){pending=null;closed=true;}}
    private static boolean positive(float x){return Float.isFinite(x)&&x>0;}
}
