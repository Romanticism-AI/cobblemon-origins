package origins.rushwater.pursuit;

/** Pure, bounded encounter pacing and deterministic cardinal dry-tread selection. */
final class RushwaterTerritory {
    static final int MIN_X=928,MAX_X=939,MIN_Z=568,MAX_Z=571,Y=70;
    private static final int SETTLE=6,HOLD=40,COOLDOWN=30,MIN_PERSONAL2=9;
    record Cell(int x,int z){
        boolean inside(){return x>=MIN_X&&x<=MAX_X&&z>=MIN_Z&&z<=MAX_Z;}
    }
    record Point(double x,double y,double z){
        boolean finite(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}
        Cell feet(){return finite()?new Cell((int)Math.floor(x),(int)Math.floor(z)):null;}
    }
    @FunctionalInterface interface DryStep {boolean clear(Cell from,Cell to);}
    record Frame(long tick,boolean current,boolean visible,Point actor,Point specimen) {}
    enum Mode { IDLE, INTEREST, STALK, RELEASE }
    private long seen=-1,first=-1,until=-1,quietUntil=-1;
    private boolean active;

    static boolean territorial(Point p){
        return p!=null&&p.finite()&&p.y>=Y-.12&&p.y<=Y+.12&&p.feet().inside();
    }
    private static double distance2(Point a,Point b){
        double x=a.x-b.x,z=a.z-b.z;return x*x+z*z;
    }
    static boolean contact(Frame f){
        if(f==null||!f.current||!f.visible||!territorial(f.actor)||!territorial(f.specimen))return false;
        double range=distance2(f.actor,f.specimen);
        return range>=MIN_PERSONAL2&&range<=36;
    }
    private Mode clear(long t){
        boolean had=active;
        first=-1;until=-1;active=false;
        if(had)quietUntil=t+COOLDOWN;
        return had?Mode.RELEASE:Mode.IDLE;
    }
    /** Recheck an in-flight step before the next world entity movement, not only after it. */
    boolean keepBeforeMovement(Frame view,long started){
        if(view==null)return false;
        long t=view.tick;
        if(t<0||t>Long.MAX_VALUE-COOLDOWN-HOLD)return false;
        if(active&&t==seen+1&&started>=0&&started<t&&t-started<=10&&t<until&&contact(view))return true;
        clear(t);
        return false;
    }
    void interruptedBeforeMovement(long tick){
        if(tick>=0&&tick<=Long.MAX_VALUE-COOLDOWN-HOLD)clear(tick);
    }

    Mode tick(Frame view){
        if(view==null||view.tick<0||view.tick<seen||view.tick>Long.MAX_VALUE-COOLDOWN-HOLD)
            return Mode.IDLE;
        long t=view.tick;
        if(t==seen){
            if(!contact(view))return clear(t);
            return Mode.IDLE; // receipt replay cannot issue another physical step
        }
        boolean continuous=seen<0||t==seen+1;
        seen=t;
        if(!continuous||!contact(view)||t<quietUntil)return clear(t);
        if(active){
            if(t>=until)return clear(t);
            return Mode.STALK;
        }
        if(first<0)first=t;
        if(t-first<SETTLE-1)return Mode.INTEREST;
        active=true;until=t+HOLD;
        return Mode.STALK;
    }

    /** A blocked destination is skipped, never searched as a multi-node route. */
    static Cell next(Frame f,DryStep path){
        if(!contact(f)||path==null)return null;
        var from=f.specimen.feet();
        Cell chosen=null;double best=distance2(f.actor,f.specimen);
        // Stable order on equal distances, not random wandering.
        for(int[] delta:new int[][]{{1,0},{-1,0},{0,1},{0,-1}}){
            var dest=new Cell(from.x + delta[0],from.z + delta[1]);
            if(!dest.inside())continue;
            double ex=dest.x+.5-f.actor.x,ez=dest.z+.5-f.actor.z,score=ex*ex+ez*ez;
            if(score>=best-1e-6||!personalSpace(f.actor,f.specimen,dest)||!path.clear(from,dest))continue;
            chosen=dest;best=score;
        }
        return chosen;
    }
    static boolean personalSpace(Point actor,Point from,Cell to){
        if(!territorial(actor)||!territorial(from)||to==null||!to.inside())return false;
        double ax=actor.x-from.x,az=actor.z-from.z,dx=to.x+.5-from.x,dz=to.z+.5-from.z;
        double len2=dx*dx+dz*dz;
        double q=len2==0?0:Math.clamp((ax*dx+az*dz)/len2,0,1);
        double d=ax-q*dx,e=az-q*dz;
        return d*d+e*e>=MIN_PERSONAL2;
    }
}
