package origins.moraine.starly;

/** Quiet observation is safe; one sustained upright intrusion may telegraph
 * a bounded ground retreat. No player damage, spawn or movement authority. */
final class StarlyStartleWindow {
    static final int Y=93;
    record Cell(int x,int z){}
    static final Cell BED=new Cell(-1642,-573),MIDDLE=new Cell(-1642,-572),REFUGE=new Cell(-1642,-571);
    enum Decision { NONE,WARNING,RETREAT }
    private int last=-1,noise,warn=-1;
    private boolean done;
    static boolean centered(double x,double y,double z,Cell c){
        return Math.abs(x-c.x()-.5)<=.24&&Math.abs(z-c.z()-.5)<=.24&&Math.abs(y-Y)<=.12;
    }
    static boolean approach(double x,double y,double z){
        return Math.abs(x+1641.5)<=.36&&((Math.abs(z+575.5)<=.36&&Math.abs(y-93)<=.12)
            ||(Math.abs(z+576.5)<=.36&&Math.abs(y-92)<=.12));
    }
    Decision tick(int now,boolean contact,boolean crouched,boolean bed){
        if(done)return Decision.NONE;
        if(now<0||now>Integer.MAX_VALUE-64||last>=0&&now!=last+1||!bed){abort();return Decision.NONE;}
        last=now;
        if(warn<0){
            if(!contact||crouched){noise=0;return Decision.NONE;}
            if(++noise==6){warn=now;return Decision.WARNING;}
            return Decision.NONE;
        }
        if(!contact||crouched){abort();return Decision.NONE;}
        if(now-warn==6){abort();return Decision.RETREAT;}
        return Decision.NONE;
    }
    boolean finished(){return done;}
    void abort(){done=true;}
}
