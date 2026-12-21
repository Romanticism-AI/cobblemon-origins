package origins.quarry.charmander;

/** Thermal warning / optional hostile review state. No native or balance authority. */
final class CharmanderHeatWindow {
    enum Intent{NONE,WARN,HEAT,END}
    private int last=-1,entry=-1,warn=-1;
    private boolean delivered,done;
    static boolean bed(double x,double y,double z){return Double.isFinite(x+y+z)&&Math.abs(x+2003.5)<=.24&&Math.abs(y-77)<=.12&&Math.abs(z-1609.5)<=.24;}
    static boolean contact(double x,double y,double z){return Double.isFinite(x+y+z)&&x>=-2005.86&&x<=-2005.14&&Math.abs(y-78)<=.12&&z>=1608.14&&z<=1610.86;}
    Intent tick(int t,boolean exposed,boolean hostile){
        if(done)return Intent.END;
        if(t<0||t>Integer.MAX_VALUE-64||last>=0&&t!=last+1){done=true;return Intent.END;}
        last=t;
        if(!exposed){if(warn>=0){done=true;return Intent.END;}entry=-1;return Intent.NONE;}
        if(warn<0){
            if(entry<0)entry=t;
            if(t-entry<7)return Intent.NONE;
            warn=t;return Intent.WARN;
        }
        if(!delivered){done=true;return Intent.END;}
        if(t-warn<14)return Intent.NONE;
        done=true;return hostile?Intent.HEAT:Intent.END;
    }
    boolean warned(int t,boolean privateDelivery){
        if(done||warn!=t||delivered||!privateDelivery){done=true;return false;}
        delivered=true;return true;
    }
    void abort(){done=true;}
}
