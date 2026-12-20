package origins.partybond.root;

/** Exact before/after correlation for a single nonlethal Warrior receipt. Pure, worker-bound. */
final class WarriorGuardHitCorrelation {
    record Scope(Object server,Object world,Object warrior,Object hostile,Object source,Object handler,Object session,Object authority,
                 Object guard,long ordinal,int tick,double relativeDegrees,boolean grounded) {
        boolean valid(){
            return server!=null&&world!=null&&warrior!=null&&hostile!=null&&warrior!=hostile&&source!=null&&handler!=null
                &&session!=null&&authority!=null&&guard!=null&&ordinal>0&&tick>=0&&Double.isFinite(relativeDegrees)
                &&relativeDegrees>=0&&relativeDegrees<=55&&grounded;
        }
        boolean same(Scope a){
            return a!=null&&server==a.server&&world==a.world&&warrior==a.warrior&&hostile==a.hostile&&source==a.source
                &&handler==a.handler&&session==a.session&&authority==a.authority&&guard==a.guard&&ordinal==a.ordinal&&tick==a.tick
                &&Double.doubleToLongBits(relativeDegrees)==Double.doubleToLongBits(a.relativeDegrees)&&grounded==a.grounded;
        }
    }
    record Receipt(Scope exact,float prior,float after,float actualLoss){}
    private record Pending(Scope exact,float health,float requested){}
    private final Thread worker=Thread.currentThread();
    private boolean closed,attempted;
    private int last=-1;
    private long ordinal;
    private Pending pending;
    private boolean advance(int tick){
        if(closed||Thread.currentThread()!=worker||tick<0||tick<last)return false;
        if(tick>last){last=tick;pending=null;attempted=false;}
        return true;
    }
    void interferingAllow(int tick,Object warrior){
        if(advance(tick)&&pending!=null&&pending.exact.warrior==warrior)cancel(tick);
    }
    void cancel(int tick){if(advance(tick)){pending=null;attempted=true;}}
    boolean begin(Scope s,float hp,float requested){
        if(s==null||!advance(s.tick)||attempted||!s.valid()||s.ordinal<=ordinal||!positive(hp)||!positive(requested))return false;
        attempted=true;ordinal=s.ordinal;pending=new Pending(s,hp,requested);return true;
    }
    boolean expected(int tick,Object player,Object source){
        if(!advance(tick)||pending==null||player!=pending.exact.warrior)return false;
        if(source!=pending.exact.source){cancel(tick);return false;}
        return true;
    }
    Receipt finish(int tick,Object player,Object source,Scope exact,float hp,float base,float taken,boolean blocked){
        if(!expected(tick,player,source))return null;
        var p=pending;pending=null;
        if(!p.exact.same(exact)||blocked||!positive(hp)||!positive(base)||!positive(taken)
            ||Float.floatToIntBits(base)!=Float.floatToIntBits(p.requested))return null;
        double loss=(double)p.health-hp;
        double slack=(double)Math.ulp(p.health)+Math.ulp(hp)+Math.ulp(taken);
        if(loss<=0||loss>(double)taken+slack)return null;
        return new Receipt(exact,p.health,hp,(float)loss);
    }
    void close(){if(Thread.currentThread()==worker){closed=true;pending=null;}}
    private static boolean positive(float f){return Float.isFinite(f)&&f>0;}
    static double angle(float yaw,double dx,double dz){
        if(!Float.isFinite(yaw)||!Double.isFinite(dx)||!Double.isFinite(dz))return Double.NaN;
        double len=Math.hypot(dx,dz);if(!Double.isFinite(len)||len<=1e-10)return Double.NaN;
        double radians=Math.toRadians(yaw%360);
        double cosine=(-Math.sin(radians)*dx+Math.cos(radians)*dz)/len;
        return Math.toDegrees(Math.acos(Math.max(-1,Math.min(1,cosine))));
    }
}
