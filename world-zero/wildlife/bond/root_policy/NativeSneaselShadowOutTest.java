package origins.partybond.root;
import static origins.partybond.root.SneaselShadowOut.State;
import static origins.partybond.root.TideSlidePolicy.Input;
public final class NativeSneaselShadowOutTest{
    public static void main(String[] ignored)throws Exception{
        var off=NativeSneaselShadowOut.candidateOnly(false,null,null,null,null,null,null,null);
        if(off.begin(new Object(),0,Input.LEFT)!=State.OFF||off.finish(new Object(),4)!=State.OFF||off.settledEscape(5)!=null||off.recovering(5))
            throw new AssertionError();
        if(SneaselShadowOut.WINDUP!=4||SneaselShadowOut.COOLDOWN!=260||SneaselShadowOut.AFTER_EXIT!=50)throw new AssertionError();
        System.out.println("PASS typed native F022 OFF, private successful escape cannot be emitted without native acknowledgement");
    }
}
