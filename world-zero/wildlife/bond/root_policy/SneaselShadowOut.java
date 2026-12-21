package origins.partybond.root;
import static origins.partybond.root.TideSlidePolicy.*;

/** Exact F022 agent-reviewed base safe lateral withdrawal. No stealth, threat or equipment change. */
final class SneaselShadowOut {
    static final int WINDUP=4,COOLDOWN=260,AFTER_EXIT=50,RECOVERY=8;
    static final double DISTANCE=3.5;
    enum State { OFF,INVALID,BUSY,REPLAY,WAIT,EXPIRED,COOLDOWN_ACTIVE,UNSAFE,WINDUP,MOVED }
    interface Attempt{Frame current();Ground ground();boolean commit(Frame expected,Path exact);}
    private record Pending(long id,int due,Frame origin,Input direction){}
    private final Thread worker=Thread.currentThread();private boolean closed,busy;private long serial=-1;
    private int clock=-1,ready,recovery;
    private Pending pending;
    SneaselShadowOut(boolean on){closed=!on;}
    private boolean active(int t){return !closed&&Thread.currentThread()==worker&&t>=0&&t>=clock;}
    State begin(long id,int t,Frame origin,Input direction){
        if(!active(t))return State.OFF;if(busy)return State.BUSY;
        if(id<=serial||id<0)return State.REPLAY;
        if(t>Integer.MAX_VALUE-COOLDOWN-WINDUP||origin==null||!origin.valid(t)||(direction!=Input.LEFT&&direction!=Input.RIGHT))return State.INVALID;
        clock=t;if(pending!=null&&t>pending.due)pending=null;
        if(pending!=null)return State.BUSY;if(t<ready)return State.COOLDOWN_ACTIVE;
        serial=id;pending=new Pending(id,t+WINDUP,origin,direction);return State.WINDUP;
    }
    State finish(long id,int t,Attempt attempt){
        if(!active(t))return State.OFF;if(busy)return State.BUSY;
        if(pending==null||pending.id!=id)return State.REPLAY;clock=t;
        var p=pending;if(t<p.due)return State.WAIT;pending=null;
        if(t!=p.due)return State.EXPIRED;if(attempt==null)return State.INVALID;
        busy=true;
        try{
            var a=attempt.current();if(a==null||!a.valid(t)||!p.origin.sameCast(a))return State.UNSAFE;
            var path=sweepDistance(a,p.direction,attempt.ground(),DISTANCE);if(path==null)return State.UNSAFE;
            var b=attempt.current();if(b==null||!b.valid(t)||!a.sameCast(b)||!path.equals(sweepDistance(b,p.direction,attempt.ground(),DISTANCE)))return State.UNSAFE;
            if(!attempt.commit(b,path))return State.UNSAFE;
            ready=t+COOLDOWN;recovery=t+RECOVERY;return State.MOVED;
        }catch(RuntimeException|LinkageError unknown){revoke();return State.OFF;}
        finally{busy=false;}
    }
    boolean recovering(int t){return active(t)&&t<recovery;}
    void revoke(){if(Thread.currentThread()==worker){closed=true;pending=null;}}
}
