package origins.reedglass.aron;

/** One paired wound telegraphs a short opportunity to disengage; a second real hit
 * only after that warning may brace the original specimen once. No game authority. */
final class AronShellWindow {
    enum Intent { NONE,WARN,BRACE }
    private enum Phase { IDLE,WARN_PENDING,WARNING,BRACE_PENDING,DONE }
    static final int WARNING_TICKS=25;
    private Phase phase=Phase.IDLE;
    private Object source;
    private float before;
    private int pending=-1,poison=-1,hit=-1,warning=-1,seen=-1;

    static boolean bed(double x,double y,double z){
        return Math.abs(x-1749.5)<=.24&&Math.abs(y-70)<=.12&&Math.abs(z-806.5)<=.24;
    }
    static boolean contact(double x,double y,double z){
        // Exclusively the three inner physical tread interiors; 1745 is the
        // adjacent dry exit, not an eligible position for a second hit.
        return Math.abs(y-70)<=.12&&z>=806.14&&z<=806.86
            &&x>=1746.14&&x<=1748.86;
    }
    private static boolean positive(float x){return Float.isFinite(x)&&x>0;}
    private void clearPending(){source=null;pending=-1;}
    private void reject(int tick){
        clearPending();poison=Math.max(poison,tick);
        if(phase!=Phase.IDLE)abort();
    }
    void before(int tick,Object key,float hp,float incoming,boolean exact){
        if(phase==Phase.DONE)return;
        if(phase!=Phase.IDLE&&phase!=Phase.WARNING){abort();return;}
        if(tick<0||tick>Integer.MAX_VALUE-64||tick<poison||tick<seen){reject(tick);return;}
        if(pending>=0||tick==poison){reject(tick);return;}
        if(phase==Phase.WARNING&&(tick<=warning||tick-warning>WARNING_TICKS||tick-seen>1)){
            abort();return;
        }
        if(!exact||key==null||!positive(hp)||!positive(incoming)){reject(tick);return;}
        pending=tick;source=key;before=hp;
    }
    boolean after(int tick,Object key,float hp,float base,float dealt,boolean blocked,boolean exact){
        if(phase==Phase.DONE)return false;
        if(phase!=Phase.IDLE&&phase!=Phase.WARNING){abort();return false;}
        if(pending<0||tick!=pending||tick==poison){reject(tick);return false;}
        Object old=source;clearPending();poison=tick;
        if(!exact||blocked||key==null||old!=key||!positive(base)||!positive(dealt)||!positive(hp)||!(hp<before)){
            reject(tick);return false;
        }
        if(phase==Phase.IDLE){hit=tick;phase=Phase.WARN_PENDING;}
        else{
            // The warning was sent in a previous END_WORLD_TICK. A native
            // hit before that boundary never counts as the second hit.
            if(tick<=warning||tick-warning>WARNING_TICKS||tick-seen>1){abort();return false;}
            hit=tick;phase=Phase.BRACE_PENDING;
        }
        return true;
    }
    Intent worldTick(int tick,boolean stillExposed){
        if(phase==Phase.DONE)return Intent.NONE;
        if(tick<0||tick<=seen||tick>Integer.MAX_VALUE-32)return Intent.NONE;
        boolean gap=seen>=0&&tick!=seen+1;
        seen=tick;
        if(pending>=0){reject(tick);return Intent.NONE;} // unpaired native callback
        if(phase==Phase.WARN_PENDING){
            if(!stillExposed||gap||tick<hit||tick-hit>1){abort();return Intent.NONE;}
            warning=tick;phase=Phase.WARNING;return Intent.WARN;
        }
        if(phase==Phase.WARNING){
            if(gap||!stillExposed||tick-warning>WARNING_TICKS)abort();
            return Intent.NONE;
        }
        if(phase==Phase.BRACE_PENDING){
            if(gap||!stillExposed||tick<hit||tick-hit>1){abort();return Intent.NONE;}
            abort();return Intent.BRACE;
        }
        return Intent.NONE;
    }
    void abort(){phase=Phase.DONE;clearPending();}
}
