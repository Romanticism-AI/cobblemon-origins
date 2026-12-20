package origins.frostpine.cleffa;

/** One nighttime visual moment, never a reward, stat/effect or interaction authority. */
final class CleffaMoonWatch {
    enum Cue { WAIT, GLINT, RETIRE }
    record Frame(int tick,long dayTime,boolean openClearSky,boolean chosenStand,boolean tracking,
                 boolean grounded,boolean sprinting,boolean mutualSight,double x,double y,double z){}
    private Frame previous;
    private int last=-1,count;
    private boolean spent;

    static boolean localNight(long dayTime){
        if(dayTime<0)return false;
        long time=dayTime%24000;
        return time>=13000&&time<23000;
    }
    Cue sample(Frame f){
        if(spent||f==null||f.tick()<0||f.tick()<last){spent=true;return Cue.RETIRE;}
        if(f.tick()==last)return Cue.WAIT;
        last=f.tick();
        if(!f.chosenStand()){spent=true;return Cue.RETIRE;}
        if(!localNight(f.dayTime())||!f.openClearSky()||!f.tracking()||!f.grounded()||f.sprinting()||!f.mutualSight()
                ||!finite(f.x(),f.y(),f.z())){previous=null;count=0;return Cue.WAIT;}
        boolean consecutive=previous!=null&&f.tick()==previous.tick()+1&&previous.dayTime()<Long.MAX_VALUE
            &&f.dayTime()==previous.dayTime()+1&&distanceSquared(f,previous)<=.04*.04;
        count=consecutive?count+1:1;previous=f;
        if(count<16)return Cue.WAIT;
        spent=true;
        return Cue.GLINT;
    }
    private static double distanceSquared(Frame a,Frame b){
        double x=a.x()-b.x(),y=a.y()-b.y(),z=a.z()-b.z();
        return x*x+y*y+z*z;
    }
    static boolean stand(double x,double y,double z){
        return finite(x,y,z)&&Math.abs(x+1242.5)<=.45&&Math.abs(y-105)<=.12&&Math.abs(z+447.5)<=.45;
    }
    static boolean body(double x0,double y0,double z0,double x1,double y1,double z1){
        double w=x1-x0,d=z1-z0,h=y1-y0;
        return finite(x0,y0,z0,x1,y1,z1)&&w>0&&w<=.801&&d>0&&d<=.801&&h>0&&h<=.801
            &&x0>=-1238&&x1<=-1235&&z0>=-449&&z1<=-446&&y0>=105.94&&y0<=106.12&&y1<=107
            &&Math.abs((x0+x1)/2+1236.5)<=.25&&Math.abs((z0+z1)/2+447.5)<=.25;
    }
    private static boolean finite(double... values){
        for(double x:values)if(!Double.isFinite(x))return false;
        return true;
    }
}
