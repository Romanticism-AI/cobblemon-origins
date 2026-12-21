package origins.leegrass.pidgey;

/** Directional noisy approach only. Quiet/retreating actors never cause
 * an adverse effect or target; actual movement must be witnessed. */
final class PidgeyAlertWindow {
    static final int Y=72;
    record Cell(int x,int z){}
    static final Cell BED=new Cell(755,405),MIDDLE=new Cell(756,405),REFUGE=new Cell(757,405);
    enum Decision { NONE,WARNING,RETREAT }
    private int last=-1,noise,warn=-1;
    private double firstX,lastX,warnX;
    private boolean done;
    static boolean centered(double x,double y,double z,Cell c){
        return Math.abs(x-c.x()-.5)<=.24&&Math.abs(z-c.z()-.5)<=.24&&Math.abs(y-Y)<=.12;
    }
    static boolean approach(double x,double y,double z){
        return Double.isFinite(x+y+z)&&x>=751&&x<755&&Math.abs(z-403.5)<=.42&&Math.abs(y-Y)<=.12;
    }
    Decision tick(int now,boolean contact,boolean sprinting,boolean bed,double x){
        if(done)return Decision.NONE;
        if(now<0||now>Integer.MAX_VALUE-64||last>=0&&now!=last+1||!bed||!Double.isFinite(x)){abort();return Decision.NONE;}
        last=now;
        if(warn<0){
            if(!contact||!sprinting){noise=0;return Decision.NONE;}
            if(noise==0){firstX=x;lastX=x;noise=1;return Decision.NONE;}
            double dx=x-lastX;lastX=x;
            if(dx<.025||dx>.48){noise=0;return Decision.NONE;}
            noise++;
            if(noise>=4&&x-firstX>=.50){warn=now;warnX=x;return Decision.WARNING;}
            return Decision.NONE;
        }
        if(!contact||!sprinting||x-lastX<.025||x-lastX>.48||now-warn>20){abort();return Decision.NONE;}
        lastX=x;
        if(now-warn>=3&&x-warnX>=.45&&x>=754){
            abort();return Decision.RETREAT;
        }
        return Decision.NONE;
    }
    boolean finished(){return done;}
    void abort(){done=true;}
}
