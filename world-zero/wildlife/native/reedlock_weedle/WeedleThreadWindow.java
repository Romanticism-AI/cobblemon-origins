package origins.reedlock.weedle;

/** One bounded territorial crossing after a private warning. Staying still is safe;
 * an early/rushed crossing is a warning-only refusal, not a surprise punishment. */
final class WeedleThreadWindow {
    enum Zone { OUTSIDE,FRINGE,INNER }
    enum Intent { NONE,WARN,THREAD }
    private int previous=-1,warning=-1;
    private boolean done;
    static final int WINDUP=6,EXPIRES=22;
    Intent advance(int tick,Zone zone,boolean eligible){
        if(done)return Intent.NONE;
        if(tick<0||tick>Integer.MAX_VALUE-64||previous>=0&&tick!=previous+1||zone==null){abort();return Intent.NONE;}
        previous=tick;
        if(warning<0){
            if(zone==Zone.FRINGE&&eligible){warning=tick;return Intent.WARN;}
            if(zone==Zone.INNER)abort(); // bypassed the visible boundary
            return Intent.NONE;
        }
        if(!eligible||zone==Zone.OUTSIDE||tick-warning>EXPIRES){abort();return Intent.NONE;}
        if(zone==Zone.INNER){
            boolean ready=tick-warning>=WINDUP;
            abort();
            return ready?Intent.THREAD:Intent.NONE;
        }
        return Intent.NONE;
    }
    void abort(){done=true;}
    boolean finished(){return done;}
}
