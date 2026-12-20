package origins.snowcap.snom;

/** A passive interruption, never a producer of a sleep status. */
final class SnowcapRestResponse {
    record Sample(long tick,Object sleep,boolean originalVisible,boolean grounded,boolean onApproach,
                  boolean sprinting,boolean sneaking,double px,double pz,double sx,double sz) {}
    private Sample previous;
    private Object burned;
    private long last=-1,quietUntil=-1;
    private int approaching;
    boolean observe(Sample f){
        if(f==null||f.tick<0||f.tick<last||f.tick>Long.MAX_VALUE-120)return false;
        if(f.tick==last)return false;
        long prior=last;
        last=f.tick;
        var a=previous;
        previous=f;
        boolean base=f.sleep!=null&&f.sleep!=burned&&f.tick>=quietUntil&&f.originalVisible&&f.grounded&&f.onApproach
            &&f.sprinting&&!f.sneaking&&Double.isFinite(f.px)&&Double.isFinite(f.pz)
            &&Double.isFinite(f.sx)&&Double.isFinite(f.sz)
            &&range2(f)<=3.2*3.2;
        if(!base||a==null||a.sleep!=f.sleep||f.tick!=prior+1||!a.originalVisible||!a.grounded||!a.onApproach
            ||!a.sprinting||a.sneaking||range2(a)>3.2*3.2||a.sx!=f.sx||a.sz!=f.sz){
            approaching=0;return false;
        }
        double x=f.px-a.px,z=f.pz-a.pz,speed2=x*x+z*z;
        if(!(speed2>=.105*.105&&speed2<=.75*.75&&range2(a)>range2(f)+.035)){
            approaching=0;return false;
        }
        if(++approaching<3)return false;
        burned=f.sleep;
        quietUntil=f.tick+120;
        approaching=0;
        return true;
    }
    private static double range2(Sample f){double dx=f.px-f.sx,dz=f.pz-f.sz;return dx*dx+dz*dz;}
}
