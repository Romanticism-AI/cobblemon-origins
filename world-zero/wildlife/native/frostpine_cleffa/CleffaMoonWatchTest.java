package origins.frostpine.cleffa;

import static origins.frostpine.cleffa.CleffaMoonWatch.*;
import static origins.frostpine.cleffa.CleffaMoonWatch.Cue.*;

final class CleffaMoonWatchTest {
    private static int n;
    private static void need(boolean good){if(!good)throw new AssertionError("moon case "+(n+1));n++;}
    private static Frame calm(int tick,long clock){
        return new Frame(tick,clock,true,true,true,true,false,true,-1242.5,105,-447.5);
    }
    public static void main(String[] args){
        need(FrostpineNativeCleffaGlints.arm(false,null,null,null,null,null)==null);
        need(FrostpineNativeCleffaGlints.arm(true,null,null,null,null,null)==null);
        need(localNight(13000)&&localNight(22999)&&!localNight(12999)&&!localNight(23000)&&!localNight(-10400));
        need(localNight(24_000L*400_000+17000));
        need(stand(-1242.5,105,-447.5)&&!stand(-1236.5,106,-447.5)&&!stand(Double.NaN,105,-447.5));
        need(body(-1236.9,106,-447.9,-1236.1,106.8,-447.1));
        need(!body(-1237,106,-447.9,-1236.1,106.8,-447.1));
        need(!body(-1236.9,106,-447.9,-1236.1,106.9,-447.1));
        need(!body(-1236.9,106,-447.4,-1236.1,106.8,-446.6));
        var natural=new CleffaMoonWatch();
        long origin=24_000L*400_000+18000;
        for(int t=1;t<16;t++){
            need(natural.sample(calm(t,origin+t))==WAIT);
            need(natural.sample(calm(t,origin+t))==WAIT);
        }
        need(natural.sample(calm(16,origin+16))==GLINT);
        need(natural.sample(calm(17,origin+17))==RETIRE);
        var held=new CleffaMoonWatch();
        for(int t=1;t<=23;t++)need(held.sample(calm(t,17000))==WAIT);
        var day=new CleffaMoonWatch();
        for(int t=1;t<=23;t++)need(day.sample(calm(t,5000+t))==WAIT);
        var jump=new CleffaMoonWatch();
        for(int t=1;t<=15;t++)need(jump.sample(calm(t,17000+t))==WAIT);
        need(jump.sample(calm(16,19016))==WAIT);
        need(jump.sample(new Frame(17,19017,false,true,true,true,false,true,-1242.5,105,-447.5))==WAIT);
        need(jump.sample(new Frame(18,19018,true,true,false,true,false,true,-1242.5,105,-447.5))==WAIT);
        need(jump.sample(new Frame(19,19019,true,true,true,true,true,true,-1242.5,105,-447.5))==WAIT);
        need(jump.sample(new Frame(20,19020,true,true,true,true,false,false,-1242.5,105,-447.5))==WAIT);
        need(jump.sample(calm(22,19022))==WAIT);
        need(jump.sample(new Frame(23,19023,true,true,true,true,false,true,-1242.41,105,-447.5))==WAIT);
        need(jump.sample(new Frame(24,19024,true,false,true,true,false,true,-1241.8,105,-447.5))==RETIRE);
        need(jump.sample(calm(25,19025))==RETIRE);
        System.out.println(n+" Cleffa clear natural night, exact feet/body and one-viewer cue cases passed; no game.");
    }
}
