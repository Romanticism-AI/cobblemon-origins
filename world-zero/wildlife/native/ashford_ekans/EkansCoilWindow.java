package origins.ashford.ekans;

/** A territorial telegraph on approach, then one real provocation within
 * an exact timing band. No damage, target, inventory or game authority. */
final class EkansCoilWindow {
    enum Intent { NONE,WARN,VENOM }
    private enum Phase { UNSEEN,WARNED,HIT,DONE }
    private Phase phase=Phase.UNSEEN;
    private int seen=-1,warn=-1,pending=-1,hit=-1;
    private Object source;
    private float initial;
    static final int COIL_TICKS=8,EXPIRES=24;
    static boolean bed(double x,double y,double z){
        return Math.abs(x+1551.5)<=.22&&Math.abs(y-89)<=.12&&Math.abs(z-745.5)<=.22;
    }
    static boolean contact(double x,double y,double z){
        return Math.abs(z-745.5)<=.36&&((Math.abs(x+1550.5)<=.36&&Math.abs(y-89)<=.12)
                ||(Math.abs(x+1549.5)<=.36&&Math.abs(y-90)<=.12));
    }
    static boolean near(double x,double y,double z){
        return Math.abs(x+1551.5)<=5&&Math.abs(y-89)<=4&&Math.abs(z-745.5)<=5;
    }
    private static boolean pos(float v){return v>0&&Float.isFinite(v);}
    void before(int tick,Object key,float hp,float incoming,boolean exact){
        if(phase==Phase.DONE)return;
        // Nothing retaliates before a real warning and a complete coil wind-up.
        if(phase!=Phase.WARNED||tick<0||tick-warn<COIL_TICKS||tick-warn>EXPIRES
                ||tick-seen!=1||pending>=0||!exact||key==null||!pos(hp)||!pos(incoming)){
            abort();return;
        }
        source=key;initial=hp;pending=tick;
    }
    boolean after(int tick,Object key,float hp,float base,float dealt,boolean blocked,boolean exact){
        if(phase!=Phase.WARNED||pending<0||tick!=pending||!exact||blocked||source!=key
                ||!pos(hp)||!pos(dealt)||!pos(base)||hp>=initial){abort();return false;}
        source=null;pending=-1;hit=tick;phase=Phase.HIT;return true;
    }
    Intent worldTick(int tick,boolean exposed){
        if(phase==Phase.DONE)return Intent.NONE;
        if(tick<0||tick>Integer.MAX_VALUE-64||seen>=0&&tick!=seen+1||pending>=0){abort();return Intent.NONE;}
        seen=tick;
        if(phase==Phase.UNSEEN){
            if(!exposed)return Intent.NONE;
            warn=tick;phase=Phase.WARNED;return Intent.WARN;
        }
        if(!exposed||tick-warn>EXPIRES){abort();return Intent.NONE;}
        if(phase==Phase.HIT){
            if(tick!=hit){abort();return Intent.NONE;}
            abort();return Intent.VENOM;
        }
        return Intent.NONE;
    }
    boolean finished(){return phase==Phase.DONE;}
    void abort(){phase=Phase.DONE;source=null;pending=-1;}
}
