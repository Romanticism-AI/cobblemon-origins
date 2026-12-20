package origins.backswale.psyduck;

/** A calm, continuously watched moment, not a hit, reward, or hostile trigger. */
final class PsyduckQuietWatch {
    private static final int QUIET_SAMPLES=24;
    private static final double STEP_SQUARED=.035*.035;
    enum Step { WAIT, CRY, RETIRE }
    record Frame(int tick,boolean seat,boolean tracking,boolean grounded,boolean crouched,boolean sprinting,
                 boolean looking,boolean sight,double x,double y,double z){}
    private Frame prior;
    private int quiet,last=-1;
    private boolean retired;
    Step sample(Frame f){
        if(retired||f==null||f.tick()<0||f.tick()<last){retired=true;return Step.RETIRE;}
        if(f.tick()==last)return Step.WAIT;
        last=f.tick();
        if(!f.seat()){retired=true;return Step.RETIRE;}
        if(!f.tracking()||!f.grounded()||!f.crouched()||f.sprinting()||!f.looking()||!f.sight()
                ||!finite(f.x(),f.y(),f.z())){
            quiet=0;prior=null;return Step.WAIT;
        }
        boolean steady=prior!=null&&f.tick()==prior.tick()+1
            &&distanceSquared(f.x()-prior.x(),f.y()-prior.y(),f.z()-prior.z())<=STEP_SQUARED;
        quiet=steady?quiet+1:1;prior=f;
        if(quiet<QUIET_SAMPLES)return Step.WAIT;
        retired=true;
        return Step.CRY;
    }
    static boolean aims(double dx,double dy,double dz,double lookX,double lookY,double lookZ){
        if(!finite(dx,dy,dz,lookX,lookY,lookZ))return false;
        double target=distanceSquared(dx,dy,dz),gaze=distanceSquared(lookX,lookY,lookZ);
        if(target<11*11||target>15*15||gaze<.99||gaze>1.01)return false;
        double dot=dx*lookX+dy*lookY+dz*lookZ;
        return dot>0&&dot*dot>=target*gaze*.9330127018922194; // cos²(15°)
    }
    static boolean body(double x0,double y0,double z0,double x1,double y1,double z1){
        double width=x1-x0,depth=z1-z0,height=y1-y0;
        return finite(x0,y0,z0,x1,y1,z1)&&width>0&&width<=.801&&depth>0&&depth<=.801&&height>0&&height<=1.001
            &&x0>=1314&&x1<=1317&&z0>=343&&z1<=346&&y0>=60.94&&y0<=61.12&&y1<=62.15
            &&Math.abs((x0+x1)/2-1315.5)<=.3&&Math.abs((z0+z1)/2-344.5)<=.3;
    }
    private static double distanceSquared(double x,double y,double z){return x*x+y*y+z*z;}
    private static boolean finite(double... values){
        for(double x:values)if(!Double.isFinite(x))return false;
        return true;
    }
}
