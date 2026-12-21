package origins.partybond.root;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
public final class PrivateNativeCombatInputGateTest{
    public static void main(String[] ignored)throws Exception{
        var c=PrivateNativeCombatInputGate.candidateOnly(false,null,null,null,null,null,null);
        if(c.stage(new Object(),null,0).state()!=State.OFF||c.dispatch(null,Phase.START,0)!=State.OFF
            ||c.dispatchWitness(new Object(),Skill.SHELL_GUARD,Phase.START,0))throw new AssertionError();
        try{PrivateNativeCombatInputGate.shellGuard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.tideSlide(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.braveStance(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.ironBrace(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.suckerPunch(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.wicklight(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.astonish(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        try{PrivateNativeCombatInputGate.raltsWard(null,null,null,null);throw new AssertionError();}catch(IllegalArgumentException expected){}
        if(c.dispatchEventWitness(new Object(),Skill.SUCKER_PUNCH,Phase.START,0))throw new AssertionError();
        System.out.println("PASS typed common native input gate OFF, unbound typed handlers and no caller input authority");
    }
}
