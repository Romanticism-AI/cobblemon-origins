package origins.ember.refuge;

import java.util.List;

/** Emberside shelter: physical hit first, one defensive brace, then a fixed route away. */
final class NumelRefugeDecision {
    static final int Y=87;
    static final List<Cell> ROUTE=List.of(new Cell(-1009,630),new Cell(-1009,631),new Cell(-1008,631),
        new Cell(-1008,632),new Cell(-1008,633));
    record Cell(int x,int z){}
    record Point(double x,double y,double z){
        boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
        Cell feet(){return finite()?new Cell((int)Math.floor(x),(int)Math.floor(z)):null;}
    }
    enum Action { WAIT, BRACE_AWAY, RETREAT, RELEASE }
    private record Hit(long tick,Object source,float hp){}
    private long last=-1,frame=-1,started=-1,grace=-1;
    private boolean sawAttempt;
    private Hit held;

    private boolean time(long tick){
        if(tick<0||tick<last||tick>Long.MAX_VALUE-100)return false;
        if(tick>last){held=null;sawAttempt=false;last=tick;}
        return true;
    }
    void before(long tick,Object source,float hp,float damage,boolean qualifying){
        if(!time(tick))return;
        if(held!=null){held=null;return;} // reentrant target damage invalidates attribution
        if(sawAttempt||source==null||!qualifying||started>=0||tick<grace||!positive(hp)||!positive(damage))return;
        sawAttempt=true;held=new Hit(tick,source,hp);
    }
    boolean awaiting(long tick){return time(tick)&&held!=null;}
    void after(long tick,Object source,float hp,float base,float actual,boolean blocked,boolean qualifying){
        if(!awaiting(tick))return;
        var h=held;held=null;
        if(h.tick!=tick||h.source!=source||!qualifying||blocked||!positive(hp)||!positive(base)||!positive(actual))return;
        double gap=(double)h.hp-hp;
        if(gap<=0||gap>actual+(double)Math.ulp(hp)+Math.ulp(h.hp)+Math.ulp(actual))return;
        started=tick;frame=tick;
    }
    void interfere(long tick){if(time(tick)){held=null;sawAttempt=true;}}
    Action stop(long tick){
        held=null;sawAttempt=true;
        boolean had=started>=0;
        if(had){grace=tick+50;started=-1;}
        return had?Action.RELEASE:Action.WAIT;
    }
    Action tick(long t,boolean validContact){
        if(!time(t)||started<0)return Action.WAIT;
        if(!validContact||t>frame+1||t>=started+44)return stop(t);
        // Damage callbacks don't advance the separate END_TICK contact observation.
        if(t==frame)return Action.WAIT;
        frame=t;
        if(t==started+1)return Action.BRACE_AWAY;
        return t>=started+5?Action.RETREAT:Action.WAIT;
    }
    boolean engaged(){return started>=0;}
    static int index(Point p){
        return p!=null&&p.finite()&&Math.abs(p.y-Y)<=.15?ROUTE.indexOf(p.feet()):-1;
    }
    static boolean contact(Point actor,Point p){
        if(actor==null||!actor.finite()||index(p)<0||Math.abs(actor.y-Y)>1.1
            ||actor.x < -1014||actor.x >= -1005||actor.z<626||actor.z>=634)return false;
        var dx=actor.x-p.x;var dz=actor.z-p.z;
        return dx*dx+dz*dz<=25;
    }
    static boolean goesAway(Point actor,Point p,Cell to){return away(actor,p,to,true);}
    static boolean continuesAway(Point actor,Point p,Cell to){return away(actor,p,to,false);}
    private static boolean away(Point actor,Point p,Cell to,boolean starting){
        if(!contact(actor,p)||to==null||!ROUTE.contains(to))return false;
        double dx=to.x+.5-p.x,dz=to.z+.5-p.z;
        double x=p.x-actor.x,z=p.z-actor.z;
        // Every interpolated point on the step must be at least as far from actor;
        // the destination also increases separation by a meaningful amount.
        return x*x+z*z>=4&&x*dx+z*dz>=0
            &&(!starting||(x+dx)*(x+dx)+(z+dz)*(z+dz)>=x*x+z*z+.35);
    }
    private static boolean positive(float x){return Float.isFinite(x)&&x>0;}
}
