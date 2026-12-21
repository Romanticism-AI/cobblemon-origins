package origins.splitweir.rattata;

/** Authentic paired wound, one outward path and at most one quiet return. No game authority. */
final class RattataWoundEscape {
    static final int Y=91;
    record Cell(int x,int z){}
    static final Cell BED=new Cell(-837,687),MIDDLE=new Cell(-836,687),REFUGE=new Cell(-835,687);
    enum Intent{NONE,ESCAPE,RETURN,ABORT}
    private enum Phase{WAIT,WOUNDED,OUTBOUND,QUIET,RETURNING,DONE}
    private Phase phase=Phase.WAIT;
    private Object source;
    private int pending=-1,hit=-1,last=-1,arrived=-1,quiet=0;
    private float before;
    static boolean center(double x,double y,double z,Cell c){return Double.isFinite(x+y+z)&&Math.abs(x-c.x()-.5)<=.24&&Math.abs(z-c.z()-.5)<=.24&&Math.abs(y-Y)<=.12;}
    static boolean westernContact(double x,double y,double z){return Double.isFinite(x+y+z)&&x>=-838.86&&x<=-837.14&&Math.abs(y-Y)<=.12&&Math.abs(z-687.5)<=.36;}
    private static boolean positive(float x){return Float.isFinite(x)&&x>0;}
    void before(int t,Object key,float hp,float incoming,boolean exact){
        if(phase!=Phase.WAIT||pending>=0||t<0||t>Integer.MAX_VALUE-120||t<last||!exact||key==null||!positive(hp)||!positive(incoming)){abort();return;}
        pending=t;source=key;before=hp;
    }
    boolean after(int t,Object key,float hp,float base,float dealt,boolean blocked,boolean exact){
        if(phase!=Phase.WAIT||pending!=t||source!=key||key==null||blocked||!exact||!positive(hp)||!positive(base)||!positive(dealt)||!(hp<before)){abort();return false;}
        phase=Phase.WOUNDED;hit=t;pending=-1;source=null;return true;
    }
    Intent tick(int t,boolean safe,boolean far,boolean refuge){
        if(phase==Phase.DONE)return Intent.ABORT;
        if(t<0||t>Integer.MAX_VALUE-120||last>=0&&t!=last+1||pending>=0||!safe){abort();return Intent.ABORT;}
        last=t;
        if(phase==Phase.WOUNDED){if(t<hit||t-hit>1){abort();return Intent.ABORT;}phase=Phase.OUTBOUND;return Intent.ESCAPE;}
        if(phase==Phase.QUIET){
            if(!refuge||t-arrived>60){abort();return Intent.ABORT;}
            if(!far){quiet=0;return Intent.NONE;}
            if(++quiet>=20){phase=Phase.RETURNING;return Intent.RETURN;}
        }
        return Intent.NONE;
    }
    boolean arrived(int t,boolean home){
        if((home&&phase!=Phase.RETURNING)||(!home&&phase!=Phase.OUTBOUND)||t<last){abort();return false;}
        if(home){abort();return true;}
        phase=Phase.QUIET;arrived=last=t;quiet=0;return true;
    }
    void abort(){phase=Phase.DONE;pending=-1;source=null;}
}
