package origins.whiteout.snorunt;

/** One close approach warning; continuous trespass after the audible boundary may
 * incur one temporary chill. This is neither an effect writer nor admission. */
final class SnoruntFrostWindow {
    enum Intent { NONE,WARN,CHILL }
    static final int TELEGRAPH_TICKS=18;
    private int last=-1, warned=-1;
    private boolean done;
    static boolean bed(double x,double y,double z){
        return Math.abs(x+1046.5)<=.22&&Math.abs(y-147)<=.12&&Math.abs(z+2459.5)<=.22;
    }
    static boolean contact(double x,double y,double z){
        // Last two signed approach treads; the next higher retreat tread is outside.
        return x>=-1047.86&&x<=-1046.14&&Math.abs(y-147)<=.12&&z>=-2460.86&&z<=-2460.14;
    }
    static boolean near(double x,double y,double z){
        return Math.abs(x+1046.5)<=5&&Math.abs(y-147)<=3&&Math.abs(z+2459.5)<=5;
    }
    Intent worldTick(int t,boolean exposed){
        if(done)return Intent.NONE;
        // Never re-arm from a discontinuous, repeated or invalid tick.
        if(t<0||t>Integer.MAX_VALUE-TELEGRAPH_TICKS||last>=0&&t!=last+1){abort();return Intent.NONE;}
        last=t;
        if(warned<0){
            if(!exposed)return Intent.NONE;
            warned=t;return Intent.WARN;
        }
        if(!exposed){abort();return Intent.NONE;}
        if(t-warned==TELEGRAPH_TICKS){abort();return Intent.CHILL;}
        return Intent.NONE;
    }
    boolean finished(){return done;}
    void abort(){done=true;}
}
