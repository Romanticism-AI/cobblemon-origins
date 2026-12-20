package origins.frostpine.chingling;

/** Walk out along the signed retreat; looking alone or standing still will never request a cue. */
final class ChinglingSpaceWindow {
    enum Cue { NONE, CHIME, RETIRE }
    record Frame(int tick,int tread,boolean walking,boolean visible,boolean tracked,double x,double z){}
    private int sampled=-1,inner=-1,firstMove=-1,lastTread=-1;
    private boolean spent;
    private Frame prior;
    Cue sample(Frame f){
        if(spent||f==null||f.tick()<0||f.tick()<sampled){spent=true;return Cue.RETIRE;}
        if(f.tick()==sampled)return Cue.NONE;
        boolean skip=sampled>=0&&f.tick()!=sampled+1;
        sampled=f.tick();
        var previous=prior;prior=f;
        if(skip||!f.walking()||!f.visible()||!f.tracked()||f.tread()<0||f.tread()>2||!Double.isFinite(f.x()+f.z())
                ||(previous!=null&&Math.hypot(f.x()-previous.x(),f.z()-previous.z())>.48)){
            reset();
            return Cue.NONE;
        }
        if(inner>=0&&f.tick()-(long)inner>=60)reset();
        if(f.tread()==0){
            if(lastTread!=0){inner=f.tick();firstMove=-1;}
            lastTread=0;
            return Cue.NONE;
        }
        if(inner<0||f.tread()<lastTread||f.tread()>lastTread+1){
            reset();
            return Cue.NONE;
        }
        if(f.tread()==1&&lastTread==0){
            if(f.tick()-(long)inner<4){reset();return Cue.NONE;}
            firstMove=f.tick();
        }
        if(f.tread()==2&&lastTread==1&&firstMove>=0&&f.tick()-firstMove<2){reset();return Cue.NONE;}
        lastTread=f.tread();
        if(f.tread()==2&&firstMove>=0){
            spent=true;
            return Cue.CHIME;
        }
        return Cue.NONE;
    }
    private void reset(){inner=firstMove=lastTread=-1;}
    static int physicalTread(double x,double y,double z){
        if(!Double.isFinite(x+y+z)||Math.abs(y-110)>.12||Math.abs(z+383.5)>.45)return -1;
        return x>=-1353&&x<-1350?(int)Math.floor(x)+1353:-1;
    }
    static boolean body(double x0,double y0,double z0,double x1,double y1,double z1){
        double w=x1-x0,d=z1-z0,h=y1-y0;
        return Double.isFinite(x0+y0+z0+x1+y1+z1)&&w>0&&w<=.451&&d>0&&d<=.451&&h>0&&h<=.501
            &&x0>=-1358&&x1<=-1355&&z0>=-385&&z1<=-382&&y0>=110.94&&y0<=111.3&&y1<=111.801
            &&Math.abs((x0+x1)/2+1356.5)<=.25&&Math.abs((z0+z1)/2+383.5)<=.25;
    }
}
