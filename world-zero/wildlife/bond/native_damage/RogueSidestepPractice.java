package origins.partybond.root;

/** Reviewed A/B private movement only. No score, clock, position, or authority is minted here. */
final class RogueSidestepPractice{
    static final double X=-1175.5,Y=116,Z=-501.5, SKIN=.37;
    enum Variant{
        SHORT(.625,55), LONG(1,90);
        final double distance;final int cooldown;
        Variant(double distance,int cooldown){this.distance=distance;this.cooldown=cooldown;}
        static Variant pick(int n){return n==1?SHORT:n==2?LONG:null;}
    }
    record V(double x,double y,double z){boolean valid(){return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z);}}
    record Box(double x0,double y0,double z0,double x1,double y1,double z1){}
    record Step(V from,V to,float yaw,int direction,Variant choice){}
    interface Ground{boolean column(int x,int z);boolean open(Box b);}
    static boolean start(V p){
        if(p==null||!p.valid())return false;
        double dx=p.x-X,dy=p.y-Y,dz=p.z-Z;
        return dx*dx+dy*dy+dz*dz<=.12*.12;
    }
    static boolean inside(V p){
        return p!=null&&p.valid()&&Math.abs(p.y-Y)<=.12&&p.x>=-1177+SKIN&&p.x<=-1174-SKIN&&p.z>=-503+SKIN&&p.z<=-500-SKIN;
    }
    static Step path(V p,float yaw,int direction,Variant c,Ground g){
        if(!start(p)||!Float.isFinite(yaw)||(direction!=1&&direction!=2)||c==null||g==null)return null;
        double a=Math.toRadians(Math.IEEEremainder((double)yaw,360)),sign=direction==1?1:-1;
        double dx=Math.cos(a)*sign,dz=Math.sin(a)*sign;
        int samples=(int)(c.distance/.125);
        V last=p;
        for(int i=0;i<=samples;i++){
            var q=new V(p.x+dx*i*.125,p.y,p.z+dz*i*.125);
            if(!inside(q))return null;
            for(int x=-1;x<=1;x++)for(int z=-1;z<=1;z++)
                if(!g.column((int)Math.floor(q.x+x*SKIN),(int)Math.floor(q.z+z*SKIN)))return null;
            var sweep=new Box(Math.min(last.x,q.x)-SKIN,q.y,Math.min(last.z,q.z)-SKIN,
                              Math.max(last.x,q.x)+SKIN,q.y+1.8,Math.max(last.z,q.z)+SKIN);
            if(!g.open(sweep))return null;
            last=q;
        }
        return new Step(p,last,yaw,direction,c);
    }
    static final class Window{
        private final Thread owner=Thread.currentThread();
        private int lastTick,accepted=-1;private boolean closed;
        Window(int initial){lastTick=initial;}
        boolean take(int tick,int want,int returned,boolean locked,int saved){
            if(closed||Thread.currentThread()!=owner||tick<0||tick<lastTick||tick<=accepted
               ||want!=returned||(want!=1&&want!=2)||!locked||saved!=0)return false;
            accepted=tick;return true;
        }
        int tick(int t,int current){
            if(closed||Thread.currentThread()!=owner||t<=lastTick||current<0||current>100)return current;
            lastTick=t;return t==accepted||current==0?current:current-1;
        }
        void close(){closed=true;}
    }
}
