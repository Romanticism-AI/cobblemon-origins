package origins.partybond.root;
import static origins.partybond.root.NativeLitwickWicklight.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class NativeLitwickWicklightTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=NativeLitwickWicklight.candidateOnly(false,null,null,null,null,null,null,null);
        check(off.cast(new Object(),0,LitwickWicklight.Step.AIM).state()==LitwickWicklight.State.OFF
            &&off.validateAndDisplay(0).state()==LitwickWicklight.State.OFF);
        var m=new V(0,65,0);var d=new V(1,0,0);
        check(new V(12,65,0).equals(endpoint(m,d,12,false)));
        check(new V(4.84,65,0).equals(endpoint(m,d,5,true)));
        check(endpoint(m,d,.1,true)==null&&endpoint(m,d,13,true)==null&&endpoint(m,new V(2,0,0),5,true)==null
            &&endpoint(m,new V(0,Double.NaN,0),5,true)==null);
        check(shouldDisplay(1,-1,20,-1)&&!shouldDisplay(1,1,20,20)&&!shouldDisplay(2,1,20,20)
            &&!shouldDisplay(1,1,29,20)&&shouldDisplay(1,1,30,20)&&shouldDisplay(2,1,21,20)
            &&!shouldDisplay(1,1,19,20));
        var room=new Room(new Object(),new Object(),new V(0,64,0),new V(12,80,12));check(room.contains(m));
        check(!room.contains(new V(13,65,0)));
        check(LitwickWicklight.CAST==6&&LitwickWicklight.COOLDOWN==120&&LitwickWicklight.LIFETIME==180
            &&LitwickWicklight.CAST_RANGE==12&&LitwickWicklight.KEEP_RANGE==14);
        System.out.println("PASS Wicklight exact ranges/lifetime, actual-pinned native seam compile, blocked aim/owner packet rate/off");
    }
}
