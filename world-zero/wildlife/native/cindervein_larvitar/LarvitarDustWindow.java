package origins.cindervein.larvitar;

/** One real wound, one timed opportunity to step out, and at most one defensive status attempt. */
final class LarvitarDustWindow {
    enum Intent { NONE,WARN,SLOW }
    private enum Phase { IDLE,ARMED,WARNED,DONE }
    private Phase phase=Phase.IDLE;
    private Object source;
    private float before;
    private int pending=-1,poison=-1,hit=-1,warning=-1,seen=-1;
    static boolean bed(double x,double y,double z){
        return Math.abs(x+1110.5)<=.24&&Math.abs(y-137)<=.12&&Math.abs(z-2327.5)<=.24;
    }
    static boolean contact(double x,double y,double z){
        return Math.abs(y-137)<=.12&&z>=2328.14&&z<=2328.86&&x>=-1110.86&&x<=-1109.14;
    }
    private static boolean positive(float x){return Float.isFinite(x)&&x>0;}
    void before(int t,Object key,float hp,float incoming,boolean exact){
        if(phase!=Phase.IDLE){if(t>=warning)abort();return;}
        if(t<0||t>Integer.MAX_VALUE-64||t<poison)return;
        if(t==pending||t==poison){
            source=null;pending=-1;poison=t;return;
        }
        pending=-1;source=null;
        if(!exact||key==null||!positive(hp)||!positive(incoming)){poison=t;return;}
        pending=t;source=key;before=hp;
    }
    boolean after(int t,Object key,float hp,float base,float dealt,boolean blocked,boolean exact){
        if(phase!=Phase.IDLE||t<0||t!=pending||t==poison)return false;
        var old=source;pending=-1;source=null;poison=t;
        if(!exact||blocked||key==null||old!=key||!positive(base)||!positive(dealt)
            ||!positive(hp)||!(hp<before))return false;
        hit=t;phase=Phase.ARMED;return true;
    }
    Intent worldTick(int tick,boolean stillExposed){
        if(tick<0||tick<=seen||tick>Integer.MAX_VALUE-32)return Intent.NONE;
        var gap=seen>=0&&tick!=seen+1;
        seen=tick;
        if(phase==Phase.ARMED){
            if(!stillExposed||tick<hit||tick-hit>1){abort();return Intent.NONE;}
            warning=tick;phase=Phase.WARNED;return Intent.WARN;
        }
        if(phase!=Phase.WARNED)return Intent.NONE;
        if(gap||!stillExposed){abort();return Intent.NONE;}
        if(tick-warning<14)return Intent.NONE;
        abort();return Intent.SLOW;
    }
    void abort(){phase=Phase.DONE;source=null;pending=-1;}
}
