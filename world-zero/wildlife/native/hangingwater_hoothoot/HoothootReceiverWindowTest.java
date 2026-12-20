package origins.hangingwater.hoothoot;

import static origins.hangingwater.hoothoot.HoothootReceiverWindow.*;
import static origins.hangingwater.hoothoot.HoothootReceiverWindow.Cue.*;

final class HoothootReceiverWindowTest {
    private static int n;
    private static void need(boolean good){if(!good)throw new AssertionError("hoot case "+(n+1));n++;}
    private static Frame frame(int t,double x,double z,boolean visible){
        int cell=tread(x,100,z);
        return new Frame(t,20_000+t,cell,cell>=0,true,true,true,visible,x,z);
    }
    private static final double[][] bend={{-1668.2,-1623.85},{-1668.2,-1624.2},{-1668.55,-1624.25},
        {-1668.85,-1624.55},{-1669.1,-1624.7},{-1669.15,-1625.08}};
    public static void main(String[] args){
        need(HangingwaterNativeHoothootCall.arm(false,null,null,null,null,null)==null);
        need(HangingwaterNativeHoothootCall.arm(true,null,null,null,null,null)==null);
        need(night(13000)&&night(22999)&&!night(23000)&&!night(12999)&&!night(-1));
        need(tread(-1668.5,100,-1623.5)==0&&tread(-1669.5,100,-1625.5)==3);
        need(tread(-1668.5,101,-1623.5)==-1);
        need(body(-1674.849,102,-1634.849,-1674.151,103,-1634.151));
        need(!body(-1674.88,102,-1634.85,-1674.151,103,-1634.151));
        need(!body(-1674.849,102,-1634.849,-1674.151,103.1,-1634.151));
        need(!body(Double.NaN,102,-1634.849,-1674.151,103,-1634.151));
        var normal=new HoothootReceiverWindow();
        for(int i=0;i<bend.length-1;i++)need(normal.sample(frame(10+i,bend[i][0],bend[i][1],i==0))==WAIT);
        need(normal.sample(frame(15,bend[5][0],bend[5][1],false))==HOOT);
        need(normal.sample(frame(16,bend[5][0],bend[5][1],false))==RETIRE);
        var skipping=new HoothootReceiverWindow();
        need(skipping.sample(frame(1,bend[0][0],bend[0][1],true))==WAIT);
        need(skipping.sample(frame(2,bend[5][0],bend[5][1],false))==WAIT);
        for(int t=3;t<8;t++)need(skipping.sample(frame(t,bend[5][0],bend[5][1],false))==WAIT);
        var daylight=new HoothootReceiverWindow();
        for(int i=0;i<bend.length;i++){
            var b=frame(i,bend[i][0],bend[i][1],i==0);
            need(daylight.sample(new Frame(i,5000+i,b.tread(),true,true,true,true,b.visible(),b.x(),b.z()))==WAIT);
        }
        var sleeping=new HoothootReceiverWindow();
        for(int i=0;i<bend.length;i++){
            var b=frame(i,bend[i][0],bend[i][1],i==0);
            need(sleeping.sample(new Frame(i,20000+i,b.tread(),true,true,i==0,true,b.visible(),b.x(),b.z()))==WAIT);
        }
        var sightInvalid=new HoothootReceiverWindow();
        for(int i=0;i<bend.length;i++)need(sightInvalid.sample(frame(i,bend[i][0],bend[i][1],true))==WAIT);
        var snoop=new HoothootReceiverWindow();
        need(snoop.sample(frame(0,bend[0][0],bend[0][1],true))==WAIT);
        var b=frame(1,bend[1][0],bend[1][1],false);
        need(snoop.sample(new Frame(1,20001,b.tread(),false,true,true,true,false,b.x(),b.z()))==RETIRE);
        need(snoop.sample(frame(2,bend[2][0],bend[2][1],false))==RETIRE);
        System.out.println(n+" Hoothoot exact bend, natural wake, intentional occlusion and no-replay cases passed; no game.");
    }
}
