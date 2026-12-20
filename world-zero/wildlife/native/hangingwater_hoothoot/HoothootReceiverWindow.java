package origins.hangingwater.hoothoot;

/** The bend's actual visible→occluded approach is the cue, not a fight, sleep change or payout. */
final class HoothootReceiverWindow {
    enum Cue { WAIT, HOOT, RETIRE }
    record Frame(int tick,long dayTime,int tread,boolean audibleScope,boolean onFoot,
                 boolean awake,boolean tracked,boolean visible,double x,double z){}
    private int last=-1,reached=-1,began=-1;
    private Frame before;
    private boolean spent;

    static boolean night(long time){return time>=0&&time%24000>=13000&&time%24000<23000;}
    Cue sample(Frame f){
        if(spent||f==null||f.tick()<0||f.tick()<last){spent=true;return Cue.RETIRE;}
        if(f.tick()==last)return Cue.WAIT;
        last=f.tick();
        if(!f.audibleScope()){spent=true;return Cue.RETIRE;}
        var p=before;before=f;
        boolean smooth=p==null||(p.tick()+1==f.tick()&&p.dayTime()<Long.MAX_VALUE&&p.dayTime()+1==f.dayTime()
            &&Math.hypot(p.x()-f.x(),p.z()-f.z())<=.48);
        if(!smooth||!night(f.dayTime())||!f.onFoot()||!f.awake()||!f.tracked()||!Double.isFinite(f.x()+f.z())
            ||f.tread()<0||f.tread()>3||(f.tread()==0)!=f.visible()){
            reset();return Cue.WAIT;
        }
        if(began>=0&&f.tick()-(long)began>=80)reset();
        if(f.tread()==0){
            if(reached!=0)began=f.tick();
            reached=0;return Cue.WAIT;
        }
        if(began<0||f.tread()<reached||f.tread()>reached+1){reset();return Cue.WAIT;}
        reached=f.tread();
        if(reached!=3)return Cue.WAIT;
        spent=true;return Cue.HOOT;
    }
    private void reset(){reached=began=-1;}
    static int tread(double x,double y,double z){
        if(!Double.isFinite(x+y+z)||Math.abs(y-100)>.12)return -1;
        int i=(int)Math.floor(x),j=(int)Math.floor(z);
        if(i==-1669&&j==-1624)return 0;
        if(i==-1669&&j==-1625)return 1;
        if(i==-1670&&j==-1625)return 2;
        return i==-1670&&j==-1626?3:-1;
    }
    static boolean body(double x0,double y0,double z0,double x1,double y1,double z1){
        double w=x1-x0,d=z1-z0,h=y1-y0;
        return Double.isFinite(x0+y0+z0+x1+y1+z1)&&w>0&&w<=.701&&d>0&&d<=.701&&h>0&&h<=1.001
            &&x0>=-1675&&x1<=-1674&&z0>=-1635&&z1<=-1634&&y0>=101.94&&y0<=102.13&&y1<=103.2
            &&Math.abs((x0+x1)/2+1674.5)<=.14&&Math.abs((z0+z1)/2+1634.5)<=.14;
    }
}
