package origins.rushwater.pursuit;

/** Local contact/attempt budget. No retained time or authorizing information enters from game clients. */
final class RushwaterContactWindow {
    private int previous=-1, since=-1, attempts;
    static final int COOLDOWN=60, LIMIT=2;
    static boolean core(double x,double y,double z){
        return Double.isFinite(x)&&Double.isFinite(y)&&Double.isFinite(z)
            &&x>=930.25&&x<=936.75&&Math.abs(y-70)<=.10&&z>=569.25&&z<=570.75;
    }
    static boolean range(double x,double z){double d=x*x+z*z;return d>=.64&&d<=1.96;}
    boolean consume(int tick,boolean contact,int cooldownUntil){
        if(tick<0||tick<=previous||tick>Integer.MAX_VALUE-COOLDOWN||attempts>=LIMIT)return false;
        if(tick!=previous+1)since=-1;
        previous=tick;
        if(!contact||tick<cooldownUntil){since=-1;return false;}
        if(since<0)since=tick;
        if(tick-since<7)return false;
        attempts++;
        since=-1;
        return true;
    }
}
