package origins.partybond.root;
import static origins.partybond.root.NativeRattataSuckerPunch.*;
import static origins.partybond.root.RattataSuckerPunch.*;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class NativeRattataSuckerPunchTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    public static void main(String[] ignored)throws Exception{
        var off=NativeRattataSuckerPunch.candidateOnly(false,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),0)==Outcome.OFF);
        V eye=new V(0,1,0),look=new V(1,0,0),a=new V(2,0,-.5),b=new V(3,2,.5);
        ok(new V(2,1,0).equals(contact(eye,look,a,b,3)));
        ok(contact(eye,look,a,b,1.99)==null&&contact(eye,new V(0,0,1),a,b,3)==null);
        ok(contact(eye,new V(2,0,0),a,b,3)==null&&contact(eye,look,a,b,4.51)==null);
        ok(contact(eye,look,new V(-1,0,-1),new V(1,2,1),3)==null);
        ok(confirmed(true,20,0,16,0,4)&&confirmed(true,20,2,20,0,4)&&confirmed(true,2,0,0,0,4));
        ok(!confirmed(false,20,0,16,0,4)&&!confirmed(true,20,0,20,0,4)&&!confirmed(true,20,0,15,0,4));
        ok(!confirmed(true,20,1,20,2,4)&&!confirmed(true,20,0,Float.NaN,0,4));
        var cues=new Cues();var cue=new Object();
        ok(cues.claim(null)==Outcome.INVALID&&cues.claim(cue)==null&&cues.claim(cue)==Outcome.REPLAY);
        for(int i=1;i<MAX_CONFIRMED_WINDUPS;i++)ok(cues.claim(new Object())==null);
        ok(cues.claim(new Object())==Outcome.OFF&&cues.claim(cue)==Outcome.REPLAY);
        System.out.println("PASS typed F006 OFF, exact native gaze slab, reach exclusions and conservative direct hit settlement");
    }
}
